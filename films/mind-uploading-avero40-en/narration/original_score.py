#!/usr/bin/env python3
"""Original underscoring for this episode. Render to the verified voice length."""
import argparse, math, wave
import numpy as np

def render(duration, rate=48000):
    beat=60/88
    bar=4*beat
    gains=(.135,.018,.056)
    # D dorian, with two departures and a return; pitches are MIDI.
    chords=[(50,57,60,64),(46,53,57,60),(53,60,64,69),(48,55,59,62),
            (50,57,60,65),(55,62,65,69),(46,53,57,62),(48,55,60,64),
            (50,57,60,64),(53,60,64,67),(46,53,57,60),(55,62,65,71),
            (50,57,62,65),(48,55,59,64),(46,53,57,60),(50,57,62,64)]
    lead=[(69,72,76,74),(69,65,72,69),(72,76,81,76),(71,67,74,71),
          (69,74,77,76),(74,77,81,77),(69,65,74,72),(67,72,76,74),
          (69,72,76,81),(76,79,84,81),(77,72,69,72),(74,77,83,81),
          (77,74,69,74),(76,71,67,72),(74,72,69,65),(69,74,76,74)]
    n=round(duration*rate)
    out=np.zeros((n,2),np.float32)
    def note(midi,seconds,length,pan,level,voice):
        st=round(rate*seconds)
        if st>=n: return
        k=min(n-st,round(rate*length))
        t=np.arange(k,dtype=np.float32)/rate
        f=440*2**((midi-69)/12)
        p=math.tau*f*t
        if voice==0:
            shape=(np.sin(p+.22*np.sin(2*p)*np.exp(-2.2*t))+.15*np.sin(2*p))*.83
            e=np.minimum(t/.013,1)*np.exp(-2.75*t)*np.clip((length-t)/.11,0,1)
        elif voice==1:
            shape=(np.sin(p)+.22*np.sin(2*p)+.075*np.sin(3*p))*.75
            e=np.clip(t/.42,0,1)*np.clip((length-t)/.73,0,1)
        else:
            shape=np.sin(p+.10*np.sin(2*p))
            e=np.minimum(t/.018,1)*np.exp(-3.3*t)*np.clip((length-t)/.16,0,1)
        sound=level*e*shape
        out[st:st+k,0]+=sound*math.cos((pan+1)*math.pi/4)
        out[st:st+k,1]+=sound*math.sin((pan+1)*math.pi/4)
    for b in range(math.ceil(duration/bar)):
        q=b%16
        scene=b//16%5
        chord=chords[q]
        ts=bar*b
        for j,m in enumerate(chord):
            note(m+12*(j==2),ts,max(.5,bar+.48),(-.58,-.2,.22,.58)[j],gains[1],1)
        note(chord[0]-12,ts+.02,1.7,-.05,gains[2],2)
        if q%4!=3:
            note(chord[1]-12,ts+2.55*beat,1.0,.07,gains[2]*.63,2)
        if scene!=3 or q%2==0:
            for j,off in enumerate((.5,1.25,2.25,3.55)):
                if (q+2*j+scene)%7==6: continue
                m=lead[q][(j+int(scene==1))%4] -12*int(scene==2 and j<2)
                amp=gains[0]*(.87 if scene==4 else 1)*(.78 if j==3 else 1)
                note(m,ts+off*beat,1.45,(-.29,.33,-.18,.24)[j],amp,0)
                note(m,ts+off*beat+.305,1.22,(.45,-.44,.36,-.31)[j],amp*.13,0)
    k=min(n//2,round(rate*2.7))
    if k:
        out[:k]*=np.linspace(0,1,k,dtype=np.float32)[:,None]
        out[-k:]*=np.linspace(1,0,k,dtype=np.float32)[:,None]
    return np.int16(np.clip(out,-.99,.99)*32767)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("voice")
    p.add_argument("output")
    a=p.parse_args()
    with wave.open(a.voice,"rb") as v:
        duration=v.getnframes()/v.getframerate()
    score=render(duration)
    with wave.open(a.output,"wb") as w:
        w.setparams((2,2,48000,0,"NONE","not compressed"))
        w.writeframes(score.astype("<i2").tobytes())
