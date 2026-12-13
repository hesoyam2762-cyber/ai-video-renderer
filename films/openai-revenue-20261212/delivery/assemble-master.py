"""Assemble the approved/verified hosted AVERO chapter pictures without picture re-encoding."""
import hashlib,json,os,subprocess as sp
from pathlib import Path
assert os.environ.get("GITHUB_ACTIONS")=="true"
base=Path("inputs")
N=27598; HZ=48000
chapters=[0,930,2500,5968,12655,19603,N]
ids=["opening","ch01","ch02","ch03","ch04","ch05"]
def get(*a):return sp.check_output(a,text=True).strip()
def run(*a):sp.check_call(a)
def locate(root,glob):
 v=list(root.rglob(glob)); assert len(v)==1,(root,glob,v)
 return v[0]
def video_meta(path,count=True):
 cmd=["ffprobe","-v","error","-select_streams","v:0"]
 if count:cmd+=["-count_packets"]
 cmd+=["-show_entries","stream=codec_name,width,height,nb_read_packets,time_base","-of","json",str(path)]
 return json.loads(get(*cmd))["streams"][0]
def hashes(path,n):
 out=get("ffmpeg","-v","error","-i",str(path),"-map","0:v:0","-frames:v",str(n),"-f","framemd5","-")
 return [line.rsplit(",",1)[1].strip() for line in out.splitlines() if not line.startswith("#")]
def pts(path):
 return [int(x.split(",")[0]) for x in get("ffprobe","-v","error","-select_streams","v:0","-show_packets","-show_entries","packet=pts","-of","csv=p=0",str(path)).splitlines()]
ordered=[locate(base/f,"*.mp4") for f in ids]
intro=ordered[0]
voice=locate(base/"narration","voice.wav")
wordfile=locate(base/"narration","words.json")
word=json.loads(wordfile.read_text())
assert hashlib.sha256(voice.read_bytes()).hexdigest()==word["voice_sha256"]
assert word["words"][86]["word"]=="account" and word["words"][86]["end"]<31<word["words"][87]["start"]
Path("picture").mkdir(exist_ok=True)
lines=[]
for i,path in enumerate(ordered):
 m=video_meta(path);n=chapters[i+1]-chapters[i]
 assert (m["codec_name"],m["width"],m["height"],int(m["nb_read_packets"]))==("h264",1920,1080,n),(path,m,n)
 name=f"picture/chapter{i:02}.mp4"
 # Reset each near-CFR stream in a common 90kHz clock, with no decoded-picture changes.
 run("ffmpeg","-v","error","-y","-i",str(path),"-map","0:v:0","-c:v","copy","-bsf:v","setts=pts=N*3000:dts=N*3000:duration=3000:time_base=1/90000","-video_track_timescale","90000",name)
 assert pts(name)==[j*3000 for j in range(n)],name
 lines.append(f"file '{name}'\nduration {n/30:.12f}\n")
Path("order.txt").write_text("".join(lines))
assert hashes(intro,930)==hashes("picture/chapter00.mp4",930)
SP=round(31*HZ)
SE=N*1600
REST=SE-SP
filter=(
 f"[1:a]aresample={HZ},atrim=end_sample={SP},apad=whole_len={SP},atrim=end_sample={SP},asetpts=PTS-STARTPTS[early];"
 f"[2:a]aresample={HZ},atrim=start_sample={SP},asetpts=PTS-STARTPTS,pan=stereo|c0=0.707*c0|c1=0.707*c0,highpass=f=58,volume=4.5dB,asplit=2[voice][side];"
 "[3:a]volume=1.1[score];[score][side]sidechaincompress=threshold=0.036:ratio=2:attack=24:release=280[duck];"
 f"[voice][duck]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.79:attack=5:release=70:level=false:latency=true,apad=whole_len={REST},atrim=end_sample={REST},asetpts=PTS-STARTPTS[later];"
 "[early][later]concat=n=2:v=0:a=1[a]"
)
out=Path("AVERO-OpenAI-Revenue-Master.mp4")
run("ffmpeg","-v","error","-y","-f","concat","-safe","0","-i","order.txt","-i",str(intro),"-i",str(voice),"-i","continuation-score.wav",
 "-filter_complex",filter,"-map","0:v:0","-map","[a]","-c:v","copy","-bsf:v","setts=pts=N*3000:dts=N*3000:duration=3000:time_base=1/90000","-video_track_timescale","90000",
 "-c:a","aac","-b:a","224k","-metadata:s:a:0","language=eng","-movflags","+faststart",str(out))
assert int(video_meta(out)["nb_read_packets"])==N
assert pts(out)==[i*3000 for i in range(N)]
assert hashes(intro,930)==hashes(out,930),"Approved intro video changed"
qa=get("ffmpeg","-hide_banner","-nostats","-i",str(out),"-v","info","-map","0:v:0","-map","0:a:0","-af","ebur128=peak=true:framelog=verbose","-f","null","-") if False else sp.run(["ffmpeg","-hide_banner","-nostats","-xerror","-i",str(out),"-af","ebur128=peak=true:framelog=verbose","-f","null","-"],text=True,stderr=sp.PIPE,check=True).stderr
Path("MASTER-QA.txt").write_text("1920x1080, exact 30 fps, 27,598 video frames, SHA-checked original voice, 930 intro frame hashes unchanged. Technical decode only.\n"+qa[-1500:])
# Semantic fifth break: use the actual transition wording from the locked narration.
def phrase_start(text,lo,hi):
 target=text.split(); ws=word["words"]
 for i in range(len(ws)-len(target)+1):
  t=ws[i].get("start")
  if t is not None and lo<=t<=hi and [v["word"] for v in ws[i:i+len(target)]]==target:
   return round(t*30)
 return None
endpart4=phrase_start("which brings us to",776,782) or phrase_start("the test for",776,782) or 23368
Path("delivery-boundaries.json").write_text(json.dumps({"fps":30,"final":N,"edges":[0,5968,12655,19603,endpart4,N]},indent=2))
