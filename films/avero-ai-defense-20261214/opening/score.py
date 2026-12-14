"""Original understated score and sparse diegetic-style editorial accents."""
import json,math,os,wave
from pathlib import Path
import numpy as np
p=Path(os.environ['FILM']); cfg=json.loads((p/'schedule.json').read_text())
N=cfg['frames']*1600; sr=48000
t=np.arange(N,dtype=np.float64)/sr; w=math.tau
rng=np.random.default_rng(12871)
def fade(x,lo,hi): return np.clip((x-lo)/(hi-lo),0,1)
pad=np.zeros(N)
for base,beat in [(55,0),(65.406,10),(49,19),(58.27,29),(73.416,39),(55,50)]:
    z=np.maximum(t-beat,0); env=fade(t,beat,beat+2.6)*(1-fade(t,beat+6,beat+10))
    pad+=env*(.018*np.sin(w*base*z+.08*np.sin(w*.23*z))+.006*np.sin(w*(base*1.5+.18)*z)+.004*np.sin(w*(base*2.013)*z))
# A subtle wood/glass impulse only where an object or source arrives.
accent=np.zeros(N)
for frame,(amp,base) in zip(cfg['sound_marks'],[(.021,278),(.016,415),(.018,345),(.014,496)]):
    z=t-frame/30; q=(z>=0)&(z<.35); zz=z[q]
    accent[q]+=amp*(np.sin(w*base*zz)+.38*np.sin(w*base*2.41*zz))*np.exp(-zz*22)*np.minimum(zz/.005,1)
bed=pad+accent
side=.0017*np.sin(w*97.8*t)*fade(t,1,6)
y=np.stack((bed+side,bed-side),1)
Path('output').mkdir(exist_ok=True)
with wave.open('output/underscore.wav','wb') as f:
    f.setparams((2,2,sr,0,'NONE','not compressed'));f.writeframes(np.rint(y*32767).astype('<i2').tobytes())
