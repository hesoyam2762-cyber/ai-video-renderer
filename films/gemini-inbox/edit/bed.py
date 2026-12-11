"""Original understated ambient and object sound. No music or audio from references."""
import math,random,wave,struct,json,sys
from pathlib import Path
p=Path(sys.argv[1]);d=json.loads((p/'preview-timeline.json').read_text());sr=48000
rng=random.Random(606)
n=d['frame_count']*1600; a=d['anchors']
tau=math.tau
def voice(t,at,A,k,f):
 e=t-at
 return A*math.exp(-e*k)*math.sin(tau*f*e)*min(1,e*200) if 0<e<.65 else 0
with wave.open(str(p/'original-bed.wav'),'wb') as w:
 w.setparams((2,2,sr,0,'NONE','not compressed')); buff=bytearray();lownoise=0
 for i in range(n):
  t=i/sr
  lownoise=.969*lownoise+.031*rng.uniform(-1,1)
  vol=min(1,t/.5,(n-i)/sr/.40)*(1-.59*math.exp(-((t-a['hypothetical'])/.86)**2))
  base=vol*(.0050*math.sin(tau*55*t)*(.85+.15*math.sin(.63*t))+.0037*math.sin(tau*82.48*t+.15*math.sin(t))+.0019*math.sin(tau*110.1*t)+.014*lownoise)
  e=voice(t,a['promise']+.44,.028,24,239)+voice(t,a['announced']+.45,.012,15,162)+voice(t,a['send']+.012,.035,24,112)
  stereo=.0014*vol*math.sin(tau*165.1*t+.30*math.sin(.32*t))
  buff+=struct.pack('<hh',round((base+e+stereo)*32767),round((base+e-stereo)*32767))
  if len(buff)>262144:w.writeframesraw(buff);buff.clear()
 w.writeframesraw(buff)
