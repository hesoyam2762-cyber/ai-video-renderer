import json,sys,wave,math,hashlib
from pathlib import Path
import numpy as np
src,out=map(Path,sys.argv[1:]);rate=24000;N=1719*800
with wave.open(str(src),'rb') as f:
 assert (f.getframerate(),f.getsampwidth(),f.getnchannels())==(rate,2,1)
 y=np.frombuffer(f.readframes(f.getnframes()),'<i2').astype('float32')/32768
 assert 0<=N-len(y)<2400
voice=np.pad(y,(0,N-len(y))); t=np.arange(N)/rate
bed=np.zeros(N); fxs=np.zeros(N); rng=np.random.default_rng(20261215)
beat=60/80
# Unbroken original score, with a warmer motif at the real-world confirmation.
sections=[(0,[43,50,62]),(23.0,[48,55,64]),(39.1,[46,53,65])]
for start,pitch in sections:
 e=sections[sections.index((start,pitch))+1][0] if sections.index((start,pitch))+1<len(sections) else 57.3
 for at in np.arange(start,e,beat*6):
  sel=(t>=at)&(t<=at+beat*7.3);x=t[sel]-at
  envelope=np.clip(np.sin(np.pi*x/(beat*7.3)),0,1)**1.63
  for k,key in enumerate(pitch):
   f=440*2**((key-69)/12)
   bed[sel]+=envelope*(np.sin(2*np.pi*f*x+.27*np.sin(2*np.pi*.17*x+k))+.17*np.sin(2*np.pi*2*f*x))*.0106
# Air pass, reverse swell, compact low hit, click, paper, glass and spatial tail.
cues=[(.45,'glass'),(2.93,'reverse'),(6.11,'paper'),(9.07,'glass'),(12.32,'tap'),(14.20,'hit'),(15.68,'tap'),(18.64,'hit'),(21.28,'tail'),(23.42,'pass'),(25.71,'paper'),(27.93,'pass'),(30.97,'click'),(32.75,'reverse'),(35.95,'paper'),(39.22,'glass'),(42.08,'air'),(46.80,'hit'),(50.32,'pass'),(54.18,'tail')]
for at,kind in cues:
 length={'reverse':.45,'tail':.71,'hit':.31,'pass':.27,'paper':.32,'air':.4,'tap':.14,'click':.19,'glass':.36}[kind]
 q=t-at;m=(q>=0)&(q<length);x=q[m];n=rng.normal(0,1,len(x))
 if kind=='hit':sig=np.sin(2*np.pi*(79*x-28*x*x))*.062
 elif kind in ['tap','click']:sig=(.035*np.sin(2*np.pi*(217*x-35*x*x))+.022*n)
 elif kind in ['reverse','air','pass','paper']:sig=n*(.026+.009*np.sin(math.tau*26*x))
 else:sig=.035*np.sin(2*np.pi*(488*x+197*x*x))+.016*np.sin(2*np.pi*790*x)
 env=(1-np.exp(-165*x))*np.exp(-x*(9 if kind in ('hit','click','tap') else 4))*np.clip((length-x)*23,0,1)
 if kind=='reverse':env=np.sin(np.pi*x/(length+.025))*.75*x/length
 fxs[m]+=sig*env
lev=np.sqrt(np.convolve(voice[::120]**2,np.ones(10)/10,mode='same'));level=np.interp(np.arange(N),np.arange(len(lev))*120,lev)
side=(bed+fxs)*(1-.60*np.clip(level/.15,0,1))*np.clip(t/.28,0,1)*np.clip((t[-1]-t)/.43,0,1)
mix=np.clip(voice+side,-.99,.99)
assert np.corrcoef(voice,mix)[0,1]>.98
with wave.open(str(out),'wb') as f:
 f.setparams((2,2,rate,N,'NONE','not compressed'));a=np.column_stack([mix,mix]);f.writeframes((a*32767).astype('<i2').tobytes())
print('voice-match',np.corrcoef(voice,mix)[0,1])
