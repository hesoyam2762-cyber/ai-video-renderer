from pathlib import Path
import json

root = Path(__file__).resolve().parents[1]
film = "how-a-qr-code-works-2026-12-07"
work = root / "work" / film
words = json.loads((root.parent / "words-raw.json").read_text())
words[0]["word"] = "Point"
words[6]["word"] = "code"
(work / "words.json").write_text(json.dumps(words, indent=2))
def start(i):
    return round(words[i]["start"] * 30) / 30

manifest = json.loads((root / "assets/manifest.json").read_text())
ids = {Path(a["path"]).stem: a["id"] for a in manifest}
media = {
    0: ("video", "scan", "CameraInput", ["lens", "annotation_chain"], 5, "The camera resolves the working URL from the square modules."),
    17: ("video", "locate", "Finders", ["path_trace", "bracket_group"], 22, "The finder pattern establishes a stable corner orientation."),
    33: ("screen", "orientation", "Orientation", ["tether", "measure"], 36, "The camera reports symbol corners in a repeatable order."),
    46: ("screen", "guide", "Perspective", ["ghost", "inset_map"], 53, "The skewed outer corners describe a flat square in perspective."),
    90: ("video", "cover", "SmallPatch", ["before_after", "dim_focus"], 97, "A modest occlusion can leave enough information to decode."),
    106: ("video", "blocked", "MissingFinder", ["redact_reveal", "cutaway"], 112, "Covering the finder interferes with locating the symbol."),
    119: ("still", "result", "DecodedLink", ["highlight_marker", "label_stamp"], 120, "The decoder returns a concrete payload from the symbol."),
}
indices = [0,17,33,46,57,61,64,69,73,76,79,82,84,90,106,119]
types = ["capture","locator","polygon","rectification","mapped-grid","sample","dark-module",
         "bit","data","payload","parity","correction","occlusion","recoverable","failure","decoded"]
transitions = ["cut","cut","aperture","cut","slide","focus","cut","ink","cut","split","wipe","cut","lift","cut","shutter","cut"]
motion = {"orientation":"push_pull","guide":"parallax_drift","result":"topdown_glide"}
shots = []
for k,i in enumerate(indices):
    duration_end = start(indices[k+1]) if k+1 < len(indices) else 42.4
    shot = dict(id=f"H{k+1:04}",start=start(i),end=duration_end,type=types[k],
        transition_in=transitions[k],why="proof" if i in media else "reveal",
        bridge=f"The QR experiment advances from {types[k-1]} to {types[k]}." if k else "",
        anchor_word_idx=i)
    if i in media:
        base,name,component,ops,j,explains=media[i]
        shot.update(base=base,assets=[ids[name]],display_width_px=1850,zoom_max=1.03,frame_fill=1.0,media_name=name)
        if base != "video":
            shot.update(motion=motion[name],text_px=36)
        shot["overlay"] = dict(id=f"O{k+1:04}",file=f"src/overlays/{component}.tsx",ops=ops,explains=explains,
            beats=[dict(t=start(w),word_idx=w,element=e,action="reveal") for w,e in [(i,ops[0]),(j,ops[1])]],
            fingerprint=dict(layout=component,entry=ops[0],reveal=ops[1],motion=types[k],form=name))
    else:
        shot.update(base="explainer",scene="S001",assets=[])
    shots.append(shot)
elements = [
 ("map","Sampling positions mapped into a regular grid"),
 ("reader","A scan head selects the relevant row"),
 ("dark","Dark module seen at the sampling point"),
 ("bit","The sampled light or dark value represented as a bit"),
 ("data","Data bits grouped as a payload block"),
 ("message","Decoded message illustrates the payload role"),
 ("extra","Parity information travels beside the payload"),
 ("repair","Extra information helps resolve missing modules"),
 ("mask","Damage hides cells in the measured symbol"),
]
scene = dict(id="S001",kind="explainer",file="src/scenes/Sampling.tsx",start=start(57),end=start(90),
    explains="The reader maps the symbol to a grid, distinguishes module values, and uses redundancy when information is missing.",
    concepts=["An optical bench connects a scan head to reading positions on the grid.",
        "A line of encoded rows moves through a series of mechanical gates.",
        "A typographic cross-section separates the symbol and recovered payload."],
    chosen=0,constraint="depth_layers",real_assets=[],
    bridge_in="The measured quad opens into a flat sampling grid.",bridge_out="The missing patch becomes part of a live decoder experiment.",
    fingerprint=dict(space="diorama",data_repr="dot_density",camera="topdown_glide",reveal="draw_on",relation="through",metaphor="An optical bench that resolves a photographed symbol."),
    elements=[dict(id=e,means=m) for e,m in elements],
    beats=[dict(t=start(w),word_idx=w,element=e,action="reveal") for w,(e,_) in zip(indices[4:13],elements)])
timeline = dict(fps=30,duration_sec=42.4,design=dict(palette="ultramarine",type_pair="instrument",texture="paper",texture_secondary="metal",signature="optical registration marks",motion="optics",ink_share=.65),scenes=[scene],shots=shots)
(work / "timeline.json").write_text(json.dumps(timeline,indent=2))
(root / "render-config.json").write_text(json.dumps(dict(composition="QRCodeExplainer",entry="src/index.tsx",audio_file="audio/master.wav",expected_frames=1272),indent=2))
captions = ["WEBVTT", ""]
def stamp(seconds):
    m,s = divmod(round(1000*seconds),60000)
    s,ms=divmod(s,1000)
    return f"00:{m:02}:{s:02}.{ms:03}"
first = 0
for k,w in enumerate(words):
    if k-first<9 and not w["word"].endswith(".") and k!=len(words)-1:
        continue
    captions.extend([f"{stamp(words[first]['start'])} --> {stamp(w['end'])}"," ".join(x["word"] for x in words[first:k+1]),""])
    first=k+1
(root/"packaging").mkdir(exist_ok=True)
(root/"packaging/captions.en.vtt").write_text("\n".join(captions)+"\n")
