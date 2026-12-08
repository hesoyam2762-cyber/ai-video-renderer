#!/usr/bin/env python3
"""Render frame-exact shards from a prepared 1080p shot list; join and verify."""
from __future__ import annotations
import argparse, json, math, os, re, subprocess, wave
from pathlib import Path

FPS=30
SIZE=(1920,1080)
def cmd(*args):
    subprocess.run(args,check=True)
def probe(path,count=False):
    args=["ffprobe","-v","error","-show_streams","-show_format","-of","json"]
    if count: args+=["-count_frames"]
    return json.loads(subprocess.check_output([*args,str(path)]))
def get_video(path,count=False):
    return next(s for s in probe(path,count)["streams"] if s["codec_type"]=="video")
def pcm_duration(path):
    with wave.open(str(path),"rb") as wav:
        return wav.getnframes()/wav.getframerate()
def validate(path,voice,shards):
    data=json.loads(path.read_text())
    if not isinstance(data,list) or len(data)<shards: raise ValueError("Timeline too small for parallel plan")
    root=path.parent.resolve()
    shots=[]; frames=0; category={"video":0,"still":0,"motion":0}; seen=set()
    for shot in data:
        raw=shot["frames"]; kind=shot["kind"]; p=(root/shot["path"]).resolve()
        if type(raw) is not int or raw<1: raise ValueError("Expected positive frame count")
        if kind not in category or not p.is_relative_to(root) or not p.is_file(): raise ValueError("Missing or invalid prepared shot")
        if raw>10*FPS and kind=="video": raise ValueError("Captured footage must be cut to at most 10 seconds")
        if not isinstance(shot.get("cue"),str) or not shot["cue"].strip(): raise ValueError("A narration cue is required per shot")
        if kind in {"video","still"} and not all(shot.get(k) for k in ("source","license")): raise ValueError("Missing edge evidence provenance")
        if kind in {"video","still"}:
            dims=[shot.get(k) for k in ("native_width","native_height","display_width","display_height")]
            if any(type(x) is not int or x<=0 for x in dims) or dims[2]>dims[0] or dims[3]>dims[1]:
                raise ValueError("Source would be enlarged in the composition")
        key=(shot["path"],shot.get("start_frame",0))
        if key in seen: raise ValueError("Identical shot segment repeats")
        seen.add(key)
        shots.append({"path":shot["path"],"frames":raw,"start_frame":shot.get("start_frame",0)})
        frames+=raw;category[kind]+=raw
    d=pcm_duration(voice)
    if abs(frames/FPS-d)>1/FPS+1e-6: raise ValueError(f"Timeline differs from natural voice: {frames/FPS:.3f}s versus {d:.3f}s")
    ratios={k:round(v/frames,4) for k,v in category.items()}
    if not (.30<=ratios["video"]<=.40 and .22<=ratios["still"]<=.38 and .27<=ratios["motion"]<=.43):
        raise ValueError(f"Material mix requires review: {ratios}")
    runs=[[] for _ in range(shards)]; idx=0; elapsed=0
    for shot in shots:
        p=shot["path"]; pos=shot["start_frame"]; left=shot["frames"]
        while left:
            bound=frames*(idx+1)//shards
            n=min(left,bound-elapsed)
            if n:
                runs[idx].append({"path":p,"start_frame":pos,"frames":n})
                elapsed+=n; pos+=n; left-=n
            if elapsed==bound and idx<shards-1:idx+=1
    assert elapsed==frames and all(runs)
    return {"runs":runs,"frames":frames,"duration":d,"material_mix":ratios}
def concat(path,files):
    path.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in files))
def render(plan,idx,root,out):
    expected=0
    out.parent.mkdir(parents=True,exist_ok=True)
    mid=out.parent/"clips"
    mid.mkdir(exist_ok=True)
    exports=[]
    for i,shot in enumerate(plan["runs"][idx]):
        src=(root/shot["path"]).resolve()
        if not src.is_relative_to(root.resolve()): raise ValueError("Unsafe path")
        v=get_video(src)
        if (v["width"],v["height"],v["r_frame_rate"])!=(1920,1080,"30/1"):
            raise ValueError(f"Prepared composition isn't native 1080p30: {src}")
        a=shot["start_frame"];n=shot["frames"]
        dest=mid/f"shot-{i:04}.mp4";expected+=n
        cmd("ffmpeg","-v","error","-y","-ss",f"{a/FPS:.9f}","-i",str(src),
            "-map","0:v:0","-an","-frames:v",str(n),"-vf","setpts=PTS-STARTPTS,format=yuv420p",
            "-threads","2","-c:v","libx264","-preset","veryfast","-crf","17",
            "-color_primaries","bt709","-colorspace","bt709","-color_trc","bt709",str(dest))
        if int(get_video(dest,count=True)["nb_read_frames"])!=n: raise ValueError(f"Insufficient source frames: {src}")
        exports.append(dest)
    listing=out.parent/"files.txt"
    concat(listing,exports)
    cmd("ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",str(listing),"-map","0:v:0","-c","copy",str(out))
    if int(get_video(out,count=True)["nb_read_frames"])!=expected: raise ValueError("Shard frame count differs")
def final(plan,parts,voice,music,out):
    out.parent.mkdir(parents=True,exist_ok=True)
    files=[parts/f"part-{i:02}.mp4" for i in range(len(plan["runs"]))]
    for i,p in enumerate(files):
        if int(get_video(p,count=True)["nb_read_frames"])!=sum(x["frames"] for x in plan["runs"][i]): raise ValueError(f"Shard {i} is incomplete")
    listing=out.parent/"parts.txt";concat(listing,files)
    cmd("ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",str(listing),"-i",str(voice),"-i",str(music),
        "-filter_complex","[1:a]asplit[main][ref];[2:a]volume=0.11,apad[bed];[bed][ref]sidechaincompress=threshold=0.03:ratio=4:attack=25:release=250[duck];[main][duck]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-15:LRA=7:TP=-1.5[a]",
        "-map","0:v:0","-map","[a]","-c:v","copy","-c:a","aac","-b:a","160k","-movflags","+faststart",str(out))
    count=probe(out,True)["streams"]
    picture=next(s for s in count if s["codec_type"]=="video")
    audio=next(s for s in count if s["codec_type"]=="audio")
    if len(count)!=2 or int(picture["nb_read_frames"])!=plan["frames"] or abs(float(audio["duration"])-plan["duration"])>0.08:
        raise ValueError("Final verification: streams, duration, or frame count incorrect")
    cmd("ffmpeg","-v","error","-xerror","-i",str(out),"-f","null","-")
    print("Final checks passed:",plan["frames"],plan["duration"],plan["material_mix"])
def main():
    p=argparse.ArgumentParser(); subs=p.add_subparsers(dest="action",required=True)
    q=subs.add_parser("plan");q.add_argument("timeline",type=Path);q.add_argument("voice",type=Path);q.add_argument("output",type=Path);q.add_argument("--shards",type=int,default=12)
    q=subs.add_parser("render");q.add_argument("plan",type=Path);q.add_argument("index",type=int);q.add_argument("root",type=Path);q.add_argument("out",type=Path)
    q=subs.add_parser("final");q.add_argument("plan",type=Path);q.add_argument("parts",type=Path);q.add_argument("voice",type=Path);q.add_argument("music",type=Path);q.add_argument("out",type=Path)
    a=p.parse_args()
    if a.action=="plan":
        plan=validate(a.timeline,a.voice,a.shards)
        a.output.write_text(json.dumps(plan,separators=(",",":")))
        if os.getenv("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"],"a") as f:f.write("matrix="+json.dumps(list(range(a.shards)))+"\n")
    else:
        plan=json.loads(a.plan.read_text())
        if a.action=="render": render(plan,a.index,a.root,a.out)
        else: final(plan,a.parts,a.voice,a.music,a.out)
if __name__=="__main__":main()
