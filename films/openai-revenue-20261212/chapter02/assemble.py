"""Build the chapter-two voice QA from 20 contiguous picture runs."""
from pathlib import Path
import hashlib,json,os,subprocess as sp
assert os.environ.get("GITHUB_ACTIONS")=="true"
def packet_count(p):
    cmd=["ffprobe","-v","error","-select_streams","v:0","-count_packets","-show_entries","stream=nb_read_packets","-of","csv=p=0",str(p)]
    return int(sp.check_output(cmd,text=True).strip())
records=[]
for i in range(20):
    a=2500+3468*i//20; z=2500+3468*(i+1)//20
    p=Path("pieces")/f"ch02-{i:02}.mp4"
    hs=[x.split() for x in p.with_suffix(".sha").read_text().splitlines()]
    assert [x[1] for x in hs]==[f"/tmp/avero-ch02/shot{n:05d}.jpg" for n in range(a,z)]
    assert packet_count(p)==z-a
    records.append((p,a,z))
assert [f for p,a,z in records for f in range(a,z)]==list(range(2500,5968))
Path("order.txt").write_text("".join(f"file '{p}'\nduration {(z-a)/30:.12f}\n" for p,a,z in records))
voice=next(Path("audio").rglob("voice.wav"))
words=json.loads(next(Path("audio").rglob("words.json")).read_text())
assert hashlib.sha256(voice.read_bytes()).hexdigest()==words["voice_sha256"]
out="AVERO-Revenue-Ch02-QA.mp4"
filters="[1:a]atrim=start=83.333333333:end=198.933333333,asetpts=PTS-STARTPTS,aresample=48000,pan=stereo|c0=0.707*c0|c1=0.707*c0,highpass=f=58,volume=3.5dB,alimiter=limit=0.79:attack=4:release=65:level=false:latency=true[v]"
sp.check_call(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i","order.txt","-i",str(voice),"-filter_complex",filters,"-map","0:v:0","-map","[v]","-c:v","copy","-c:a","aac","-b:a","224k","-movflags","+faststart",out])
assert packet_count(out)==3468
sp.check_call(["ffmpeg","-v","error","-xerror","-i",out,"-f","null","-"])
