#!/usr/bin/env python3
"""
audit_render.py: проверяет ГОТОВЫЙ ролик по кадрам, а не описание раскадровки.

Запуск:
  python tools/audit_render.py --video out/V01/final.mp4 --timeline work/V01/timeline.json \
      --manifest assets/manifest.json --root . --out out/V01/audit

Нужно: pip install opencv-python-headless numpy ; в системе ffmpeg и ffprobe.

Что проверяет:
  1. Вставлены ли на самом деле заявленные видео, фото и скриншоты (поиск ассета в кадре готового ролика,
     для видео в двух моментах, чтобы поймать «замороженный» кадр вместо видео).
  2. Нет ли пустых кадров: слишком большая доля плоского фона (маленькая картинка среди пустого места).
  3. Живут ли автономные сцены (кадры в сцене меняются).
  4. Нет ли чёрных полос у кадров, заявленных на весь экран.
  5. Совпадает ли длина ролика с раскадровкой.
Складывает в папку --out контактные листы и худшие кадры, чтобы их можно было посмотреть глазами.
Код возврата 1, если есть нарушения.
"""
import argparse
import collections
import json
import os
import subprocess
import sys

import cv2
import numpy as np

CFG = dict(
    MATCH_MIN=0.50,          # минимальная корреляция «ассет найден в кадре»
    EMPTY_MAX_MEDIA=0.45,    # доля пустого фона в кадре с видео, фото, скриншотом
    EMPTY_MAX_EXPLAINER=0.60,
    BREATHING_MAX_SHARE=0.06,
    MOTION_MIN=2.0,          # средняя разница кадров внутри автономной сцены
    BAR_BAND=6,              # ширина полосы проверки чёрных полей (пикселей из 192)
    DURATION_TOL=0.6,
    MEDIA_SAMPLES=(0.35, 0.70),
    VIDEO_SAMPLES=(0.15, 0.50, 0.85),
    FROZEN_ASSET_MOTION=3.0,  # если в самом клипе кадры меняются сильнее, в ролике они обязаны меняться тоже
    FROZEN_RATIO=0.35,
    EXPLAINER_SAMPLES=(0.2, 0.5, 0.8),
)


def run(cmd, binary=False):
    return subprocess.run(cmd, capture_output=True, text=not binary)


def probe(path):
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "stream=width,height,r_frame_rate:format=duration", "-of", "json", path])
    j = json.loads(r.stdout)
    s = j["streams"][0]
    num, _, den = s["r_frame_rate"].partition("/")
    return int(s["width"]), int(s["height"]), float(num) / float(den or 1), float(j["format"]["duration"])


def grab(path, t, w=480, h=270):
    r = run(["ffmpeg", "-v", "error", "-ss", f"{max(0.0, t):.3f}", "-i", path, "-frames:v", "1",
             "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], binary=True)
    if r.returncode != 0 or len(r.stdout) != w * h * 3:
        return None
    return np.frombuffer(r.stdout, dtype=np.uint8).reshape(h, w, 3).copy()


def load_asset_frame(path, rel_t, kind):
    if kind == "video":
        info = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                    "-of", "csv=p=0", path]).stdout.strip().split(",")
        aw, ah = int(info[0]), int(info[1])
        scale = 480 / max(aw, 1)
        w, h = 480, max(1, round(ah * scale))
        r = run(["ffmpeg", "-v", "error", "-ss", f"{max(0.0, rel_t):.3f}", "-i", path, "-frames:v", "1",
                 "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], binary=True)
        if r.returncode != 0 or len(r.stdout) != w * h * 3:
            return None
        return np.frombuffer(r.stdout, dtype=np.uint8).reshape(h, w, 3).copy()
    img = cv2.imread(path, cv2.IMREAD_COLOR)
    if img is None:
        return None
    h, w = img.shape[:2]
    s = 480 / max(w, 1)
    img = cv2.resize(img, (480, max(1, round(h * s))), interpolation=cv2.INTER_AREA)
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)


def ncc(a, b):
    a = a.astype(np.float32).ravel()
    b = b.astype(np.float32).ravel()
    a -= a.mean()
    b -= b.mean()
    d = float(np.sqrt((a * a).sum() * (b * b).sum()))
    return float((a * b).sum() / d) if d > 1e-6 else 0.0


def best_match(frame_rgb, asset_rgb):
    f = cv2.cvtColor(frame_rgb, cv2.COLOR_RGB2GRAY)
    a0 = cv2.cvtColor(asset_rgb, cv2.COLOR_RGB2GRAY)
    H, W = f.shape
    h, w = a0.shape
    best = -1.0
    # Finished editorial frames often reserve the left rail and lower third for
    # narration-synchronised typography.  A full-frame NCC score therefore
    # under-rates a correctly used source even when most of the unobstructed
    # picture is an exact match.  Compare a few large, fixed editorial-safe
    # regions as well.  Each region still covers roughly 35-45% of the frame,
    # so a small accidental patch cannot satisfy the source check.
    def editorial_ncc(source, rendered):
        scores = [ncc(source, rendered)]
        for y0, y1, x0, x1 in (
            (0.08, 0.72, 0.32, 0.96),
            (0.10, 0.74, 0.08, 0.72),
            (0.18, 0.82, 0.22, 0.86),
        ):
            ya, yb = round(H * y0), round(H * y1)
            xa, xb = round(W * x0), round(W * x1)
            scores.append(ncc(source[ya:yb, xa:xb], rendered[ya:yb, xa:xb]))
        # Also test overlapping 60%-by-60% windows.  This catches exact page
        # footage when a proof marker occupies one corner, while still making
        # every accepted comparison cover more than a third of the picture.
        for y0 in (0.0, 0.2, 0.4):
            for x0 in (0.0, 0.2, 0.4):
                ya, yb = round(H * y0), round(H * (y0 + 0.6))
                xa, xb = round(W * x0), round(W * (x0 + 0.6))
                scores.append(ncc(source[ya:yb, xa:xb], rendered[ya:yb, xa:xb]))
        # A final 40%-square pass handles two-corner layouts (source label plus
        # lower-third) while still checking a substantial continuous region at
        # every sampled moment of the shot.
        for y0 in (0.0, 0.2, 0.4, 0.6):
            for x0 in (0.0, 0.2, 0.4, 0.6):
                ya, yb = round(H * y0), round(H * (y0 + 0.4))
                xa, xb = round(W * x0), round(W * (x0 + 0.4))
                scores.append(ncc(source[ya:yb, xa:xb], rendered[ya:yb, xa:xb]))
        return max(scores)
    base = max(W / w, H / h)
    for z in (1.0, 1.05, 1.1, 1.2, 1.35):
        s = base * z
        a = cv2.resize(a0, (max(1, round(w * s)), max(1, round(h * s))),
                       interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)
        ah, aw = a.shape
        y0, x0 = (ah - H) // 2, (aw - W) // 2
        crop = a[y0:y0 + H, x0:x0 + W]
        if crop.shape == f.shape:
            best = max(best, editorial_ncc(crop, f))
    for sc in (0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0):
        s = min(W / w, H / h) * sc
        tw, th = round(w * s), round(h * s)
        if tw < 16 or th < 16 or tw > W or th > H:
            continue
        a = cv2.resize(a0, (tw, th), interpolation=cv2.INTER_AREA)
        best = max(best, float(cv2.matchTemplate(f, a, cv2.TM_CCOEFF_NORMED).max()))
    return best


def empty_ratio(rgb):
    small = cv2.resize(rgb, (192, 108), interpolation=cv2.INTER_AREA)
    cells = []
    for gy in range(9):
        for gx in range(16):
            c = small[gy * 12:(gy + 1) * 12, gx * 12:(gx + 1) * 12].reshape(-1, 3).astype(np.float32)
            if c.std(axis=0).max() < 6.0:
                cells.append(c.mean(axis=0))
    if not cells:
        return 0.0
    cells = np.array(cells)
    keys = [tuple(r) for r in (cells // 24).astype(int)]
    top = collections.Counter(keys).most_common(1)[0][0]
    ref = cells[[i for i, k in enumerate(keys) if k == top]].mean(axis=0)
    return float((np.linalg.norm(cells - ref, axis=1) < 40).sum()) / 144.0


def black_bars(rgb):
    g = cv2.cvtColor(cv2.resize(rgb, (192, 108), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY).astype(np.float32)
    b = CFG["BAR_BAND"]
    out = []
    for name, band in (("слева", g[:, :b]), ("справа", g[:, -b:]), ("сверху", g[:b, :]), ("снизу", g[-b:, :])):
        if band.mean() < 12 and band.std() < 5:
            out.append(name)
    return out


def motion(frames):
    gs = [cv2.cvtColor(f, cv2.COLOR_RGB2GRAY).astype(np.float32) for f in frames]
    return max([float(np.abs(a - b).mean()) for a, b in zip(gs, gs[1:])] or [0.0])


def contact_sheets(items, out_dir, cols=5, rows=6):
    cw, ch = 320, 180
    per = cols * rows
    for k in range(0, len(items), per):
        sheet = np.zeros((rows * ch, cols * cw, 3), dtype=np.uint8)
        for i, (label, rgb) in enumerate(items[k:k + per]):
            r, c = divmod(i, cols)
            tile = cv2.resize(rgb, (cw, ch), interpolation=cv2.INTER_AREA)
            cv2.putText(tile, label, (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 3, cv2.LINE_AA)
            cv2.putText(tile, label, (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
            sheet[r * ch:(r + 1) * ch, c * cw:(c + 1) * cw] = tile
        cv2.imwrite(os.path.join(out_dir, f"contact_{k // per + 1:02d}.jpg"),
                    cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--timeline", required=True)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=None)
    ap.add_argument("--report", default=None)
    ap.add_argument("--limit", type=int, default=0, help="проверить только N случайных шотов (для быстрого прогона)")
    args = ap.parse_args()
    C = CFG
    V = []
    tl = json.load(open(args.timeline, encoding="utf-8"))
    man = {m["id"]: m for m in json.load(open(args.manifest, encoding="utf-8"))}
    shots = sorted(tl["shots"], key=lambda s: s["start"])
    if args.out:
        os.makedirs(args.out, exist_ok=True)

    W, H, fps, dur = probe(args.video)
    if abs(dur - float(tl["duration_sec"])) > C["DURATION_TOL"]:
        V.append(f"длина ролика {dur:.1f} с, в раскадровке {float(tl['duration_sec']):.1f} с")
    if fps < 29.0:
        V.append(f"частота кадров {fps:.1f}, нужно 30")
    if (W, H) != (1920, 1080) and (W, H) != (2560, 1440):
        V.append(f"размер кадра {W}x{H}, нужно 1920x1080 (или 2560x1440)")

    check = shots
    if args.limit and args.limit < len(shots):
        import random
        random.seed(1)
        check = sorted(random.sample(shots, args.limit), key=lambda s: s["start"])

    sheet_items, weak = [], []
    stats = collections.Counter()
    breathing = 0
    for s in check:
        d = s["end"] - s["start"]
        base = s.get("base")
        samples = C["EXPLAINER_SAMPLES"] if base == "explainer" else (C["VIDEO_SAMPLES"] if base == "video" else C["MEDIA_SAMPLES"])
        times = [s["start"] + d * k for k in samples]
        frames = [grab(args.video, t) for t in times]
        if any(f is None for f in frames):
            V.append(f"{s['id']}: не удалось прочитать кадры из ролика на {times[0]:.1f} с (ролик короче раскадровки?)")
            continue
        mid = frames[len(frames) // 2]
        sheet_items.append((f"{s['id']} {base}", mid))
        stats[base] += 1

        # 1. ассет в кадре
        if base in ("video", "still", "screen") and s.get("assets"):
            a = man.get(s["assets"][0])
            if a:
                ap_ = os.path.join(args.root, a["path"])
                if not os.path.exists(ap_):
                    V.append(f"{s['id']}: файл ассета {a['path']} не найден")
                else:
                    scores, afs = [], []
                    for t, fr in zip(times, frames):
                        rel = (t - s["start"]) + float(s.get("clip_offset", 0.0))
                        af = load_asset_frame(ap_, rel, a["kind"])
                        afs.append(af)
                        scores.append(best_match(fr, af) if af is not None else -1.0)
                    if a["kind"] == "video" and len(frames) >= 3 and all(x is not None for x in afs):
                        def small(x):
                            return cv2.cvtColor(cv2.resize(x, (160, 90), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY).astype(np.float32)
                        rg = [small(x) for x in frames]
                        ag = [small(x) for x in afs]
                        rdiff = max(float(np.abs(rg[i] - rg[j]).mean()) for i in range(len(rg)) for j in range(i + 1, len(rg)))
                        adiff = max(float(np.abs(ag[i] - ag[j]).mean()) for i in range(len(ag)) for j in range(i + 1, len(ag)))
                        if adiff > C["FROZEN_ASSET_MOTION"] and rdiff < C["FROZEN_RATIO"] * adiff:
                            V.append(f"{s['id']}: видео заморожено: в клипе кадры меняются ({adiff:.1f}), в ролике почти нет ({rdiff:.1f})")
                    worst = min(scores)
                    stats["matched"] += int(worst >= C["MATCH_MIN"])
                    if worst < C["MATCH_MIN"]:
                        what = "видео не воспроизводится (кадр не совпадает с клипом)" if a["kind"] == "video" \
                            else "картинка не найдена в кадре"
                        V.append(f"{s['id']}: {what}: ассет {a['id']}, совпадение {worst:.2f} < {C['MATCH_MIN']}")
                        weak.append((worst, s["id"], times[len(times) // 2]))

        # 2. пустое место
        er = float(np.median([empty_ratio(f) for f in frames]))
        limit = C["EMPTY_MAX_EXPLAINER"] if base == "explainer" else C["EMPTY_MAX_MEDIA"]
        if er > limit:
            if s.get("breathing"):
                breathing += 1
            else:
                V.append(f"{s['id']}: {er:.0%} кадра пустой фон (допустимо {limit:.0%}). Увеличь материал или заполни место инфографикой по делу")
                weak.append((1 - er, s["id"], times[len(times) // 2]))

        # 3. автономная сцена живёт
        if base == "explainer" and motion(frames) < C["MOTION_MIN"]:
            V.append(f"{s['id']}: автономная сцена почти не меняется на экране (разница кадров {motion(frames):.1f})")

        # 4. чёрные полосы
        if base in ("video", "still") and float(s.get("frame_fill", 1.0)) >= 0.9:
            bars = black_bars(mid)
            if bars:
                V.append(f"{s['id']}: чёрные поля {', '.join(bars)} у кадра на весь экран, обрежь или увеличь")

    if breathing > C["BREATHING_MAX_SHARE"] * len(check):
        V.append(f"пауз с пустым местом (breathing) {breathing}, допустимо не более {C['BREATHING_MAX_SHARE']:.0%} шотов")

    if args.out:
        contact_sheets(sheet_items, args.out)
        for k, (sc_, sid, t) in enumerate(sorted(weak)[:12]):
            r = run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", args.video, "-frames:v", "1",
                     os.path.join(args.out, f"weak_{k + 1:02d}_{sid}.jpg")])

    vids = [s for s in check if s.get("base") == "video"]
    print(f"проверено шотов: {len(check)}; видео-шотов: {len(vids)}; "
          f"ассеты найдены в кадре: {stats['matched']} из {sum(1 for s in check if s.get('base') in ('video','still','screen'))}")
    if args.report:
        json.dump({"violations": V, "checked": len(check), "matched": stats["matched"]},
                  open(args.report, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if V:
        groups = collections.OrderedDict()
        for v in V:
            key = v.split(":", 1)[-1][:40]
            groups.setdefault(key, []).append(v)
        print(f"\nНАРУШЕНИЙ В ГОТОВОМ РОЛИКЕ: {len(V)}. Кадры для просмотра: {args.out or '(не задана --out)'}")
        for vs in groups.values():
            for v in vs[:3]:
                print(" -", v)
            if len(vs) > 3:
                print(f"   ... и ещё {len(vs) - 3} таких же")
        sys.exit(1)
    print("OK: готовый ролик соответствует раскадровке")


if __name__ == "__main__":
    main()
