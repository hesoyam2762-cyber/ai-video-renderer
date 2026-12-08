#!/usr/bin/env python3
"""Original AVERO low-profile instrumental score, keyed to section timing."""
from pathlib import Path
import argparse, json, math, wave
import numpy as np
SR=48000
CHORDS=[(45,52,59,64),(40,47,55,62),(41,48,53,57),(40,47,52,55),
        (45,52,57,64),(48,55,60,64),(43,50,55,62),(42,49,54,57)]
def hz(m):return 440*2**((m-69)/12)
def chapter(n,d,slot):
    t=np.arange(n,dtype=np.float32)/SR
    bed=np.zeros((n,2),dtype=np.float32)
    chord=CHORDS[(slot*3+slot//2)%len(CHORDS)]
    for j,key in enumerate(chord):
        f=hz(key)
        color=.65*np.sin(2*np.pi*f*t+.22*np.sin(2*np.pi*(.10+j*.013)*t))+.13*np.sin(2*np.pi*2*f*t+.5)+.07*np.sin(2*np.pi*3*f*t+.33*j)
        rate=.105+.027*j
        env=.65+.35*np.sin(2*np.pi*rate*t+j)
        pan=.18 if j==1 else (-.18 if j==2 else 0)
        bed[:,0]+=color*env*(.018*(1-pan))
        bed[:,1]+=color*env*(.018*(1+pan))
    beat=60/(71+slot%5)
    for k,start in enumerate(np.arange(.82,d-1.6,beat)):
        if (k+slot)%4 in (1,3) or ((k//4+slot)%6==4 and k%4==0):continue
        pos=round(start*SR); size=min(round(SR*1.65),n-pos)
        if size<1:continue
        x=np.arange(size,dtype=np.float32)/SR
        f=hz(chord[(k//4+slot)%len(chord)]+(12 if (k+slot)%5==0 else 0))
        note=(.55*np.sin(2*np.pi*f*x)+.22*np.sin(2*np.pi*2.013*f*x)+.08*np.sin(2*np.pi*3.97*f*x))
        note*=np.minimum(1,x*125)*np.exp(-5.4*x)*(.18 if k%4==0 else .10)
        pan=-.25 if k%2==0 else .25
        bed[pos:pos+size,0]+=note*(1-pan)
        bed[pos:pos+size,1]+=note*(1+pan)
    fade=np.minimum(1,t/1.1)*np.minimum(1,np.maximum(0,(d-t)/1.4))
    if slot in (7,12,16):fade*=np.minimum(1,np.maximum(0,(t-1.4)/.85))
    return bed*fade[:,None]
def main():
    p=argparse.ArgumentParser();p.add_argument("sections",type=Path);p.add_argument("out",type=Path);a=p.parse_args()
    data=json.loads(a.sections.read_text());a.out.parent.mkdir(parents=True,exist_ok=True)
    sections=[{"end":float(s["seconds_in"])+float(s["duration_seconds"])} for s in data["parts"]]
    sections[-1]["end"]=data["duration_seconds"]
    offset=0
    with wave.open(str(a.out),"wb") as w:
        w.setparams((2,2,SR,0,"NONE","not compressed"))
        for j,s in enumerate(sections):
            end=round(float(s["end"])*SR);n=end-offset;offset=end
            if n<=0:raise ValueError("Invalid section timing")
            tone=chapter(n,n/SR,j)
            w.writeframesraw((np.clip(tone,-.7,.7)*32767).astype("<i2").tobytes())
    assert abs(offset/SR-float(sections[-1]["end"]))<=1/SR
if __name__=="__main__":main()
