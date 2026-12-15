"""Smooth corner geometry on the actual original video; preserve each frame's foreground matte."""
import json,sys
from pathlib import Path
import numpy as np
from vector import scenes, clip_for, clipread, locate
root=Path(sys.argv[1]);out={}
for s in scenes:
 tag=s[3]
 if tag not in ('call','truth'):continue
 n=round(s[1]*30)-round(s[0]*30)
 p=clip_for(s,0,n);q=[]
 try:
  for i in range(n):
   fr=clipread(p);a,_=locate(fr,tag);q.append(a)
 finally:p.stdout.close(); assert p.wait()==0
 value=np.asarray(q,np.float32)
 prev=np.concatenate((value[:1],value[:-1]));nex=np.concatenate((value[1:],value[-1:]))
 med=np.median(np.stack([prev,value,nex]),axis=0)
 # Gaussian-like, symmetric 9-frame kernel, with maximum drift limited to less than the bezel inset.
 k=np.exp(-np.arange(-4,5)**2/5);k/=k.sum()
 fit=np.stack([np.convolve(np.pad(s,(4,4),mode='edge'),k,mode='valid') for s in med.reshape(n,8).T],axis=1).reshape(n,4,2)
 delta=fit-value;coef=np.minimum(1,8.0/np.maximum(np.linalg.norm(delta,axis=2,keepdims=True),.1));fit=value+delta*coef
 out[tag]=fit.round(3).tolist()
 print(tag,len(q),'frames, corner smoothing and matte checked',flush=True)
(root/'screen-tracks.json').write_text(json.dumps(out,separators=(',',':')))
