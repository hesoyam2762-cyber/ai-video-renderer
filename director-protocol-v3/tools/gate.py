#!/usr/bin/env python3
"""
gate.py: единственный разрешённый способ отрендерить и сдать ролик.

  python tools/gate.py render  --id V01 [--render-cmd "..."] [--prev-timelines work/V00/timeline.json]
                               [--prev-scenes src/scenes/V00] [--limit 0]
  python tools/gate.py require --id V01

render:  check_assets -> validate (должен пройти) -> рендер -> audit_render (должен пройти)
         -> out/<id>/gate_report.json с хэшами файлов.
require: проверяет, что gate_report.json зелёный и относится именно к текущему mp4 и timeline.json.
         Загружать ролик на YouTube можно только после успешного require.

Команда рендера по умолчанию использует {out} как путь итогового файла. Её можно заменить через --render-cmd.
Рендерить напрямую (npx remotion render ...) в обход gate.py нельзя: такой ролик не принимается.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_RENDER = ("npx remotion render src/index.ts Main {out} --codec=h264 --crf=14 --x264-preset=slow "
                  "--image-format=png --pixel-format=yuv420p")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def step(title, cmd, shell=False):
    print(f"\n=== {title}")
    t0 = time.time()
    r = subprocess.run(cmd, shell=shell)
    print(f"=== {title}: код {r.returncode}, {time.time() - t0:.0f} с")
    return r.returncode


def cmd_render(a):
    work = a.work or f"work/{a.id}"
    out = a.out or f"out/{a.id}"
    os.makedirs(out, exist_ok=True)
    final = os.path.join(out, "final.mp4")
    timeline = os.path.join(work, "timeline.json")
    words = os.path.join(work, "words.json")
    manifest = os.path.join(a.assets, "manifest.json")
    rep = {"id": a.id, "time": time.strftime("%Y-%m-%d %H:%M:%S"), "steps": {}}

    # 1. замеры ассетов (брак неиспользуемых файлов здесь не блокирует, блокирует validate по используемым)
    step("замеры ассетов", [sys.executable, os.path.join(HERE, "check_assets.py"), "--assets", a.assets])

    # 2. проверка раскадровки: блокирует
    v_report = os.path.join(out, "validate_report.json")
    cmd = [sys.executable, os.path.join(HERE, "validate.py"), "--timeline", timeline, "--manifest", manifest,
           "--root", ".", "--report", v_report]
    if os.path.exists(words):
        cmd += ["--words", words]
    if a.prev_scenes:
        cmd += ["--prev-scenes"] + a.prev_scenes
    if a.prev_timelines:
        cmd += ["--prev-timelines"] + a.prev_timelines
    code = step("проверка раскадровки (validate.py)", cmd)
    rep["steps"]["validate"] = code
    if code != 0:
        json.dump(rep, open(os.path.join(out, "gate_report.json"), "w"), ensure_ascii=False, indent=1)
        print("\nСТОП: раскадровка не прошла проверки. Рендерить нельзя. Исправь решения и запусти снова.")
        sys.exit(1)

    # 3. рендер
    render_cmd = (a.render_cmd or DEFAULT_RENDER).replace("{out}", final)
    if os.path.exists(final):
        os.remove(final)
    code = step("рендер", render_cmd, shell=True)
    rep["steps"]["render"] = code
    if code != 0 or not os.path.exists(final):
        json.dump(rep, open(os.path.join(out, "gate_report.json"), "w"), ensure_ascii=False, indent=1)
        print("\nСТОП: рендер не удался.")
        sys.exit(1)

    # 4. проверка готового ролика: блокирует
    cmd = [sys.executable, os.path.join(HERE, "audit_render.py"), "--video", final, "--timeline", timeline,
           "--manifest", manifest, "--root", ".", "--out", os.path.join(out, "audit"),
           "--report", os.path.join(out, "audit_report.json")]
    if a.limit:
        cmd += ["--limit", str(a.limit)]
    code = step("проверка готового ролика по кадрам (audit_render.py)", cmd)
    rep["steps"]["audit"] = code
    rep["limited_audit"] = bool(a.limit)
    rep["final_sha256"] = sha256(final)
    rep["timeline_sha256"] = sha256(timeline)
    rep["ok"] = all(v == 0 for v in rep["steps"].values()) and not a.limit
    json.dump(rep, open(os.path.join(out, "gate_report.json"), "w"), ensure_ascii=False, indent=1)
    if code != 0:
        print(f"\nСТОП: в готовом ролике найдены нарушения. Посмотри кадры в {out}/audit, исправь и запусти снова.")
        sys.exit(1)
    if a.limit:
        print("\nВыборочная проверка пройдена, но для сдачи нужна полная (без --limit).")
        sys.exit(2)
    print(f"\nГОТОВО: ворота пройдены. Отчёт: {out}/gate_report.json")


def cmd_require(a):
    out = a.out or f"out/{a.id}"
    final = os.path.join(out, "final.mp4")
    rep_path = os.path.join(out, "gate_report.json")
    work = a.work or f"work/{a.id}"
    timeline = os.path.join(work, "timeline.json")
    if not os.path.exists(rep_path):
        sys.exit("ОТКАЗ: нет gate_report.json. Ролик не прошёл ворота. Запусти: python tools/gate.py render")
    rep = json.load(open(rep_path, encoding="utf-8"))
    if not rep.get("ok"):
        sys.exit("ОТКАЗ: отчёт ворот не зелёный. Публикация запрещена.")
    if not os.path.exists(final) or sha256(final) != rep.get("final_sha256"):
        sys.exit("ОТКАЗ: final.mp4 изменён после прохождения ворот или отсутствует.")
    if not os.path.exists(timeline) or sha256(timeline) != rep.get("timeline_sha256"):
        sys.exit("ОТКАЗ: timeline.json изменён после прохождения ворот.")
    print("OK: ворота пройдены, ролик можно загружать.")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("render", "require"):
        p = sub.add_parser(name)
        p.add_argument("--id", required=True)
        p.add_argument("--work", default=None)
        p.add_argument("--out", default=None)
        if name == "render":
            p.add_argument("--assets", default="assets")
            p.add_argument("--render-cmd", default=None)
            p.add_argument("--prev-scenes", nargs="*", default=[])
            p.add_argument("--prev-timelines", nargs="*", default=[])
            p.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    (cmd_render if a.cmd == "render" else cmd_require)(a)


if __name__ == "__main__":
    main()
