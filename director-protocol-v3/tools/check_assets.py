#!/usr/bin/env python3
"""
check_assets.py: измеряет качество каждого ассета и ведёт реестр assets/manifest.json.

Запуск:   python tools/check_assets.py [--assets assets] [--manifest assets/manifest.json]
Нужно:    pip install pillow numpy ; в системе ffmpeg и ffprobe.

Что делает:
  1. Находит все картинки и видео в папке assets.
  2. Для каждого считает: размеры, битрейт или bpp, резкость, перцептивный хэш (для поиска дублей).
  3. Дописывает всё в manifest.json. Ручные поля (source_url, license_class, depicts,
     visual_ok, watermark_free) сохраняются и заполняются агентом после осмотра глазами.
  4. Печатает ассеты, которые не проходят порог качества. Их нужно заменить, а не использовать.

Пороги ниже это эвристики. Низкая резкость почти всегда значит «мыло», но решает осмотр глазами.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

IMG_EXT = {".jpg", ".jpeg", ".png", ".webp"}
VID_EXT = {".mp4", ".mov", ".webm", ".mkv"}

# Жёсткие пороги
IMG_MIN_LONG_SIDE = 1600
IMG_MIN_SHARPNESS = 30.0
JPEG_MIN_BPP = 0.7
VID_MIN_HEIGHT = 1080
VID_MIN_MBPS = 3.5
VID_MIN_SHARPNESS = 20.0


def laplacian_variance(img):
    g = img.convert("L")
    w, h = g.size
    if w > 1280:
        g = g.resize((1280, max(1, round(h * 1280 / w))), Image.LANCZOS)
    a = np.asarray(g, dtype=np.float32)
    if a.shape[0] < 3 or a.shape[1] < 3:
        return 0.0
    lap = -4 * a[1:-1, 1:-1] + a[:-2, 1:-1] + a[2:, 1:-1] + a[1:-1, :-2] + a[1:-1, 2:]
    return float(lap.var())


def black_sides(img, frac=0.03):
    """Возвращает стороны, где у кадра чёрная полоса шире frac (вшитые поля источника)."""
    g = np.asarray(img.convert("L").resize((384, 216), Image.BILINEAR), dtype=np.float32)
    bw, bh = max(2, round(384 * frac)), max(2, round(216 * frac))
    out = []
    for name, band in (("слева", g[:, :bw]), ("справа", g[:, -bw:]), ("сверху", g[:bh, :]), ("снизу", g[-bh:, :])):
        if band.mean() < 14 and band.std() < 6:
            out.append(name)
    return out


def dhash(img, size=8):
    g = img.convert("L").resize((size + 1, size), Image.LANCZOS)
    a = np.asarray(g, dtype=np.int16)
    diff = a[:, 1:] > a[:, :-1]
    bits = "".join("1" if v else "0" for v in diff.flatten())
    return f"{int(bits, 2):0{size * size // 4}x}"


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe_video(path):
    r = run([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate,bit_rate,duration",
        "-show_entries", "format=duration,bit_rate", "-of", "json", path,
    ])
    if r.returncode != 0:
        return None
    j = json.loads(r.stdout)
    s = (j.get("streams") or [{}])[0]
    f = j.get("format", {})
    dur = float(s.get("duration") or f.get("duration") or 0)
    br = float(s.get("bit_rate") or f.get("bit_rate") or 0)
    num, _, den = (s.get("r_frame_rate") or "0/1").partition("/")
    fps = float(num) / float(den or 1) if float(den or 1) else 0.0
    return {
        "width": int(s.get("width", 0)), "height": int(s.get("height", 0)),
        "duration": round(dur, 3), "bitrate_mbps": round(br / 1e6, 2), "fps": round(fps, 2),
    }


def mid_frame(path, duration):
    tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
    tmp.close()
    r = run(["ffmpeg", "-v", "error", "-y", "-ss", str(max(0.0, duration / 2)), "-i", path,
             "-frames:v", "1", tmp.name])
    if r.returncode != 0 or not os.path.getsize(tmp.name):
        os.unlink(tmp.name)
        return None
    img = Image.open(tmp.name)
    img.load()
    os.unlink(tmp.name)
    return img


def measure(path):
    ext = os.path.splitext(path)[1].lower()
    if ext in IMG_EXT:
        img = Image.open(path)
        img.load()
        w, h = img.size
        size = os.path.getsize(path)
        return {
            "kind": "image", "width": w, "height": h, "size_bytes": size,
            "bpp": round(size * 8 / (w * h), 2), "sharpness": round(laplacian_variance(img), 1),
            "phash": dhash(img),
        }
    if ext in VID_EXT:
        info = probe_video(path)
        if not info:
            return None
        img = mid_frame(path, info["duration"])
        info["black_sides"] = black_sides(img) if img else []
        info.update({"kind": "video",
                     "sharpness": round(laplacian_variance(img), 1) if img else 0.0,
                     "phash": dhash(img) if img else ""})
        return info
    return None


def problems(a, ext, meme=False):
    p = []
    if a["kind"] == "image":
        if max(a["width"], a["height"]) < IMG_MIN_LONG_SIDE:
            p.append(f"мало пикселей {a['width']}x{a['height']} (нужна длинная сторона от {IMG_MIN_LONG_SIDE})")
        if a["sharpness"] < IMG_MIN_SHARPNESS:
            p.append(f"мыло, резкость {a['sharpness']} < {IMG_MIN_SHARPNESS}")
        if ext in {".jpg", ".jpeg", ".webp"} and a["bpp"] < JPEG_MIN_BPP:
            p.append(f"сильное сжатие, {a['bpp']} бит/пиксель < {JPEG_MIN_BPP}")
    else:
        min_h = 720 if meme else VID_MIN_HEIGHT
        min_br = 2.0 if meme else VID_MIN_MBPS
        if a["height"] < min_h:
            p.append(f"высота {a['height']} < {min_h}")
        if a["bitrate_mbps"] < min_br:
            p.append(f"низкий битрейт {a['bitrate_mbps']} Мбит/с < {min_br}")
        if a["sharpness"] < VID_MIN_SHARPNESS:
            p.append(f"мыло, резкость {a['sharpness']} < {VID_MIN_SHARPNESS}")
        if a.get("black_sides"):
            p.append(f"вшитые чёрные поля {', '.join(a['black_sides'])}: обрежь (ffmpeg cropdetect) и приведи к 16:9")
        if abs(a.get("fps", 30) - 30) > 0.05:
            p.append(f"fps {a['fps']}, нужен постоянный 30 (перекодируй в CFR)")
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--assets", default="assets")
    ap.add_argument("--manifest", default=None)
    args = ap.parse_args()
    manifest_path = args.manifest or os.path.join(args.assets, "manifest.json")

    manifest = {}
    if os.path.exists(manifest_path):
        for item in json.load(open(manifest_path, encoding="utf-8")):
            manifest[item["path"]] = item
    next_id = 1 + max([int(m["id"][1:]) for m in manifest.values() if m.get("id", "A")[1:].isdigit()] or [0])

    found = []
    for root, _, files in os.walk(args.assets):
        for fn in sorted(files):
            if os.path.splitext(fn)[1].lower() in IMG_EXT | VID_EXT:
                found.append(os.path.join(root, fn))

    bad = 0
    for path in sorted(found):
        m = measure(path)
        if m is None:
            print(f"НЕ ЧИТАЕТСЯ: {path}")
            bad += 1
            continue
        rec = manifest.get(path, {"path": path})
        if "id" not in rec:
            rec["id"] = f"A{next_id:04d}"
            next_id += 1
        rec.update(m)
        for k, default in (("source_url", ""), ("license_class", ""), ("depicts", ""),
                           ("visual_ok", False), ("watermark_free", False)):
            rec.setdefault(k, default)
        manifest[path] = rec
        is_meme = "/meme/" in path.replace("\\", "/")
        pr = problems(m, os.path.splitext(path)[1].lower(), meme=is_meme)
        rec["measured_ok"] = not pr
        if pr:
            bad += 1
            print(f"БРАК  {rec['id']}  {path}\n      " + "\n      ".join(pr))

    for path in list(manifest):
        if not os.path.exists(path):
            del manifest[path]
    os.makedirs(os.path.dirname(manifest_path) or ".", exist_ok=True)
    json.dump(sorted(manifest.values(), key=lambda r: r["id"]),
              open(manifest_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\nассетов: {len(found)}, брак по замеру: {bad}. Реестр: {manifest_path}")
    print("Брак замени. Остальные осмотри глазами и поставь visual_ok и watermark_free в реестре.")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
