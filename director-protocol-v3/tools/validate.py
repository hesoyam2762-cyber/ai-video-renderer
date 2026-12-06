#!/usr/bin/env python3
"""
validate.py: жёсткие проверки раскадровки. Рендерить можно только при коде возврата 0.

Запуск:
  python tools/validate.py --timeline work/V01/timeline.json --manifest assets/manifest.json \
      --words work/V01/words.json --root . [--prev-scenes src/scenes/V00 src/scenes/V99]

Формат timeline.json описан в docs/04_build_render.md.
Все пороги в словаре CFG ниже. Менять их без разрешения автора нельзя.
"""
import argparse
import collections
import json
import math
import os
import re
import sys

CFG = dict(
    VIDEO_MIN=5.0, VIDEO_MAX=8.0,
    STILL_MIN=3.0, STILL_MAX=7.0,
    SCREEN_MIN=3.0, SCREEN_MAX=8.0,
    MEME_MIN=1.0, MEME_MAX=4.0,
    EXPL_MIN=8.0, EXPL_MAX=30.0,
    VIDEO_SHARE_MIN=0.35,
    STILL_SHARE_MIN=0.25, STILL_SHARE_MAX=0.35,
    EXPL_SHARE_MIN=0.25, EXPL_SHARE_MAX=0.35,
    MEME_SHARE_MAX=0.04, GEN_SHARE_MAX=0.05,
    REAL_ON_SCREEN_MIN=0.65,
    MAX_VIDEO_GAP=60.0, HOOK_SEC=40.0, HOOK_VIDEOS_MIN=4,
    MAX_STILLS_IN_ROW=3, MAX_EXPL_SCENES_IN_ROW=2,
    CALLBACK_GAP=180.0, PHASH_NEAR=6,
    HARD_CUT_MIN=0.40, HARD_CUT_MAX=0.60,
    DESIGNED_MAX_SHARE=0.25,
    MOTION_MAX_SHARE=0.15, MOTION_TYPES_MAX_REQUIRED=10,
    TRANSITION_TYPES_MIN=8, TRANSITION_TYPES_MIN_LONG=10, LONG_SEC=1500,
    SHOT_TYPES_MIN=12, SHOT_TYPES_MIN_SHORT=8,
    BEATS_MIN=6, BEAT_MAX_GAP=2.5,
    FRAME_FILL_MIN=0.60, FRAME_FILL_FLOOR=0.40, TEXT_PX_MIN=26, BREATHING_MAX_SHARE=0.06,
    FINGERPRINT_SAME_NEIGHBOR=3, FINGERPRINT_SAME_ANY=5,
    SCENE_CODE_JACCARD_MAX=0.60, STRUCT_JACCARD_MAX=0.70,
    OVERLAY_TIME_MIN=0.70, OVERLAY_OPS_MIN=14, OVERLAY_OP_MAX_SHARE=0.15, OVERLAY_COMBO_WINDOW=8, OVERLAY_FP_SAME_MAX=2,
    PLAN_LONG_SEC=12.0, PLAN_SEC_EACH=8.0, PLAN_MIN=3,
    AXIS_MAX_SHARE=0.15, AXIS_MAX_SHARE_RELATION=0.25,
    SYNC_EARLY=0.30, SYNC_LATE=0.15,
    SHARP_MIN_IMG=30.0, SHARP_MIN_VID=20.0, BPP_MIN=0.7,
    VIDEO_MBPS_MIN=3.5, VIDEO_MIN_HEIGHT=1080, VIDEO_ZOOM_TOL=0.92,
)

BASES = {"video", "still", "screen", "explainer", "meme", "generated"}
WHY = {"reveal", "contrast", "cause_effect", "zoom_context", "proof",
       "match", "beat", "emphasis", "topic_shift", "callback"}
AXES = {
    "space": {"board", "diorama", "map", "strip", "strata", "wall", "orbit", "shaft", "flatlay", "device", "page", "void"},
    "data_repr": {"length", "area", "height_tower", "dot_density", "map_distance", "brightness", "object_count",
                  "time_ribbon", "scale_zoom", "weight_physics", "fill_level", "branch_tree", "flow_width", "ranking_podium"},
    "camera": {"static_accent", "orbit", "fly_along", "zoom_chain", "rack_focus", "handheld", "topdown_glide",
               "parallax_drift", "push_pull", "whip"},
    "reveal": {"draw_on", "mask_wipe", "grow_from_point", "page_turn", "disassemble", "drop_settle", "stamp_print",
               "develop", "cutaway", "peel", "unfold", "pin_to_board"},
    "relation": {"over", "inside", "instead", "around", "through", "behind", "freeze_annotate", "none"},
}
FP_FIELDS = tuple(AXES) + ("metaphor",)
OPS = {"lens", "measure", "ghost", "liftout", "compare_known", "tether", "dim_focus", "path_trace", "inset_map",
       "time_strip", "before_after", "counter_in_world", "stack_sort", "flow_density", "morph_shape", "gauge",
       "bar_physical", "cutaway", "label_stamp", "redact_reveal", "split_media", "grow_from_point",
       "annotation_chain", "scale_ladder", "parallax_text", "ghost_trail", "freeze_annotate", "highlight_marker",
       "bracket_group"}
OV_FP = ("layout", "entry", "reveal", "motion", "form")
CONSTRAINTS = {"one_line", "physical_model", "camera_never_stops", "one_color_vs_all", "depth_layers", "minimal_text",
               "scale_shift", "cutaway", "assembly", "map_world", "tabletop", "stage", "split_time",
               "particles_as_data", "typographic_architecture", "ink_drawing"}
MOTIONS = {"ink_draw", "paper_mech", "optics", "instruments", "letterpress", "tabletop"}
# Единственные модули kit, которые можно импортировать в сцену. Любой другой общий компонент запрещён.
ATOMS = {"Text", "Line", "Ticks", "Leader", "Stamp", "Cutout", "Caliper", "Counter", "Mask", "CameraRig", "Paper", "Grain"}
ALLOWED_KIT = {"tokens", "words"} | ATOMS
ALLOWED_PKG = re.compile(r"^(react|remotion|three(/[\w./-]+)?|d3-[a-z-]+|topojson-client|world-atlas|roughjs|@remotion/[a-z-]+(/[a-z-]+)?|@react-three/(fiber|drei))$")
BAD_IMPORT_NAME = re.compile(r"(Chart|Infographic|StatCard|NodeGraph|Timeline|InfoCard|Template|Dashboard)", re.I)
KEEP = set("""const let var return if else for while map filter reduce function export default import from as new true false null
undefined spring interpolate useCurrentFrame useVideoConfig Easing bezier AbsoluteFill Img OffthreadVideo Sequence Series
staticFile random evolvePath getLength getPointAtLength noise2D noise3D svg g path circle rect line polyline polygon ellipse
text tspan defs mask clipPath linearGradient radialGradient stop filter feTurbulence feDisplacementMap feGaussianBlur
feColorMatrix use div span img video canvas style transform translate scale rotate opacity transformOrigin clamp
extrapolateLeft extrapolateRight stroke strokeWidth strokeDasharray strokeDashoffset fill cx cy r x y width height d
position absolute display flex ThreeCanvas mesh group camera Math sin cos PI abs min max round floor""".split())
PALETTES = {"vermilion", "ultramarine", "saffron", "rose", "viridian"}
TYPE_PAIRS = {"magazine", "instrument", "poster"}
TEXTURES = {"paper", "riso", "film", "metal", "ceramic"}

V = []


def bad(msg):
    V.append(msg)


def popcount(x):
    return bin(x).count("1")


def runs_too_long(seq, max_run):
    out = []
    run = 1
    for i in range(1, len(seq)):
        run = run + 1 if seq[i] == seq[i - 1] else 1
        if run > max_run:
            out.append(i)
    return out


def abab(seq):
    return [i for i in range(len(seq) - 3)
            if seq[i] == seq[i + 2] and seq[i + 1] == seq[i + 3] and seq[i] != seq[i + 1]]


def code_tokens(text):
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
    text = re.sub(r"//[^\n]*", " ", text)
    text = re.sub(r"`[^`]*`|\"[^\"\n]*\"|'[^'\n]*'", " S ", text)
    text = re.sub(r"\b\d+(\.\d+)?\b", " N ", text)
    return re.findall(r"[A-Za-z_]\w*|[^\s\w]", text)


def struct_tokens(text):
    toks = code_tokens(text)
    return [x if (x in KEEP or not re.match(r"[A-Za-z_]", x)) else "I" for x in toks]


IMPORT_RE = re.compile(r"(?:import|export)\s[^;]*?from\s+[\"']([^\"']+)[\"']", re.S)
NAMES_RE = re.compile(r"import\s*\{([^}]*)\}\s*from", re.S)


def import_problems(text):
    out = []
    for m in IMPORT_RE.finditer(text):
        mod = m.group(1)
        if mod.startswith("."):
            parts = mod.rstrip("/").split("/")
            if "kit" in parts and parts[-1] in ALLOWED_KIT:
                continue
            out.append(f"импорт «{mod}»: из kit разрешены только {sorted(ALLOWED_KIT)}; чужие сцены и общие компоненты запрещены")
        elif not ALLOWED_PKG.match(mod):
            out.append(f"пакет «{mod}» не разрешён в сцене (recharts, xyflow, UI-наборы дают шаблонные графики)")
    for m in NAMES_RE.finditer(text):
        for name in re.split(r"[,\s]+", m.group(1)):
            if name and BAD_IMPORT_NAME.search(name):
                out.append(f"импорт компонента «{name}»: готовые графики и инфографики запрещены, рисуй под сцену")
    return out


FORBIDDEN_CODE = [
    (r"@keyframes", "CSS @keyframes"), (r"\banimation\s*:", "CSS animation"), (r"\btransition\s*:", "CSS transition"),
    (r"framer-motion", "framer-motion"), (r"\bsetTimeout\b", "setTimeout"), (r"requestAnimationFrame", "requestAnimationFrame"),
    (r"Date\.now", "Date.now"), (r"Math\.random", "Math.random без seed (используй random из remotion)"),
    (r"\banimate-[a-z]", "класс Tailwind animate-*"), (r"\btransition-[a-z]", "класс Tailwind transition-*"),
]


def code_problems(text):
    raw = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
    raw = re.sub(r"//[^\n]*", " ", raw)
    out = []
    for pat, name in FORBIDDEN_CODE:
        if re.search(pat, raw):
            out.append(f"запрещено {name}: рендер покадровый, всё анимируется от useCurrentFrame (docs/08)")
    if "useCurrentFrame" not in raw:
        out.append("нет useCurrentFrame: без него сцена статична")
    return out


def shingles(tokens, n=4):
    return {tuple(tokens[i:i + n]) for i in range(max(0, len(tokens) - n + 1))}


def jaccard(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--timeline", required=True)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--words", default=None)
    ap.add_argument("--root", default=".")
    ap.add_argument("--prev-scenes", nargs="*", default=[])
    ap.add_argument("--prev-timelines", nargs="*", default=[])
    ap.add_argument("--report", default=None)
    args = ap.parse_args()

    tl = json.load(open(args.timeline, encoding="utf-8"))
    man = {m["id"]: m for m in json.load(open(args.manifest, encoding="utf-8"))}
    shots = sorted(tl["shots"], key=lambda s: s["start"])
    scenes = {s["id"]: s for s in tl.get("scenes", [])}
    total = float(tl["duration_sec"])
    C = CFG

    # ---------- 0. дизайн-набор ----------
    des = tl.get("design", {})
    if des.get("palette") not in PALETTES:
        bad(f"design.palette должна быть одной из {sorted(PALETTES)}")
    if des.get("type_pair") not in TYPE_PAIRS:
        bad(f"design.type_pair должна быть одной из {sorted(TYPE_PAIRS)}")
    if des.get("texture") not in TEXTURES:
        bad(f"design.texture должна быть одной из {sorted(TEXTURES)}")
    if des.get("motion") not in MOTIONS:
        bad(f"design.motion должна быть одной из {sorted(MOTIONS)}")
    if not des.get("signature"):
        bad("design.signature: укажи фирменный приём ролика")
    for pt in args.prev_timelines:
        if os.path.exists(pt):
            pd = json.load(open(pt, encoding="utf-8")).get("design", {})
            if all(pd.get(k) == des.get(k) for k in ("palette", "type_pair", "texture")):
                bad(f"дизайн-набор (палитра, шрифты, материал) совпадает с роликом {pt}, выбери другой")

    # ---------- 1. непрерывность раскадровки ----------
    prev_end = 0.0
    for s in shots:
        if s.get("base") not in BASES:
            bad(f"{s['id']}: base должен быть один из {sorted(BASES)}")
        if abs(s["start"] - prev_end) > 0.05:
            bad(f"{s['id']}: щель или наложение, начало {s['start']:.2f}, ожидалось {prev_end:.2f}")
        prev_end = s["end"]
    if abs(prev_end - total) > 0.1:
        bad(f"раскадровка кончается на {prev_end:.2f}, а ролик длится {total:.2f}")

    # ---------- 2. длины шотов ----------
    limits = {"video": (C["VIDEO_MIN"], C["VIDEO_MAX"]), "still": (C["STILL_MIN"], C["STILL_MAX"]),
              "screen": (C["SCREEN_MIN"], C["SCREEN_MAX"]), "meme": (C["MEME_MIN"], C["MEME_MAX"])}
    for s in shots:
        d = s["end"] - s["start"]
        if s.get("base") in limits:
            lo, hi = limits[s["base"]]
            if not (lo - 0.05 <= d <= hi + 0.05):
                bad(f"{s['id']}: {s['base']} длится {d:.2f} с, допустимо {lo}–{hi}")

    # ---------- 3. баланс по экранному времени ----------
    t_by = collections.Counter()
    for s in shots:
        t_by[s.get("base")] += s["end"] - s["start"]
    share = {k: v / total for k, v in t_by.items()}
    real_time = t_by["video"] + t_by["still"] + t_by["screen"]
    for s in shots:
        if s.get("base") == "explainer" and scenes.get(s.get("scene"), {}).get("real_assets"):
            real_time += s["end"] - s["start"]
    if share.get("video", 0) < C["VIDEO_SHARE_MIN"]:
        bad(f"видео {share.get('video', 0):.0%} экранного времени, нужно не менее {C['VIDEO_SHARE_MIN']:.0%}")
    stills = share.get("still", 0) + share.get("screen", 0)
    if not (C["STILL_SHARE_MIN"] <= stills <= C["STILL_SHARE_MAX"]):
        bad(f"фото и скриншоты {stills:.0%}, нужно {C['STILL_SHARE_MIN']:.0%}–{C['STILL_SHARE_MAX']:.0%} (иначе слайд-шоу)")
    ex = share.get("explainer", 0)
    if not (C["EXPL_SHARE_MIN"] <= ex <= C["EXPL_SHARE_MAX"]):
        bad(f"объясняющие Remotion-сцены {ex:.0%}, нужно {C['EXPL_SHARE_MIN']:.0%}–{C['EXPL_SHARE_MAX']:.0%}")
    if share.get("meme", 0) > C["MEME_SHARE_MAX"]:
        bad(f"мемов {share['meme']:.0%}, не более {C['MEME_SHARE_MAX']:.0%}")
    if share.get("generated", 0) > C["GEN_SHARE_MAX"]:
        bad(f"генерации {share['generated']:.0%}, не более {C['GEN_SHARE_MAX']:.0%}")
    if real_time / total < C["REAL_ON_SCREEN_MIN"]:
        bad(f"реальных материалов на экране {real_time / total:.0%}, нужно не менее {C['REAL_ON_SCREEN_MIN']:.0%}")

    # ---------- 4. видео равномерно ----------
    vids = [s for s in shots if s.get("base") == "video"]
    marks = [0.0] + [s["start"] for s in vids] + [total]
    marks.sort()
    gaps = [(b - a, a) for a, b in zip(marks, marks[1:])]
    worst = max(gaps)
    if worst[0] > C["MAX_VIDEO_GAP"] + 8.0:
        bad(f"промежуток без видео {worst[0]:.0f} с начиная с {worst[1]:.0f} с, допустимо {C['MAX_VIDEO_GAP']:.0f}")
    if sum(1 for s in vids if s["start"] < C["HOOK_SEC"]) < C["HOOK_VIDEOS_MIN"]:
        bad(f"в первые {C['HOOK_SEC']:.0f} с меньше {C['HOOK_VIDEOS_MIN']} видеофрагментов")

    # ---------- 4а. заполнение кадра и читаемость ----------
    for s in shots:
        if s.get("base") not in ("video", "still", "screen"):
            continue
        ff = s.get("frame_fill")
        if not isinstance(ff, (int, float)):
            bad(f"{s['id']}: укажи frame_fill (какую долю кадра занимает главный материал, 0–1)")
            continue
        if ff < C["FRAME_FILL_FLOOR"]:
            bad(f"{s['id']}: материал занимает {ff:.0%} кадра, меньше {C['FRAME_FILL_FLOOR']:.0%} нельзя: покажи крупнее")
        elif ff < C["FRAME_FILL_MIN"]:
            ov_ = s.get("overlay") or {}
            if len(ov_.get("ops", [])) < 2 or len(str(s.get("space_use", "")).strip()) < 20:
                bad(f"{s['id']}: материал занимает {ff:.0%} кадра. Пустое место должно быть обосновано: укажи space_use "
                    f"(что именно заполняет остальное) и сделай оверлей из 2–3 операций, иначе покажи материал крупнее")
        if s.get("base") == "screen":
            tp = s.get("text_px")
            if not isinstance(tp, (int, float)) or tp < C["TEXT_PX_MIN"]:
                bad(f"{s['id']}: текст документа или скриншота нечитаем (text_px={tp}), нужно от {C['TEXT_PX_MIN']} px на экране: "
                    f"обрежь до нужного абзаца и увеличь")
    n_breath = sum(1 for s in shots if s.get("breathing"))
    if n_breath > C["BREATHING_MAX_SHARE"] * len(shots):
        bad(f"пауз breathing {n_breath}, допустимо не более {C['BREATHING_MAX_SHARE']:.0%} шотов")

    # ---------- 4б. оверлеи: инфографика поверх видео и фото ----------
    media = [s for s in shots if s.get("base") in ("video", "still", "screen")]
    ovs = [(s, s["overlay"]) for s in media if s.get("overlay")]
    if media:
        t_media = sum(s["end"] - s["start"] for s in media)
        t_ov = sum(s["end"] - s["start"] for s, _ in ovs)
        if t_ov / t_media < C["OVERLAY_TIME_MIN"]:
            bad(f"оверлеи покрывают {t_ov / t_media:.0%} времени видео и фото, нужно не менее {C['OVERLAY_TIME_MIN']:.0%}")
        for oid, n in collections.Counter(ov.get("id") for _, ov in ovs).items():
            if n > 1:
                bad(f"оверлей {oid} используется {n} раза: каждый оверлей делается под свой кадр")
        for s, ov in ovs:
            d = s["end"] - s["start"]
            ops = ov.get("ops", [])
            if not (1 <= len(ops) <= 3) or any(o not in OPS for o in ops):
                bad(f"{s['id']}: ops оверлея должны быть 1–3 из каталога docs/09 раздел 5.2 (сейчас {ops})")
            ex = str(ov.get("explains", "")).strip()
            if len(ex) < 20 or len(ex.split()) < 4:
                bad(f"{s['id']}: explains оверлея должен объяснять, что зритель поймёт сверх картинки (не подпись)")
            beats = ov.get("beats", [])
            if len(beats) < max(2, int(d // 3)):
                bad(f"{s['id']}: у оверлея {len(beats)} битов, нужно не менее {max(2, int(d // 3))}")
            for b in beats:
                if not isinstance(b.get("word_idx"), int) or not isinstance(b.get("t"), (int, float)) \
                        or not b.get("element") or not b.get("action"):
                    bad(f"{s['id']}: у каждого бита оверлея нужны t, word_idx, element, action")
                    break
            fpo = ov.get("fingerprint", {})
            if any(not fpo.get(k) for k in OV_FP):
                bad(f"{s['id']}: заполни fingerprint оверлея {OV_FP}")
        all_ops = [o for _, ov in ovs for o in ov.get("ops", [])]
        if len(ovs) >= 30 and all_ops:
            if len(set(all_ops)) < C["OVERLAY_OPS_MIN"]:
                bad(f"разных операций оверлеев {len(set(all_ops))}, нужно не менее {C['OVERLAY_OPS_MIN']}")
            top, cnt = collections.Counter(all_ops).most_common(1)[0]
            if cnt / len(all_ops) > C["OVERLAY_OP_MAX_SHARE"]:
                bad(f"операция «{top}» занимает {cnt / len(all_ops):.0%} применений, допустимо {C['OVERLAY_OP_MAX_SHARE']:.0%}")
        combos = [tuple(sorted(ov.get("ops", []))) for _, ov in ovs]
        for i in range(len(combos)):
            if combos[i] in combos[max(0, i - C["OVERLAY_COMBO_WINDOW"]):i]:
                bad(f"{ovs[i][0]['id']}: то же сочетание операций {list(combos[i])} уже было в пределах {C['OVERLAY_COMBO_WINDOW']} оверлеев")
                break
        for (s1, o1), (s2, o2) in zip(ovs, ovs[1:]):
            same = sum(1 for k in OV_FP if o1.get("fingerprint", {}).get(k) == o2.get("fingerprint", {}).get(k))
            if same > C["OVERLAY_FP_SAME_MAX"]:
                bad(f"оверлеи {o1.get('id')} и {o2.get('id')} совпадают по {same} из 5 полей fingerprint (шаблон)")
                break

    # ---------- 4в. видео действительно вставляется в проект ----------
    if any(s.get("base") == "video" for s in shots):
        found = False
        for dp, _, fns in os.walk(os.path.join(args.root, "src")):
            for fn in fns:
                if fn.endswith((".tsx", ".ts", ".jsx", ".js")):
                    try:
                        if "OffthreadVideo" in open(os.path.join(dp, fn), encoding="utf-8").read():
                            found = True
                    except OSError:
                        pass
        if not found:
            bad("в проекте (src) нет ни одного OffthreadVideo, а в раскадровке есть видео: видеофрагменты не вставляются")

    # ---------- 5. слайд-шоу и цепочки одинакового ----------
    still_like = [1 if s.get("base") in ("still", "screen") else 0 for s in shots]
    run = 0
    for i, v in enumerate(still_like):
        run = run + 1 if v else 0
        if run > C["MAX_STILLS_IN_ROW"]:
            bad(f"{shots[i]['id']}: больше {C['MAX_STILLS_IN_ROW']} фото подряд, вставь видео или объясняющую сцену")
            break
    expl_run, scene_seq = 0, []
    for s in shots:
        if s.get("base") == "explainer":
            if not scene_seq or scene_seq[-1] != s.get("scene"):
                scene_seq.append(s.get("scene"))
                expl_run += 1
            if expl_run > C["MAX_EXPL_SCENES_IN_ROW"]:
                bad(f"{s['id']}: больше {C['MAX_EXPL_SCENES_IN_ROW']} объясняющих сцен подряд")
                break
        else:
            scene_seq, expl_run = [], 0

    # ---------- 6. ассеты: реестр, повторы, качество ----------
    uses = collections.defaultdict(list)
    for s in shots:
        for aid in s.get("assets", []):
            uses[aid].append(s)
    for aid, ss in uses.items():
        if aid not in man:
            bad(f"{ss[0]['id']}: ассет {aid} нет в реестре")
            continue
        if len(ss) > 1:
            ss = sorted(ss, key=lambda x: x["start"])
            ok = len(ss) == 2 and ss[1].get("callback") and ss[1]["start"] - ss[0]["end"] >= C["CALLBACK_GAP"]
            if not ok:
                bad(f"ассет {aid} показан {len(ss)} раза ({', '.join(x['id'] for x in ss)}). Повтор запрещён; "
                    f"исключение: один осознанный возврат (callback=true) не раньше чем через {C['CALLBACK_GAP']:.0f} с")
    used_ids = [a for a in uses if a in man]
    for i in range(len(used_ids)):
        for j in range(i + 1, len(used_ids)):
            h1, h2 = man[used_ids[i]].get("phash"), man[used_ids[j]].get("phash")
            if h1 and h2 and popcount(int(h1, 16) ^ int(h2, 16)) <= C["PHASH_NEAR"]:
                bad(f"ассеты {used_ids[i]} и {used_ids[j]} почти одинаковые кадры (дубль)")
    for s in shots:
        for aid in s.get("assets", []):
            a = man.get(aid)
            if not a:
                continue
            if not a.get("visual_ok") or not a.get("watermark_free"):
                bad(f"{aid}: не отмечен осмотр глазами (visual_ok и watermark_free)")
            if not a.get("source_url") or not a.get("license_class"):
                bad(f"{aid}: нет source_url или license_class")
            need, zoom = s.get("display_width_px"), s.get("zoom_max")
            if s.get("base") not in ("explainer",) and (need is None or zoom is None):
                bad(f"{s['id']}: укажи display_width_px и zoom_max, чтобы проверить разрешение")
            elif need is not None and zoom is not None:
                k = C["VIDEO_ZOOM_TOL"] if a["kind"] == "video" else 1.0
                if s.get("base") == "meme":
                    k = 0.5  # мем показывается небольшим кадром, ему хватает меньше пикселей
                if a["width"] < need * zoom * k:
                    bad(f"{s['id']}: ассет {aid} {a['width']} px показан шириной {need} px с зумом до {zoom}. "
                        f"Не хватает пикселей (нужно {math.ceil(need * zoom * k)}). Уменьши размер или замени ассет")
            if a["kind"] == "image":
                if a.get("sharpness", 0) < C["SHARP_MIN_IMG"]:
                    bad(f"{aid}: мыльное изображение (резкость {a.get('sharpness')})")
                ext = os.path.splitext(a["path"])[1].lower()
                if ext in (".jpg", ".jpeg", ".webp") and a.get("bpp", 9) < C["BPP_MIN"]:
                    bad(f"{aid}: изображение сильно пережато ({a.get('bpp')} бит/пиксель)")
            else:
                meme = s.get("base") == "meme"
                min_h = 720 if meme else C["VIDEO_MIN_HEIGHT"]
                min_mbps = 2.0 if meme else C["VIDEO_MBPS_MIN"]
                if a["height"] < min_h:
                    bad(f"{aid}: видео {a['height']}p, нужно от {min_h}p")
                if a.get("bitrate_mbps", 99) < min_mbps:
                    bad(f"{aid}: низкий битрейт видео {a.get('bitrate_mbps')} Мбит/с")
                if a.get("sharpness", 99) < C["SHARP_MIN_VID"]:
                    bad(f"{aid}: мыльное видео (резкость {a.get('sharpness')})")
                if s.get("base") == "video":
                    d = s["end"] - s["start"]
                    if abs(a["duration"] - d) > 0.2 and a["duration"] < d - 0.05:
                        bad(f"{s['id']}: фрагмент {aid} длится {a['duration']:.1f} с, шот {d:.1f} с (не крутить по кругу)")

    # ---------- 7. зачем каждая склейка ----------
    for s in shots[1:]:
        if s.get("why") not in WHY:
            bad(f"{s['id']}: поле why должно быть одним из {sorted(WHY)}")
        if len(str(s.get("bridge", "")).strip()) < 8:
            bad(f"{s['id']}: опиши в bridge, что связывает этот кадр с предыдущим (объект, цвет, направление, слово)")

    # ---------- 8. разнообразие движения, переходов, типов ----------
    motion_shots = [s for s in shots if s.get("base") in ("still", "screen")]
    motions = [s.get("motion", "?") for s in motion_shots]
    if motions:
        need_types = min(C["MOTION_TYPES_MAX_REQUIRED"], max(3, len(motions) // 6))
        if len(set(motions)) < need_types:
            bad(f"видов движения картинок {len(set(motions))}, нужно не менее {need_types}")
        top, cnt = collections.Counter(motions).most_common(1)[0]
        if len(motions) >= 20 and cnt / len(motions) > C["MOTION_MAX_SHARE"]:
            bad(f"движение «{top}» занимает {cnt / len(motions):.0%} фото-шотов, допустимо {C['MOTION_MAX_SHARE']:.0%}")
        for i in runs_too_long(motions, 1):
            bad(f"{motion_shots[i]['id']}: то же движение «{motions[i]}» два раза подряд")
            break
        if abab(motions):
            bad("чередование движений A-B-A-B")
    trans = [s.get("transition_in", "cut") for s in shots[1:]]
    if trans:
        cuts = sum(1 for t in trans if t == "cut") / len(trans)
        if not (C["HARD_CUT_MIN"] <= cuts <= C["HARD_CUT_MAX"]):
            bad(f"жёстких склеек {cuts:.0%}, нужно {C['HARD_CUT_MIN']:.0%}–{C['HARD_CUT_MAX']:.0%}")
        designed = [t for t in trans if t != "cut"]
        need_tr = C["TRANSITION_TYPES_MIN_LONG"] if total >= C["LONG_SEC"] else C["TRANSITION_TYPES_MIN"]
        if len(set(designed)) < need_tr:
            bad(f"видов переходов {len(set(designed))}, нужно не менее {need_tr}")
        if designed:
            top, cnt = collections.Counter(designed).most_common(1)[0]
            if cnt / len(designed) > C["DESIGNED_MAX_SHARE"]:
                bad(f"переход «{top}» занимает {cnt / len(designed):.0%} переходов, допустимо {C['DESIGNED_MAX_SHARE']:.0%}")
            if runs_too_long(designed, 1):
                bad("один и тот же спроектированный переход идёт два раза подряд")
            if abab(designed):
                bad("чередование переходов A-B-A-B")
    types = [s.get("type", "?") for s in shots]
    need_ty = C["SHOT_TYPES_MIN"] if total >= 900 else C["SHOT_TYPES_MIN_SHORT"]
    if len(set(types)) < need_ty:
        bad(f"типов шотов {len(set(types))}, нужно не менее {need_ty}")
    for i in runs_too_long(types, 2):
        bad(f"{shots[i]['id']}: тип шота «{types[i]}» три раза подряд")
        break
    if abab(types):
        bad("чередование типов шотов A-B-A-B")

    # ---------- 9. объясняющие сцены ----------
    expl = [sc for sc in tl.get("scenes", []) if sc.get("kind") == "explainer"]
    fps_seen = {}
    for sc in expl:
        d = sc["end"] - sc["start"]
        if not (C["EXPL_MIN"] - 0.05 <= d <= C["EXPL_MAX"] + 0.05):
            bad(f"сцена {sc['id']} длится {d:.1f} с, допустимо {C['EXPL_MIN']}–{C['EXPL_MAX']}")
        if len(str(sc.get("explains", "")).strip()) < 15:
            bad(f"сцена {sc['id']}: заполни explains («после сцены зритель поймёт…»)")
        beats = sc.get("beats", [])
        need_b = max(C["BEATS_MIN"], int(d // 2))
        if len(beats) < need_b:
            bad(f"сцена {sc['id']}: {len(beats)} битов, нужно не менее {need_b} (каждые 2 секунды что-то осмысленно меняется на экране)")
        els = sc.get("elements", [])
        ids_ = [e.get("id") for e in els]
        if len(els) < need_b or len(set(ids_)) != len(ids_):
            bad(f"сцена {sc['id']}: elements: нужно не менее {need_b} элементов с уникальными id")
        for e in els:
            if len(str(e.get("means", "")).strip()) < 12:
                bad(f"сцена {sc['id']}: у элемента «{e.get('id')}» нет means (что он означает в смысле сцены, от 12 символов)")
                break
        used_ = {b.get("element") for b in beats}
        for e in ids_:
            if e not in used_:
                bad(f"сцена {sc['id']}: элемент «{e}» есть, но не используется ни в одном бите (лишнее убери)")
                break
        for b in beats:
            if b.get("element") not in ids_:
                bad(f"сцена {sc['id']}: бит ссылается на неизвестный элемент «{b.get('element')}»")
                break
        ts = sorted(b["t"] for b in beats) if beats else []
        for b in beats:
            if not isinstance(b.get("word_idx"), int) or not b.get("element") or not b.get("action"):
                bad(f"сцена {sc['id']}: у каждого бита нужны word_idx, element, action")
                break
        if ts:
            if ts[0] - sc["start"] > 1.0:
                bad(f"сцена {sc['id']}: первый бит позже чем через 1 с после начала")
            if sc["end"] - ts[-1] > 2.5:
                bad(f"сцена {sc['id']}: последний бит за {sc['end'] - ts[-1]:.1f} с до конца, сцена «висит»")
            for a, b in zip(ts, ts[1:]):
                if b - a > C["BEAT_MAX_GAP"]:
                    bad(f"сцена {sc['id']}: пауза {b - a:.1f} с без изменений на экране (допустимо {C['BEAT_MAX_GAP']})")
                    break
        cs = sc.get("concepts", [])
        if len(cs) != 3 or any(len(str(c).strip()) < 20 for c in cs) or len(set(map(str, cs))) < 3:
            bad(f"сцена {sc['id']}: concepts должны быть тремя разными формулировками (каждая от 20 символов)")
        if sc.get("chosen") not in (0, 1, 2):
            bad(f"сцена {sc['id']}: chosen должен быть 0, 1 или 2")
        if sc.get("constraint") not in CONSTRAINTS:
            bad(f"сцена {sc['id']}: constraint должен быть одним из {sorted(CONSTRAINTS)}")
        fp = sc.get("fingerprint", {})
        if any(not fp.get(f) for f in FP_FIELDS):
            bad(f"сцена {sc['id']}: заполни fingerprint {FP_FIELDS}")
        for ax, allowed in AXES.items():
            v = str(fp.get(ax, ""))
            if v and v not in allowed and not v.startswith("custom:"):
                bad(f"сцена {sc['id']}: {ax}=«{v}» не из списка {sorted(allowed)} (свой вариант пиши как custom:...)")
        if d >= C["PLAN_LONG_SEC"]:
            plans = sc.get("plans", [])
            need_p = max(C["PLAN_MIN"], math.ceil(d / C["PLAN_SEC_EACH"]))
            if len(plans) < need_p:
                bad(f"сцена {sc['id']}: {len(plans)} внутренних планов, нужно не менее {need_p} (камера, масштаб, композиция меняются внутри сцены)")
            for a_, b_ in zip(plans, plans[1:]):
                if a_.get("camera") == b_.get("camera") and a_.get("composition") == b_.get("composition"):
                    bad(f"сцена {sc['id']}: два соседних плана одинаковые")
                    break
            for pl in plans:
                if len(str(pl.get("composition", "")).strip()) < 12 or not pl.get("camera") or not isinstance(pl.get("t"), (int, float)):
                    bad(f"сцена {sc['id']}: у плана нужны t, camera и composition (описание кадра)")
                    break
    if len(expl) >= 20:
        for ax in AXES:
            cnt_ax = collections.Counter(sc.get("fingerprint", {}).get(ax) for sc in expl)
            lim = C["AXIS_MAX_SHARE_RELATION"] if ax == "relation" else C["AXIS_MAX_SHARE"]
            val, n_ = cnt_ax.most_common(1)[0]
            if n_ / len(expl) > lim:
                bad(f"ось «{ax}»: вариант «{val}» в {n_ / len(expl):.0%} сцен, допустимо {lim:.0%} (одно и то же решение повторяется)")
    order = sorted(expl, key=lambda x: x["start"])
    cons = [sc.get("constraint") for sc in order]
    for i in range(len(cons)):
        if cons[i] in cons[max(0, i - 4):i]:
            bad(f"творческое ограничение «{cons[i]}» повторяется в пределах 5 сцен")
            break
    for i, a in enumerate(order):
        for j in range(i + 1, len(order)):
            b = order[j]
            same = sum(1 for f in FP_FIELDS if a.get("fingerprint", {}).get(f) == b.get("fingerprint", {}).get(f))
            if a["fingerprint"].get("metaphor") == b["fingerprint"].get("metaphor"):
                bad(f"сцены {a['id']} и {b['id']} построены на одной метафоре")
            limit = C["FINGERPRINT_SAME_NEIGHBOR"] if j == i + 1 else C["FINGERPRINT_SAME_ANY"]
            if same >= limit:
                bad(f"сцены {a['id']} и {b['id']} совпадают по {same} из 5 полей fingerprint (шаблон)")

    # ---------- 10. код сцен и оверлеев ----------
    units = [("сцена", sc["id"], sc.get("file", "")) for sc in expl]
    for s, ov in ovs:
        units.append(("оверлей", ov.get("id", s["id"]), ov.get("file", "")))
    sh, st = {}, {}
    for kind, uid, f in units:
        p = os.path.join(args.root, f)
        if not f or not os.path.exists(p):
            bad(f"{kind} {uid}: файл не найден ({f})")
            continue
        src_text = open(p, encoding="utf-8").read()
        for pr in import_problems(src_text) + code_problems(src_text):
            bad(f"{kind} {uid}: {pr}")
        sh[(kind, uid)] = shingles(code_tokens(src_text))
        st[(kind, uid)] = shingles(struct_tokens(src_text), 8)
    keys = list(sh)
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            if keys[i][0] != keys[j][0]:
                continue
            a_, b_ = keys[i], keys[j]
            jac = jaccard(sh[a_], sh[b_])
            if jac > C["SCENE_CODE_JACCARD_MAX"]:
                bad(f"код {a_[0]} {a_[1]} и {b_[0]} {b_[1]} похож на {jac:.0%}: это один шаблон с разными данными, перережиссируй")
            sj = jaccard(st[a_], st[b_])
            if sj > C["STRUCT_JACCARD_MAX"]:
                bad(f"структура {a_[0]} {a_[1]} и {b_[0]} {b_[1]} совпадает на {sj:.0%} (даже с другими именами и данными): это шаблон, перережиссируй")
    for d in args.prev_scenes:
        for fn in os.listdir(d) if os.path.isdir(d) else []:
            if fn.endswith((".tsx", ".ts", ".jsx", ".js")):
                other_text = open(os.path.join(d, fn), encoding="utf-8").read()
                other = shingles(code_tokens(other_text))
                other_st = shingles(struct_tokens(other_text), 8)
                for key in keys:
                    if key[0] != "сцена":
                        continue
                    if jaccard(sh[key], other) > C["SCENE_CODE_JACCARD_MAX"] or jaccard(st[key], other_st) > C["STRUCT_JACCARD_MAX"]:
                        bad(f"сцена {key[1]} похожа на {fn} из прошлого ролика")

    # ---------- 11. синхрон с озвучкой ----------
    if args.words:
        w = json.load(open(args.words, encoding="utf-8"))
        w = w.get("words", w) if isinstance(w, dict) else w
        for s in shots:
            idx = s.get("anchor_word_idx")
            if idx is None:
                bad(f"{s['id']}: нет anchor_word_idx")
                continue
            if not (0 <= idx < len(w)):
                bad(f"{s['id']}: anchor_word_idx {idx} вне words.json")
                continue
            delta = s["start"] - w[idx]["start"]
            if not (-C["SYNC_EARLY"] <= delta <= C["SYNC_LATE"]):
                bad(f"{s['id']}: рассинхрон {delta:+.2f} с относительно слова «{w[idx].get('word', '')}» "
                    f"(допустимо от -{C['SYNC_EARLY']} до +{C['SYNC_LATE']})")

    # ---------- 11б. синхрон битов сцен и оверлеев ----------
    if args.words:
        def beat_check(label, beats):
            for b in beats:
                i = b.get("word_idx")
                if isinstance(i, int) and 0 <= i < len(w) and isinstance(b.get("t"), (int, float)):
                    dlt = b["t"] - w[i]["start"]
                    if not (-C["SYNC_EARLY"] <= dlt <= C["SYNC_LATE"]):
                        bad(f"{label}: бит «{b.get('element')}» рассинхрон {dlt:+.2f} с относительно слова «{w[i].get('word', '')}»")
                        return
        for sc in expl:
            beat_check(f"сцена {sc['id']}", sc.get("beats", []))
        for s, ov in ovs:
            beat_check(f"оверлей {ov.get('id')}", ov.get("beats", []))

    # ---------- итог ----------
    summary = {k: round(v, 3) for k, v in share.items()}
    print("доли экранного времени:", summary, f"| реальное на экране {real_time / total:.0%}")
    print(f"шотов {len(shots)}, объясняющих сцен {len(expl)}, ассетов использовано {len(used_ids)}")
    if args.report:
        json.dump({"violations": V, "shares": summary}, open(args.report, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
    if V:
        groups = collections.OrderedDict()
        for v in V:
            key = re.sub(r"[A-Z]\d{3,4}|\d+(\.\d+)?", "#", v)[:45]
            groups.setdefault(key, []).append(v)
        print(f"\nНАРУШЕНИЙ: {len(V)} ({len(groups)} видов). Рендерить нельзя, исправь решение (а не пороги):")
        for vs in groups.values():
            for v in vs[:3]:
                print(" -", v)
            if len(vs) > 3:
                print(f"   ... и ещё {len(vs) - 3} таких же")
        sys.exit(1)
    print("OK: все проверки пройдены")


if __name__ == "__main__":
    main()
