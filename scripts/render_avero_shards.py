#!/usr/bin/env python3
"""Split a verified CFR picture across standard runners; verify final sync."""
import argparse, concurrent.futures, json, math, shlex, subprocess as sp, wave
from pathlib import Path
FPS=30
def run(*a):sp.run([str(x) for x in a],check=True)
def get(*a):return sp.check_output([str(x) for x in a])
def ff(*a):run("ffmpeg","-v","error","-nostdin","-y",*a)
def probe(f):
    return json.loads(get("ffprobe","-v","error","-show_streams","-of","json",f))["streams"]
def count(f):return int(next(x for x in probe(f) if x["codec_type"]=="video")["nb_frames"])
def ranges(frames,shots):
    """Use cumulative per-frame work; preserve positive contiguous ranges."""
    from bisect import bisect_left
    if frames < 1:
        raise ValueError("A render needs at least one frame")
    prefix=[0]
    for s in shots:
        start,end,weight=s["start_frame"],s["end_frame"],s["render_weight"]
        if type(start) is not int or type(end) is not int or start!=len(prefix)-1 or not start<end<=frames or type(weight) is not int or not 1<=weight<=100:
            raise ValueError("Invalid render workload or shot range")
        prefix.extend(prefix[-1]+weight for _ in range(end-start))
    if len(prefix)!=frames+1:
        raise ValueError("Workload plan does not cover the picture")
    n=min(frames,20)
    points=[0]
    for i in range(1,n):
        lo,hi=points[-1]+1,frames-(n-i)
        target=i*prefix[-1]
        pos=bisect_left(prefix,(target+n-1)//n,lo,hi+1)
        options={max(lo,min(hi,pos)),max(lo,min(hi,pos-1))}
        points.append(min(options,key=lambda j:(abs(n*prefix[j]-target),j)))
    points.append(frames)
    return [dict(index=i,start=a,frames=b-a) for i,(a,b) in enumerate(zip(points,points[1:]))]
def render_ranges(visual,plan):
    return ranges(count(visual),json.loads(plan.read_text(encoding="utf-8"))["shots"])
def valid_mix(voice,mix):
    with wave.open(str(voice),"rb") as wav:
        duration=wav.getnframes()/wav.getframerate()
    with wave.open(str(mix),"rb") as wav:
        if wav.getframerate()!=48000 or wav.getnchannels() not in (1,2) or wav.getnframes()!=round(duration*48000):
            raise ValueError("Approved PCM mix must be 48 kHz and match the locked narration duration")
    return duration
def shard(src,first,n,out):
    out.parent.mkdir(exist_ok=True,parents=True)
    ff("-ss",f"{first/FPS:.9f}","-i",src,"-map","0:v:0","-an","-frames:v",n,
       "-c:v","libx264","-preset","fast","-bf","0","-crf",18,"-threads",4,"-vf","setsar=1,format=yuv420p",
       out)
    if count(out)!=n:raise ValueError(f"Short render shard at frame {first}")
def sample(path,frame):
    return get("ffmpeg","-v","error","-threads","1","-ss",f"{frame/FPS:.9f}","-i",path,
               "-map","0:v:0","-frames:v","1","-vf","format=yuv420p,extractplanes=y,scale=64:36:in_range=pc:out_range=pc,format=gray","-c:v","rawvideo","-threads","1","-f","rawvideo","-")
def check_final(picture,master,shotplan,frames):
    with open(shotplan,encoding="utf-8") as f:plan=json.load(f)
    keys=set()
    for s in plan["shots"]:
        keys.add(s["start_frame"])
        keys.add(s["end_frame"]-1)
        keys.update(a["frame"] for a in s["anchors"])
    def same(f):
        x=sample(picture,f);y=sample(master,f)
        diff=(sum(abs(a-b) for a,b in zip(x,y))/len(x)) if len(x)==len(y)==2304 else 999
        if diff>8:raise ValueError(f"Export did not match approved picture at frame {f}: {diff:.2f}")
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(same,sorted(x for x in keys if 0<=x<frames)))
    print(f"Checked {len(keys)} final-frame reference points")
def assemble(parts,visual,voice,plan,out,mix):
    assigned=render_ranges(visual,plan);total=sum(r['frames'] for r in assigned)
    paths=[parts/f"part-{r['index']:03}.mp4" for r in assigned]
    if any(count(f)!=r["frames"] for f,r in zip(paths,assigned)):raise ValueError("Incomplete render shards")
    out.parent.mkdir(exist_ok=True,parents=True)
    listing=out.parent/"concat.txt";listing.write_text("".join(
        "file '"+f.resolve().as_posix().replace("'","'\\''")+"'\n"+f"duration {r['frames']/FPS:.9f}\n"
        for f,r in zip(paths,assigned)),encoding="utf-8")
    d=valid_mix(voice,mix)
    ff("-f","concat","-safe","0","-i",listing,"-i",mix,"-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart",out)
    streams=probe(out)
    if len(streams)!=2 or count(out)!=total:raise ValueError("Unexpected output tracks/frame count")
    v=next(x for x in streams if x["codec_type"]=="video");a=next(x for x in streams if x["codec_type"]=="audio")
    if (v["width"],v["height"],v["avg_frame_rate"])!=(1920,1080,"30/1"):raise ValueError("Unexpected output geometry")
    if abs(float(v["start_time"]))>.003 or abs(float(a["start_time"]))>.003 or abs(float(a["duration"])-d)>.05 or abs(float(v["duration"])-d)>.075:raise ValueError(f"Output timing drift: video={v.get('start_time')}/{v.get('duration')}, audio={a.get('start_time')}/{a.get('duration')}, WAV={d:.6f}")
    run("ffmpeg","-v","error","-xerror","-i",out,"-f","null","-")
    check_final(visual,out,plan,total)
def main():
    a=argparse.ArgumentParser(description=__doc__);s=a.add_subparsers(dest="op",required=True)
    m=s.add_parser("matrix");m.add_argument("visual",type=Path);m.add_argument("plan",type=Path)
    p=s.add_parser("shard");p.add_argument("visual",type=Path);p.add_argument("first",type=int);p.add_argument("count",type=int);p.add_argument("output",type=Path)
    j=s.add_parser("assemble")
    for x in ("parts","visual","voice","plan","output"):j.add_argument(x,type=Path)
    j.add_argument("--mix",type=Path,required=True)
    z=a.parse_args()
    if z.op=="matrix":print(json.dumps({"include":render_ranges(z.visual,z.plan)},separators=(",",":")))
    elif z.op=="shard":shard(z.visual,z.first,z.count,z.output)
    else:assemble(z.parts,z.visual,z.voice,z.plan,z.output,z.mix)
if __name__=="__main__":main()
