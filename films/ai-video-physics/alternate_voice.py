#!/usr/bin/env python3
"""Approved one-off English narration for AVERO physics, no remote voice calls."""
import json,re,sys,wave,os
from pathlib import Path
import numpy as np
from kokoro_onnx import Kokoro
P=Path(__file__).parent
text=json.loads((P/"narration/sections.json").read_text())
words=sum(len(s.split()) for s in text)
assert 2400<=words<=2800
m=Kokoro(sys.argv[1],sys.argv[2])
class TypedModelSession:
    """Match this ONNX export's tensor types, including float speed."""
    def __init__(self, original):
        self.original=original
        types={"tensor(float)":np.float32,"tensor(float16)":np.float16,"tensor(int64)":np.int64,"tensor(int32)":np.int32,"tensor(double)":np.float64}
        self.types={x.name:types[x.type] for x in original.get_inputs() if x.type in types}
    def __getattr__(self,key):
        return getattr(self.original,key)
    def run(self, outputs, inputs, *args, **kwargs):
        return self.original.run(outputs,{k:np.asarray(v,dtype=self.types[k]) if k in self.types else v for k,v in inputs.items()},*args,**kwargs)
m.sess=TypedModelSession(m.sess)
output=Path("voice");output.mkdir(exist_ok=True)
voice="am_michael"
def pcm(w):
    a=np.asarray(w,dtype=np.float32)
    if a.ndim!=1 or not np.isfinite(a).all() or len(a)<960:raise ValueError("Invalid Kokoro audio")
    peak=float(np.max(np.abs(a)))
    if peak<.02:raise ValueError("Silent speech")
    return (np.clip(a*min(1.0,.90/peak),-.90,.90)*32767).astype("<i2")
def synth(line):
    spell=line.replace("Physics IQ","Physics I Q").replace("PhyWorldBench","Phy World Bench")
    arr,sr=m.create(spell,voice=voice,speed=1.0,lang="en-us")
    assert sr==24000
    return pcm(arr)
def cues_for(par):
    parts=re.split(r"(?<=[.!?])\s+(?=[A-Z])",par)
    batch=""
    for v in parts:
        if batch and len((batch+" "+v).split())>48:
            yield batch;batch=""
        batch=(batch+" "+v).strip()
    if batch: yield batch
test=synth(text[0].split("\n\n")[0].split(" It's hanging",1)[0])
with wave.open(str(output/"probe.wav"),"wb") as w:
    w.setparams((1,2,24000,0,"NONE","not compressed"));w.writeframes(test.tobytes())
print("One voice verified for basic audio integrity: Kokoro am_michael",flush=True)
rows=[];cursor=0
with wave.open(str(output/"voice.wav"),"wb") as w:
    w.setparams((1,2,24000,0,"NONE","not compressed"))
    for j,part in enumerate(text,1):
        start=cursor; subsegs=[]
        for para in part.split("\n\n"):
            for cue in cues_for(para):
                a=synth(cue)
                start_cue=cursor
                w.writeframesraw(a.tobytes());cursor+=len(a)
                subsegs.append(dict(start=start_cue/24000,end=cursor/24000,text=cue))
                between=np.zeros(3600,np.int16);w.writeframesraw(between.tobytes());cursor+=len(between)
            gap=np.zeros(5280,np.int16);w.writeframesraw(gap.tobytes());cursor+=len(gap)
        rows.append(dict(part=j,duration_seconds=(cursor-start)/24000,seconds_in=start/24000,words=len(part.split()),internal_timing=subsegs))
        print(f"Block {j}/{len(text)}: {(cursor-start)/24000:.2f}s",flush=True)
(output/"timing.json").write_text(json.dumps(dict(duration_seconds=cursor/24000,narrated_words=words,parts=rows,voice="Kokoro am_michael",user_approved_one_off=True),indent=2))
