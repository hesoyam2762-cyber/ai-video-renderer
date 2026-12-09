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
def ranges(frames):
    if frames < 1:
        raise ValueError("A render needs at least one frame")
    n=min(frames,20,max(2,math.ceil(frames/(15*FPS))))
    return [dict(index=i,start=i*frames//n,frames=(i+1)*frames//n-i*frames//n) for i in range(n)]
def shard(src,first,n,out):
    out.parent.mkdir(exist_ok=True,parents=True)
    ff("-ss",f"{first/FPS:.9f}","-i",src,"-map","0:v:0","-an","-frames:v",n,
       "-c:v","libx264","-preset","fast","-crf",18,"-threads",4,"-vf","setsar=1,format=yuv420p",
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
def assemble(parts,visual,voice,plan,out,music=None):
    total=count(visual);assigned=ranges(total)
    paths=[parts/f"part-{r['index']:03}.mp4" for r in assigned]
    if any(count(f)!=r["frames"] for f,r in zip(paths,assigned)):raise ValueError("Incomplete render shards")
    out.parent.mkdir(exist_ok=True,parents=True)
    listing=out.parent/"concat.txt";listing.write_text("".join(
        "file '"+f.resolve().as_posix().replace("'","'\\''")+"'\n"+f"duration {r['frames']/FPS:.9f}\n"
        for f,r in zip(paths,assigned)),encoding="utf-8")
    with wave.open(str(voice),"rb") as wav:d=wav.getnframes()/wav.getframerate()
    # Prepare a sample-exact PCM mix before muxing. Loudnorm in the same graph as
    # stream-copied shards can pad or cut tens of milliseconds at EOF.
    norm=f"aresample=48000,apad,atrim=end_sample={round(d*48000)},asetpts=N/SR/TB"
    mix_wav=out.parent/"exact-mix.wav"
    if music and music.is_file():
        ff("-i",voice,"-i",music,"-filter_complex",
            "[0:a]asplit[main][ref];[1:a]volume=0.11,apad[bed];[bed][ref]sidechaincompress=threshold=0.03:ratio=4:attack=25:release=250[duck];[main][duck]amix=inputs=2:duration=first:normalize=0,"+norm+"[voice]","-map","[voice]","-c:a","pcm_s24le",mix_wav)
    else:ff("-i",voice,"-af",norm,"-c:a","pcm_s24le",mix_wav)
    with wave.open(str(voice),"rb") as wav:
        if abs(wav.getnframes()/wav.getframerate()-d)>.00001:raise ValueError("Narration changed while rendering")
    ff("-f","concat","-safe","0","-i",listing,"-i",mix_wav,"-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart",out)
    streams=probe(out)
    if len(streams)!=2 or count(out)!=total:raise ValueError("Unexpected output tracks/frame count")
    v=next(x for x in streams if x["codec_type"]=="video");a=next(x for x in streams if x["codec_type"]=="audio")
    if (v["width"],v["height"],v["avg_frame_rate"])!=(1920,1080,"30/1"):raise ValueError("Unexpected output geometry")
    if abs(float(v["start_time"]))>.003 or abs(float(a["start_time"]))>.003 or abs(float(a["duration"])-d)>.05 or abs(float(v["duration"])-d)>.075:raise ValueError(f"Output timing drift: video={v.get('start_time')}/{v.get('duration')}, audio={a.get('start_time')}/{a.get('duration')}, WAV={d:.6f}")
    run("ffmpeg","-v","error","-xerror","-i",out,"-f","null","-")
    check_final(visual,out,plan,total)
def main():
    a=argparse.ArgumentParser(description=__doc__);s=a.add_subparsers(dest="op",required=True)
    m=s.add_parser("matrix");m.add_argument("visual",type=Path)
    p=s.add_parser("shard");p.add_argument("visual",type=Path);p.add_argument("first",type=int);p.add_argument("count",type=int);p.add_argument("output",type=Path)
    j=s.add_parser("assemble")
    for x in ("parts","visual","voice","plan","output"):j.add_argument(x,type=Path)
    j.add_argument("--music",type=Path)
    z=a.parse_args()
    if z.op=="matrix":print(json.dumps({"include":ranges(count(z.visual))},separators=(",",":")))
    elif z.op=="shard":shard(z.visual,z.first,z.count,z.output)
    else:assemble(z.parts,z.visual,z.voice,z.plan,z.output,z.music)
if __name__=="__main__":main()
