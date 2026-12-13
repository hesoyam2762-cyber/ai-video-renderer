"""Frame-verified hosted QA assembly for revenue chapters 3–5."""
import hashlib, json, os, subprocess as sp
from pathlib import Path
assert os.environ.get("GITHUB_ACTIONS")=="true"
chapter=os.environ["CHAPTER"]; low=int(os.environ["LOW"]); high=int(os.environ["HIGH"])
def get(*cmd): return sp.check_output(cmd,text=True).strip()
def frame_count(p):
    cmd=["ffprobe","-v","error","-select_streams","v:0","-count_packets","-show_entries","stream=nb_read_packets","-of","csv=p=0",str(p)]
    return int(get(*cmd))
seen=[]
order=[]
for i in range(20):
    lo=low+(high-low)*i//20; hi=low+(high-low)*(i+1)//20
    p=Path("pieces")/f"ch{chapter}-{i:02}.mp4"
    hs=[x.split() for x in p.with_suffix(".sha").read_text().splitlines()]
    assert [x[1] for x in hs]==[f"/tmp/avero-main-frames/shot{n:05d}.jpg" for n in range(lo,hi)]
    assert frame_count(p)==hi-lo
    seen.extend(range(lo,hi))
    order.append(f"file '{p}'\nduration {(hi-lo)/30:.12f}\n")
assert seen==list(range(low,high))
Path("order.txt").write_text("".join(order))
voice=next(Path("audio").rglob("voice.wav"))
words=json.loads(next(Path("audio").rglob("words.json")).read_text())
assert hashlib.sha256(voice.read_bytes()).hexdigest()==words["voice_sha256"]
out=f"AVERO-Revenue-Ch{chapter}-QA.mp4"
filter=f"[1:a]atrim=start={low/30:.12f}:end={high/30:.12f},asetpts=PTS-STARTPTS,aresample=48000,pan=stereo|c0=0.707*c0|c1=0.707*c0,highpass=f=58,volume=3.5dB,alimiter=limit=0.79:attack=4:release=65:level=false:latency=true,apad=whole_dur={(high-low)/30:.12f}[v]"
sp.check_call(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i","order.txt","-i",str(voice),"-filter_complex",filter,"-map","0:v:0","-map","[v]","-c:v","copy","-bsf:v","setts=pts=N*3000:dts=N*3000:duration=3000","-video_track_timescale","90000","-c:a","aac","-b:a","224k","-movflags","+faststart",out])
assert frame_count(out)==high-low
ticks=get("ffprobe","-v","error","-select_streams","v:0","-show_packets","-show_entries","packet=pts","-of","csv=p=0",out).splitlines()
assert [int(t.split(",")[0]) for t in ticks]==[i*3000 for i in range(high-low)], "Non-contiguous presentation timestamps"
sp.check_call(["ffmpeg","-v","error","-xerror","-i",out,"-f","null","-"])
