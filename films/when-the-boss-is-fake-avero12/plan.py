import os,json,wave,re,sys,hashlib
from pathlib import Path
import numpy as np
frames=1719
directory=Path(sys.argv[1])
voice=directory/'voice.wav';words=json.loads((directory/'words.json').read_text())
with wave.open(str(voice),'rb') as f:
 n=f.getnframes()
 assert (f.getframerate(),f.getsampwidth(),f.getnchannels())==(24000,2,1)
 assert 0<=frames*800-n<2400
assert hashlib.sha256(voice.read_bytes()).hexdigest()==words['voice_sha256']
assert words['match_ratio']>=.96,words['match_ratio']
scene=json.loads((Path(__file__).parent/'scenes.json').read_text())
cost={'call':2.8,'truth':3.3,'usd':1.49,'agents':2.3,'count':2.0,'vault':1.43,'evidence':1.56,'colleagues':1.6,'fakes':1.81,'private':1.9,'hkd':1.74}
palette={'live':0,'motion':0,'still':0}
F=[];last=0
for a,b,kind,key,*_ in scene:
 A,B=round(a*30),round(b*30)
 assert A==last and B>A
 F.extend([cost.get(key,1.04 if kind=='live' else 1.31)]*(B-A))
 palette[kind]+=B-A;last=B
assert len(F)==frames and scene[0][2]=='live' and len(set(s[3] for s in scene))==len(scene)
cs=np.r_[0,np.cumsum(F)]
cuts=[0]+[int(np.argmin(np.abs(cs-cs[-1]*k/20))) for k in range(1,20)]+[frames]
assert len(cuts)==21 and all(cuts[j]<cuts[j+1] for j in range(20))
layout=[dict(index=j,first=cuts[j],last=cuts[j+1]-1) for j in range(20)]
aud=dict(frames=frames,words=len(words['words']),voice_sha256=words['voice_sha256'],match=words['match_ratio'],source_ratios={k:v/frames for k,v in palette.items()},ranges=layout,voice_end=n/24000)
print(json.dumps(aud,indent=2))
if 'GITHUB_OUTPUT' in os.environ:
 with open(os.environ['GITHUB_OUTPUT'],'a') as f:print('matrix='+json.dumps(dict(include=layout),separators=(',',':')),file=f)
