from pathlib import Path
import os,json,hashlib,subprocess as sp
assert os.environ.get("GITHUB_ACTIONS")=="true"
def n(p):
    cmd=["ffprobe","-v","error","-select_streams","v:0","-count_packets","-show_entries","stream=nb_read_packets","-of","csv=p=0",str(p)]
    return int(sp.check_output(cmd,text=True).strip())
records=[]
def append(base,name,a,z):
    p=Path(base)/f"{name}.mp4"
    hs=[x.split() for x in p.with_suffix(".sha").read_text().splitlines()]
    names=[x[1] for x in hs]
    if base=="base-pieces": expected=[f"/tmp/avero-ch01/shot{f:05d}.jpg" for f in range(a,z)]
    else: expected=[f"/tmp/avero-ch01-patch/shot{f:05d}.jpg" for f in range(a,z)]
    assert names==expected,(p,a,z)
    assert n(p)==z-a
    records.append((p,a,z))
for i in range(14):
    append("base-pieces",f"ch01-{i:02}",930+1570*i//20,930+1570*(i+1)//20)
for i in range(20):
    append("patch-pieces",f"tail-{i:02}",2029+471*i//20,2029+471*(i+1)//20)
assert [f for p,a,z in records for f in range(a,z)]==list(range(930,2500))
Path("patch-order.txt").write_text("".join(f"file '{p}'\nduration {(z-a)/30:.12f}\n" for p,a,z in records))
voice=next(Path("audio").rglob("voice.wav"))
words=json.loads(next(Path("audio").rglob("words.json")).read_text())
assert hashlib.sha256(voice.read_bytes()).hexdigest()==words["voice_sha256"]
out="AVERO-Revenue-Ch01-QA-v2.mp4"
filters="[1:a]atrim=start=31:end=83.333333333,asetpts=PTS-STARTPTS,aresample=48000,pan=stereo|c0=0.707*c0|c1=0.707*c0,highpass=f=58,volume=3.5dB,alimiter=limit=0.79:attack=4:release=65:level=false:latency=true[v]"
sp.check_call(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i","patch-order.txt","-i",str(voice),"-filter_complex",filters,"-map","0:v:0","-map","[v]","-c:v","copy","-c:a","aac","-b:a","224k","-movflags","+faststart",out])
assert n(out)==1570
sp.check_call(["ffmpeg","-v","error","-xerror","-i",out,"-f","null","-"])
