#!/usr/bin/env python3
"""Fail closed when the visual plan, word timing, or reviewed visual master changes."""
from __future__ import annotations
import argparse, json, math, re, subprocess, wave
from pathlib import Path
from urllib.parse import urlsplit
from align_avero_narration import sha, words
from render_avero_shards import valid_mix
FPS=30
HEX=re.compile(r"[0-9a-f]{64}")
SLUG=re.compile(r"[a-z0-9]+(?:[-_][a-z0-9]+)*")
KINDS={"external_video","external_still","own_recording","own_still","motion","comparison"}
MOTION={"layered_2d","layered_2_5d","blender_eevee","blender_cycles"}
REAL={"external_video","external_still","own_recording","own_still"}
REVIEW=("semantic_sync","perceived_uniqueness","source_quality")
def need(ok,message):
    if not ok:raise ValueError(message)
def read(p):return json.loads(Path(p).read_text(encoding="utf-8"))
def nonempty(x):return isinstance(x,str) and bool(x.strip())
def slug(x):return isinstance(x,str) and SLUG.fullmatch(x) is not None
def digest(x):return isinstance(x,str) and HEX.fullmatch(x) is not None
def url(x):
    p=urlsplit(x)
    need(p.scheme=="https" and bool(p.hostname) and not p.username and not p.password,"use a canonical HTTPS source URL")
    return p.hostname.lower().removeprefix("www.")+p.path.rstrip("/")
def timeline(t,sections,voice):
    original=read(sections)
    expected=words(" ".join(original if isinstance(original,list) else original["sections"]))
    need(t["schema"]==1 and t["engine"]=="faster-whisper/small.en","expected Faster-Whisper word timestamps, not estimates")
    need(t["voice_sha256"]==sha(voice) and t["script_sha256"]==sha(sections),"word times do not belong to this voice/script")
    need(.95<=t["match_ratio"]<=1,"spoken text failed matching threshold")
    with wave.open(str(voice),"rb") as wav:duration=wav.getnframes()/wav.getframerate()
    need(abs(t["duration_seconds"]-duration)<.001 and duration>0,"timing duration does not match WAV")
    items=t["words"]
    need([v["word"] for v in items]==expected,"timing tokens do not exactly match the normalized script")
    lo=-1.0;covered=0
    for i,w in enumerate(items):
        need(w["index"]==i,"invalid timing word index")
        x,y=w["start"],w["end"]
        if x is None:
            need(y is None,"half-populated word timestamp")
            continue
        need(0<=x<=y<=duration and x>=lo-.025,"invalid/nonmonotonic word timestamps")
        lo=max(lo,x);covered+=1
    need(covered/max(len(items),1)>=.95,"not enough matched script timestamps")
    return items,duration
def validate(p,r,timing,frames,visual_sha,plan_sha,timing_sha,longform):
    need(p["schema"]==1 and r["schema"]==1 and p["fps"]==FPS and p["frame_count"]==frames,"wrong editorial plan schema, fps, or frame count")
    need(r["visual_sha256"]==visual_sha and r["plan_sha256"]==plan_sha and r["words_sha256"]==timing_sha,"visual review is not for this exact cut, plan, and timing")
    need(nonempty(r["reviewer"]) and all(r.get(check) is True for check in REVIEW),"missing editorial review")
    expected=set(); fingerprints=set();source_keys=set();source_urls=set();semantic=set();designs=set();signatures=set()
    n_real=0;motions=0;layers=0;prev=0;prev_anchor=-1
    shots=p["shots"]
    need(bool(shots),"empty editorial plan")
    for s in shots:
        name=s["id"];start,end=s["start_frame"],s["end_frame"];kind=s["kind"]
        need(slug(name) and name not in expected,f"duplicate or invalid shot id: {name}")
        expected.add(name)
        need(type(start) is int and type(end) is int and start==prev<end<=frames and kind in KINDS,f"bad cut range/kind: {name}")
        prev=end
        need(nonempty(s["what_viewer_sees"]) and nonempty(s["why_this_matches"]),f"missing semantic shot description: {name}")
        unique=s["visual_signature"]
        need(slug(unique) and unique not in semantic,f"visual concept repeated: {name}")
        semantic.add(unique)
        anchors=s["anchors"]
        need(isinstance(anchors,list) and bool(anchors),f"no spoken anchor for {name}")
        last=start-1
        for anchor in anchors:
            frame,idx=anchor["frame"],anchor["word_index"]
            need(type(frame) is int and type(idx) is int and last<=frame<end and start<=frame and prev_anchor<=idx<len(timing),f"anchor out of range: {name}")
            last=frame;prev_anchor=idx
            w=timing[idx]
            need(w["start"] is not None and words(anchor["word"])==[w["word"]],f"unmatched or wrong anchor word: {name}")
            need(w["start"]-.30<=frame/FPS<=w["end"]+.15,f"picture cue outside spoken-word window: {name}/{w['word']}")
        sources=s.get("sources",[])
        if kind in REAL or kind=="comparison":
            need(len(sources)==(2 if kind=="comparison" else 1),f"wrong number of sourced inputs for {name}")
            if kind=="comparison":
                need({a.get("origin") for a in sources}=={"external_video","model_output"},f"comparison must identify original footage and model output: {name}")
            else:need(sources[0].get("origin")==kind,f"source origin mismatch in {name}")
            for a in sources:
                key=a["source_id"];f=a["sha256"]
                need(slug(key) and digest(f) and key not in source_keys and f not in fingerprints,f"reused original source in {name}")
                source_keys.add(key);fingerprints.add(f)
                if a["origin"].startswith("external") or a["origin"]=="model_output":
                    u=url(a["source_url"])
                    need(u not in source_urls,f"reused source URL in {name}")
                    source_urls.add(u)
                    need(nonempty(a["license"]) and nonempty(a["credit"]),f"unlicensed/uncredited source: {name}")
                w,h=a["native_size"]
                pw,ph=a["placed_size"]
                need(all(type(v) is int and v>0 for v in (w,h,pw,ph)),f"bad source raster size in {name}")
                if a["origin"]!="model_output":
                    need(w>=pw and h>=ph,f"source upscaling falsely treated as native detail: {name}")
            if kind=="external_video":
                need(end-start<=10*FPS,f"external shot over 10 seconds: {name}")
                n_real+=end-start
        if kind=="motion":
            need(not sources,f"motion assets belong in the motion asset ledger, not the footage ledger: {name}")
            m=s["motion"];method=m["method"];sig=m["motion_signature"];design=m["design_id"]
            need(method in MOTION and slug(sig) and slug(design) and design not in designs and sig not in signatures,f"repeat or missing motion design: {name}")
            designs.add(design);signatures.add(sig);motions+=1
            if method=="layered_2_5d":
                l=m["layers"]
                need(len(l)>=3 and len(set(l))==len(l) and all(slug(x) for x in l),f"2.5D needs independent foreground, backdrop and lighting/shadow/annotation layers: {name}")
                layers+=1
            elif method=="layered_2d":
                l=m.get("layers")
                need(isinstance(l,list) and bool(l) and all(slug(x) for x in l) and len(set(l))==len(l),f"2D motion needs named layers: {name}")
            else:need(nonempty(m.get("why_live_3d_is_needed")),f"justify heavier 3D: {name}")
    need(prev==frames,"the shot manifest does not cover the whole cut")
    if longform:
        need(.30<=n_real/frames<=.35,f"external real video must cover about one third (30–35%); got {n_real/frames:.1%}")
        need(motions>0,"long-form edits need authored explanatory motion")
    reviewed=r["shots"]
    need(len(reviewed)==len(expected) and {x["id"] for x in reviewed}==expected,"review every actual shot, not a sampling")
    for check in reviewed:
        need(check.get("matches_narration") is True and check.get("visually_distinct") is True and nonempty(check.get("observation")),f"unreviewed or failing shot: {check.get('id')}")
    return dict(frames=frames,external_video_fraction=n_real/frames,shots=len(expected),layered_2_5d_shots=layers)
# IDs follow the canonical lists in AVERO 4.1 (required types first).
OVERLAY_TYPES=frozenset(("hidden-process","same-view-comparison","action-response","scale-reveal","proportion-before-number"))
EFFECT_TYPES=(
    "match-cut","object-transition","whip-pan","graphic-transition","fast-smooth-zoom",
    "split-screen","local-light-pulse","freeze-frame","speed-change",
    "timelapse","moment-replay","parallel-cutting","contrast-cutting","cause-effect",
    "montage-sequence","climactic-editing","return-to-shot","visual-motif","invisible-cut",
    "jump-cut","zoom-transition","mask","motion-blur","light-smoke-shadow-glint-transition",
    "reframe","parallax","layer-fly-through","picture-in-picture","detail-insert","motivated-cutaway",
)
def check_avero41(plan,review,frames):
    """Check totals against evidence logged by a playback reviewer, not inferred pixels."""
    shots={s["id"]:s for s in plan["shots"]}
    eligible={key for key,s in shots.items() if s["kind"] in REAL}
    for key,s in shots.items():
        w=s["render_weight"]
        need(type(w) is int and 1<=w<=100,f"missing or invalid render workload weight: {key}")
        if s["kind"]=="comparison":
            need(type(s.get("source_is_base")) is bool,f"comparison must identify whether sourced media is the base: {key}")
            if s["source_is_base"]:eligible.add(key)

    def shown(e,frame_min,frame_max):
        f=e.get("frame")
        return (type(f) is int and frame_min<=f<frame_max and e.get("verified_visible") is True
                and nonempty(e.get("observation")))

    covered=set()
    used={}
    for e in review["step6_overlays"]:
        key=e["shot_id"]
        need(key in eligible,f"overlay does not retain an eligible base: {key}")
        s=shots[key]
        need(shown(e,s["start_frame"],s["end_frame"]),f"overlay lacks verified evidence within shot: {key}")
        covered.add(key)
        k=e.get("type")
        need(k in OVERLAY_TYPES or k=="other-explanatory",f"unknown overlay type: {k}")
        if k in OVERLAY_TYPES:used.setdefault(k,set()).add(e["frame"])
    need(5*len(covered)>=3*len(eligible),f"Step 6: {len(covered)}/{len(eligible)} eligible shots, need at least 60%")
    # Match the five mandatory types to separate observed positions, without
    # rejecting legitimate extra overlays or multiple overlays in one shot.
    by_frame={}
    def assign(k,seen):
        for f in sorted(used.get(k,())):
            if f in seen:continue
            seen.add(f)
            if f not in by_frame or assign(by_frame[f],seen):
                by_frame[f]=k
                return True
        return False
    need(all(assign(k,set()) for k in sorted(OVERLAY_TYPES)),"Step 6: need all five mandatory overlay types at distinct positions")

    types=set()
    for e in review["step7_effects"]:
        k=e.get("type")
        need(k in EFFECT_TYPES,f"unknown Step 7 type: {k}")
        need(shown(e,0,frames),f"effect lacks verified on-screen evidence: {k}")
        types.add(k)
    need(set(EFFECT_TYPES[:9])<=types,"Step 7: at least one of the nine mandatory types is missing")
    need(10*len(types)>=7*len(EFFECT_TYPES),f"Step 7: only {len(types)}/{len(EFFECT_TYPES)} distinct types, need at least 70%")
    return dict(eligible_shots=len(eligible),overlay_shots=len(covered),overlay_types=sorted(used),effect_types=sorted(types))
def main():
    a=argparse.ArgumentParser(description=__doc__)
    for x in ("plan","review","timing","voice","sections","visual","report"):a.add_argument(x,type=Path)
    a.add_argument('--mix',type=Path,help='Reviewed Step 8 PCM mix; activates the AVERO 4.1 gate')
    p=a.parse_args()
    t,d=timeline(read(p.timing),p.sections,p.voice)
    z=json.loads(subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0","-show_streams","-of","json",str(p.visual)]))["streams"][0]
    need((z["width"],z["height"],z["r_frame_rate"],z["avg_frame_rate"])==(1920,1080,"30/1","30/1"),"native project cut must be 1920x1080 CFR at 30 fps")
    frames=int(z["nb_frames"])
    need(abs(frames/FPS-d)<=2/FPS,"picture length does not match locked voice")
    plan,review=read(p.plan),read(p.review)
    result=validate(plan,review,t,frames,sha(p.visual),sha(p.plan),sha(p.timing),d>=120)
    if p.mix is not None:
        need(review.get("mix_sha256")==sha(p.mix),"Step 8 mix is not the reviewed file")
        valid_mix(p.voice,p.mix)
        result["avero41"]=check_avero41(plan,review,frames)
    p.report.parent.mkdir(parents=True,exist_ok=True)
    p.report.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result))
if __name__=="__main__":main()
