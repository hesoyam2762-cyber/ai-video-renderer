"""Preserve original voices and approved intro mix. One seamless body score, no TTS."""
import json,sys,wave,math,hashlib
from pathlib import Path
import numpy as np
B=[Path(sys.argv[1]),Path(sys.argv[2])]
dst=Path(sys.argv[3])
R=24000
F=[9289,9607]
H=['3adffe25f877a455b4b9a9c01ba60662ffa6f1c19b3acd2021aa736be06408a3','267bbf17025d86f7af867416ea2b550cdc15a38df06b99fe0a49581ce74f291d']
samples=[]
for i,p in enumerate(B):
 with open(p,'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==H[i]
 with wave.open(str(p),'rb') as w:
    assert (w.getframerate(),w.getsampwidth(),w.getnchannels())==(R,2,1)
    y=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype('float32')/32768
 n=F[i]*800
 assert 0<=n-len(y)<800
 samples.append(np.pad(y,(0,n-len(y))))
v=np.concatenate(samples)
n=len(v)
bed=np.zeros(n,dtype='float32')
sfx=bed.copy()
rng=np.random.default_rng(20261215)
beat=.75
# Same tonal identity as the intro; recurring, continuous, not restarted at each chapter.
triads=[[46,53,65],[43,50,62],[48,55,64],[46,53,60],[41,48,60],[43,50,62]]
for j,t in enumerate(np.arange(-2.10,n/R,beat*6)):
 lo,hi=max(0,int(t*R)),min(n,math.ceil((t+beat*7.3)*R))
 if hi<=lo:continue
 x=np.arange(lo,hi)/R-t
 env=np.clip(np.sin(np.pi*x/(beat*7.3)),0,1)**1.63
 q=triads[(j//5)%len(triads)]
 for k,key in enumerate(q):
    f=440*2**((key-69)/12)
    bed[lo:hi]+=env*(np.sin(2*np.pi*f*x+.29*np.sin(2*np.pi*.17*x+k))+.17*np.sin(2*np.pi*2*f*x))*.0106
# Each selected cue is attached to one narrative reveal or physical response, not every cut.
b=F[0]/30
events=[(3.28,'pass'),(10.48,'paper'),(15.11,'click'),(18.32,'hit'),(27.22,'paper'),(42.60,'paper'),(49.06,'glass'),(61.64,'reverse'),(74.4,'tail'),(78.0,'hit'),(123.46,'paper'),(150.35,'click'),(169,'tail'),(191.89,'reverse'),(192.46,'hit'),(211.95,'click'),(236.05,'hit'),(248.32,'paper'),(265.25,'tail'),(283.32,'pass'),(305.21,'glass'),(b+10.11,'hit'),(b+29.48,'click'),(b+45.16,'hit'),(b+70.36,'click'),(b+108.8,'pass'),(b+117.23,'paper'),(b+140.61,'glass'),(b+151.18,'tail'),(b+171.21,'click'),(b+189.9,'pass'),(b+252.68,'reverse'),(b+258.14,'paper'),(b+264.54,'tail'),(b+270.78,'click'),(b+287.82,'hit'),(b+300.56,'pass'),(b+318.26,'hit')]
for at,kind in events:
 length={'reverse':.45,'tail':.71,'hit':.31,'pass':.27,'paper':.32,'air':.4,'tap':.14,'click':.19,'glass':.36}[kind]
 lo,hi=round(at*R),min(n,round((at+length)*R))
 x=np.arange(hi-lo)/R
 noise=rng.normal(0,1,len(x))
 if kind=='hit':sig=np.sin(2*np.pi*(79*x-28*x*x))*.05
 elif kind in ('click','tap'):sig=.035*np.sin(2*np.pi*(217*x-35*x*x))+.015*noise
 elif kind in ('reverse','air','pass','paper'):sig=noise*(.019+.007*np.sin(math.tau*26*x))
 else:sig=.030*np.sin(2*np.pi*(488*x+197*x*x))+.013*np.sin(2*np.pi*790*x)
 env=(1-np.exp(-165*x))*np.exp(-x*(9 if kind in ('hit','click','tap') else 4))*np.clip((length-x)*23,0,1)
 if kind=='reverse':env=np.sin(np.pi*x/(length+.025))*.75*x/length
 sfx[lo:hi]+=sig*env
lev=np.sqrt(np.convolve(v[::120]**2,np.ones(10)/10,mode='same'))
level=np.interp(np.arange(n),np.arange(len(lev))*120,lev)
side=(bed+sfx)*(1-.60*np.clip(level/.15,0,1))
side[:round(R*.32)]*=np.linspace(0,1,round(R*.32))
side[-round(R*.43):]*=np.linspace(1,0,round(R*.43))
mix=np.clip(v+side,-.99,.99)
quality=float(np.corrcoef(v,mix)[0,1])
assert quality>.98,quality
with wave.open(str(dst),'wb') as f:
 f.setparams((2,2,R,n,'NONE','not compressed'));f.writeframes((np.column_stack([mix,mix])*32767).astype('<i2').tobytes())
print(json.dumps(dict(body_samples=n,body_voice_sha256=H,body_mix_correlates=quality)))
