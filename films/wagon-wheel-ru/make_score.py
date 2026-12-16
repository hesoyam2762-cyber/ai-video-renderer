"""Original editorial cue, no samples; write an exactly timed stereo WAV."""
import sys,wave
import numpy as np
from pathlib import Path
d=float(sys.argv[1]); sr=48000; n=round(d*sr)
out=np.zeros((n,2),dtype=np.float64)
rng=np.random.default_rng(108)
b=60/88
def put(start,dur,fn,pan=0):
 i=round(start*sr); k=min(n-i,round(dur*sr))
 if k<=0:return
 tt=np.arange(k)/sr
 x=fn(tt)*np.minimum(tt/.012,1)*np.minimum(np.maximum((dur-tt)/.045,0),1)
 out[i:i+k,0]+=x*np.sqrt((1-pan)*.5)
 out[i:i+k,1]+=x*np.sqrt((1+pan)*.5)
def hz(m): return 440*2**((m-69)/12)
patterns=[(57,60,64,69,67,64,60,62),(53,57,60,65,64,60,57,55),(60,64,67,72,71,67,64,62),(55,59,62,67,69,62,59,57)]
for j in range(int(d/(4*b))+2):
 pat=patterns[j%4]
 for h,m in enumerate(pat):
  t=j*4*b+h*b/2
  amp=(.055 if h%2==0 else .024)*(0.92+0.12*rng.random())
  f=hz(m)
  put(t,.55,lambda x:amp*np.exp(-7*x)*(np.sin(2*np.pi*f*x)+.32*np.sin(4*np.pi*f*x)+.12*np.sin(6*np.pi*f*x)),(-1)**h*.36)
 for h in (0,2):
  f=hz(pat[0]-24)
  put(j*4*b+h*b,.91,lambda x:.078*np.exp(-3.4*x)*(np.sin(2*np.pi*f*x)+.12*np.sin(4*np.pi*f*x)))
 for h in (1,3):
  put(j*4*b+h*b+.024,.15,lambda x:.021*np.exp(-26*x)*(np.sin(2*np.pi*1430*x)*np.sin(2*np.pi*1977*x)),.21)
tt=np.arange(n)/sr
out*=np.minimum(tt/.28,1)[:,None]*np.minimum(np.maximum((d-tt)/.62,0),1)[:,None]
with wave.open(sys.argv[2],"wb") as w:
 w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr)
 w.writeframes((np.clip(out,-1,1)*32767).astype('<i2').tobytes())
