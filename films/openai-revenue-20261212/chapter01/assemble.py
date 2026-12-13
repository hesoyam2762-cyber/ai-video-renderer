from pathlib import Path
import hashlib, json, os, subprocess as sp
assert os.environ.get("GITHUB_ACTIONS")=="true"
def get(*cmd):
    return sp.check_output(cmd,text=True).strip()
def packets(p):
    return int(get("ffprobe","-v","error","-select_streams","v:0","-count_packets","-show_entries","stream=nb_read_packets","-of","csv=p=0",str(p)))
paths=sorted(Path("pieces").glob("ch01-*.mp4"))
assert len(paths)==20
order=[]
for i,p in enumerate(paths):
    assert p.stem==f"ch01-{i:02d}"
    a=930+1570*i//20; z=930+1570*(i+1)//20
    lines=[x.split() for x in p.with_suffix(".sha").read_text().splitlines()]
    assert [name for sha,name in lines]==[f"/tmp/avero-ch01/shot{n:05d}.jpg" for n in range(a,z)]
    assert packets(p)==z-a
    order.append(f"file '{p}'\nduration {(z-a)/30:.12f}\n")
Path("order.txt").write_text("".join(order))
voice=next(Path("audio").rglob("voice.wav"))
words=json.loads(next(Path("audio").rglob("words.json")).read_text())
assert hashlib.sha256(voice.read_bytes()).hexdigest()==words["voice_sha256"]
assert words["words"][87]["word"]=="start" and 31 < words["words"][87]["start"] < 32
out="AVERO-Revenue-Ch01-QA.mp4"
# This editor QA copy is original English voice only, not the finished master mix.
sp.check_call(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i","order.txt","-i",str(voice),
 "-filter_complex","[1:a]atrim=start=31:end=83.333333333,asetpts=PTS-STARTPTS,aresample=48000,pan=stereo|c0=0.707*c0|c1=0.707*c0,highpass=f=58,volume=6dB[v]",
 "-map","0:v:0","-map","[v]","-c:v","copy","-c:a","aac","-b:a","224k","-movflags","+faststart",out])
assert packets(out)==1570
sp.check_call(["ffmpeg","-v","error","-xerror","-i",out,"-f","null","-"])
