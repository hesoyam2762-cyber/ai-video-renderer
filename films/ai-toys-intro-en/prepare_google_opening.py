from pathlib import Path
import math, json, os, re, subprocess as sp, wave
import numpy as np
root=Path("mix-work")
p=root/"google"
meta=json.loads((p/"words.json").read_text())
assert meta["match_ratio"]>=.95
words=meta["words"]
def cue(word,edge="start"):
    rs=[r[edge] for r in words if r["word"]==word and r[edge] is not None]
    if len(rs)!=1: raise RuntimeError(f"No unique verified timing for {word}: {rs}")
    return float(rs[0])
beats={k:cue(v) for k,v in {"love":"love","guidelines":"guidelines","december":"december","pulling":"pulling","approval":"approval","who":"who's"}.items()}
voice_end=cue("room","end")
voice_begin=next(r["start"] for r in words if r["start"] is not None)
assert voice_begin<.8 and .0<=voice_end<meta["duration_seconds"]+.01, (voice_begin,voice_end)
figure_frames=max(900,min(1020,math.ceil((voice_end+.65)*30)))
dur=figure_frames/30
if voice_end+.32>dur: raise RuntimeError(f"Opening exceeds target: {voice_end}s")
beats["total_frames"]=figure_frames
(root/"voice").mkdir(exist_ok=True)
(root/"voice"/"beats.json").write_text(json.dumps(beats,indent=2))
r=48000;n=round(dur*r);t=np.arange(n)/r
st=np.zeros((n,2))
rng=np.random.default_rng(42)
def add(s,d,f,g,side,pluck):
    i=round(s*r);j=min(n,i+round(d*r));tt=np.arange(j-i)/r
    if pluck: q=(np.sin(2*np.pi*f*tt)+.19*np.sin(2*np.pi*f*2.006*tt))*(1-np.exp(-tt*37))*np.exp(-tt*1.7)
    else: q=np.sin(2*np.pi*f*tt+(.075*np.sin(2*np.pi*.39*tt)))*np.sin(np.pi*tt/d)**1.5
    st[i:j,0]+=q*g*(1-side);st[i:j,1]+=q*g*(1+side)
for start,rat in [(0,1),(dur*.2,1.121),(dur*.4,1),(dur*.61,.89),(dur*.81,1)]:
    for j,f in enumerate((73.416,110,146.832,174.614)): add(start+.15*j,dur*.22,f*rat,.018 if j<2 else .009,(-1)**j*.32,False)
    for j in range(3): add(start+.65+j*1.3,2,(220,293.665,329.628)[j]*rat,.025,(-1)**j*.3,True)
for at in [beats["guidelines"]-.09,beats["pulling"]+.03]:
    i=round(at*r);m=int(.21*r);tt=np.arange(m)/r
    q=np.convolve(rng.normal(size=m),np.hanning(19)/9,'same')*(1-np.exp(-tt*30))*np.exp(-tt*17)
    st[i:i+m]+=q[:,None]*.075
st*=np.minimum(t/.4,1)[:,None]*np.minimum((dur-t)/.8,1)[:,None]
with wave.open(str(root/"score.wav"),"wb") as f:
    f.setparams((2,2,r,n,'NONE','not compressed'));f.writeframes(np.int16(np.clip(st,-1,1)*32767).tobytes())
fade=max(0,voice_end+.01)
fc=f"[0:a]atrim=end={min(meta['duration_seconds'],voice_end+.09)},afade=t=out:st={fade}:d=0.07,loudnorm=I=-18.7:TP=-3:LRA=8,aresample=48000,apad,pan=stereo|c0=c0|c1=c0,asplit=2[v][side];[1:a][side]sidechaincompress=threshold=0.085:ratio=2.7:attack=18:release=250[score];[v][score]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.77[m]"
sp.run(["ffmpeg","-v","error","-y","-i",str(p/"voice.wav"),"-i",str(root/"score.wav"),"-filter_complex",fc,"-map","[m]","-t",str(dur),"-ar","48000","-c:a","pcm_s16le",str(root/"voice"/"mix.wav")],check=True)
m=[{"index":f"{i+1:02}","first":i*figure_frames//20+1,"last":(i+1)*figure_frames//20} for i in range(20)]
with open(os.environ["GITHUB_OUTPUT"],"a") as f:
    print("matrix="+json.dumps({"include":m}),file=f)
    print("frames="+str(figure_frames),file=f)
print(beats, voice_end, dur)
