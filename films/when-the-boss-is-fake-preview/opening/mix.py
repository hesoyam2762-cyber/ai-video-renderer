import sys,wave,math,json
import numpy as np
from pathlib import Path
src,names,output=sys.argv[1:4]; spec=json.loads(Path(names).read_text()); fps=30
with wave.open(src) as w:
    assert w.getsampwidth()==2
    rate=w.getframerate();nchan=w.getnchannels()
    voice=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float32)/32768
    if nchan>1:voice=voice.reshape(-1,nchan).mean(axis=1)
N=len(voice);t=np.arange(N)/rate;pad=np.zeros(N);beat=60/72
notes=[[48,55,60,62],[45,52,55,60],[41,48,57,60],[43,50,55,60]]
for start in np.arange(0,t[-1]+1,beat*8):
    a=round(start*rate);b=min(N,a+round(beat*9*rate));tt=t[a:b]-start
    vo=notes[int(round(start/(beat*8)))%len(notes)]
    for k,n in enumerate(vo):
        fr=440*2**((n-69)/12)
        env=np.sin(np.pi*np.minimum(1,tt/(beat*9)))**1.25
        pad[a:b]+=env*(np.sin(2*np.pi*fr*tt+.21*np.sin(2*np.pi*.17*tt))+.24*np.sin(2*np.pi*2*fr*tt+k))*.006
rng=np.random.default_rng(20261215)
events=[s['start']/fps for s in spec['scenes'][1:]]
for sec in events+[int(spec['events']['hkd'])/fps,int(spec['events']['usd'])/fps]:
    a=int(sec*rate);b=min(N,a+int(.22*rate));tt=np.arange(b-a)/rate
    pad[a:b]+=.018*(1-np.exp(-tt*110))*np.exp(-tt*24)*(np.sin(2*np.pi*(154*tt-120*tt**2))+.28*rng.normal(0,1,len(tt)))
meas=np.sqrt(np.convolve(voice[::120]**2,np.ones(10)/10,mode='same'));level=np.interp(np.arange(N),np.arange(len(meas))*120,meas)
pad*=1-.65*np.minimum(level/.12,1)
pad*=np.minimum(1,np.maximum(0,(t[-1]-t)/.38))
peak=np.max(np.abs(voice))
m=(voice*min(1.05,.82/max(peak,1e-4)))+pad
st=np.column_stack([m,m])
with wave.open(output,'wb') as w:w.setparams((2,2,rate,N,'NONE','not compressed'));w.writeframes((np.clip(st,-.999,.999)*32767).astype('<i2').tobytes())
