import json, math, re, subprocess, sys, tempfile, wave
from pathlib import Path
src, subs, out = map(Path, sys.argv[1:])
# Checked against the word-timed transcript of the original Google Algenib recording.
ranges = [(19.78,73.97),(93.70,150.75),(155.50,216.65),(235.78,295.14),
          (314.55,375.60),(393.06,447.92),(468.42,525.53),(544.91,600.00)]
total = sum(b-a for a,b in ranges)
ratio = 600 / total
rate = 48000
target_frames = 600*rate
def timestamp(seconds):
    n=round(seconds*1000)
    return f"{n//3600000:02}:{n//60000%60:02}:{n//1000%60:02}.{n%1000:03}"
def seconds(s):
    h,m,s=s.split(":")
    return 3600*int(h)+60*int(m)+float(s)
out.mkdir(parents=True,exist_ok=True)
captions=[]
for item in subs.read_text(encoding="utf-8").strip().split("\n\n")[1:]:
    line,*body=item.splitlines()
    start,end=map(seconds,line.split(" --> "))
    txt=" ".join(body).replace("Research was used tests such as OS World","Researchers use tests such as OSWorld")
    captions.append((start,end,txt))
metadata=[];appendix=["WEBVTT",""];offset=0
with tempfile.TemporaryDirectory() as work, wave.open(str(out/"voice.wav"),"wb") as w:
    w.setparams((1,2,rate,target_frames,"NONE","not compressed"))
    for j,(start,end) in enumerate(ranges):
        n=(target_frames-offset if j==len(ranges)-1 else round((end-start)*ratio*rate))
        p=Path(work)/f"{j}.wav"
        subprocess.run(["ffmpeg","-v","error","-y","-ss",str(start),"-i",str(src),"-t",f"{n/rate:.8f}",
           "-vn","-ac","1","-ar",str(rate),"-af",f"atrim=duration={end-start:.6f},atempo={1/ratio:.8f},apad",
           "-c:a","pcm_s16le",str(p)],check=True)
        with wave.open(str(p),"rb") as part:
            raw=part.readframes(n)
        w.writeframesraw((raw+b"\0"*(n*2))[:n*2])
        for a,b,t in captions:
            if a < start-0.01 or b > end+0.001: continue
            t0=offset/rate+max(0,a-start)*ratio
            t1=min((offset+n)/rate,offset/rate+(b-start)*ratio)
            if t1<=t0: continue
            appendix += [f"{timestamp(t0)} --> {timestamp(t1)}",t,""]
        metadata.append({"part":j+1,"duration_seconds":n/rate})
        offset += n
assert offset==target_frames
vtt="\n".join(appendix)+"\n"
assert vtt.count(" --> ")>=130 and "documentary narration" not in vtt.casefold() and "additional words" not in vtt.casefold()
(out/"captions.en.vtt").write_text(vtt,encoding="utf-8")
(out/"narration.json").write_text(json.dumps({"parts":metadata},indent=2),encoding="utf-8")
print("Eight cuts checked; output narration runs exactly 600 seconds.")
