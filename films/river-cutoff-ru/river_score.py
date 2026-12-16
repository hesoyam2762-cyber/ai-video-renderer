"""Generate the original AVERO test score at the locked narration length."""
import argparse, math, wave
import numpy as np
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('voice',type=Path);p.add_argument('score',type=Path)
a=p.parse_args()
with wave.open(str(a.voice),'rb') as r:
    length=r.getnframes()/r.getframerate()
rate=24000
size=round(length*rate)
out=np.zeros((size,2),dtype=np.float32)
# One evolving score; pads alternate through the same four voicings without edit resets.
voicings=[(73.416,110.0,164.814,220.0),(65.406,97.999,130.813,195.998),
          (55.0,82.407,130.813,164.814),(58.27,87.307,138.591,174.614)]
for i,on in enumerate(np.arange(0,length,13.4)):
    st=round(on*rate)
    t=np.arange(min(round(18.5*rate),size-st),dtype=np.float64)/rate
    attack=np.sin(np.minimum(1,t/3.6)*math.pi/2)**2
    tail=np.sin(np.clip((18.5-t)/5.1,0,1)*math.pi/2)**2
    for j,f in enumerate(voicings[i%4]):
        env=attack*tail*.155*(.79+.21*np.sin(2*math.pi*(.061+j*.011)*t+i*.13))
        x=np.sin(2*math.pi*f*t+.22*np.sin(2*math.pi*.19*t))+.08*np.sin(4*math.pi*f*t+0.5)
        for k,pan in enumerate((.52+.08*(j%3),.67-.08*(j%3))):
            out[st:st+len(t),k]+=x*env*pan
def bell(ts,f,power):
    st=round(ts*rate)
    if st>=size:return
    t=np.arange(min(rate*3,size-st),dtype=float)/rate
    x=np.sin(2*math.pi*f*t)+.21*np.sin(2*math.pi*f*1.998*t)+.064*np.sin(2*math.pi*f*3.017*t)
    env=(1-np.exp(-18*t))*np.exp(-1.72*t)*power
    out[st:st+len(t),0]+=x*env*.78
    out[st:st+len(t),1]+=x*env*.44
for i,on in enumerate(np.arange(0,length,13.4)):
    freqs=voicings[i%4]
    for j,(when,octave) in enumerate(((1.55,2),(4.36,3),(8.2,2),(10.79,4))):
        bell(on+when,freqs[(i+j)%4]*octave,.056 if j!=2 else .036)
tail=min(size,round(3.35*rate));out[-tail:]*=np.linspace(1,0,tail)[:,None]
peak=float(np.max(np.abs(out)))
if peak>0:out*=min(1.0,.62/peak)
a.score.parent.mkdir(exist_ok=True,parents=True)
with wave.open(str(a.score),'wb') as w:
    w.setparams((2,2,rate,0,'NONE','not compressed'))
    w.writeframes((out*32767).astype('<i2').tobytes())
print(f'Original stereo score: {length:.3f}s, {size} samples per channel')
