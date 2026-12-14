"""One original continuous score, plus explicit frame-based practical cue stem."""
import hashlib
import json
import math
import sys
import wave
from pathlib import Path
import numpy as np

RATE=32000;FPS=30
manifest=Path(__file__).with_name('opening-sound-cues.json')
cfg=json.loads(manifest.read_text())
voice=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
assert hashlib.file_digest(voice.open('rb'),'sha256').hexdigest()==cfg['voice_sha256']
with wave.open(str(voice)) as w: duration=w.getnframes()/w.getframerate()
seed=np.random.default_rng(20261215)
events=list(cfg['cues'])
# Body events are optional until independently matched to actual approved frames.
# A supplied cue list is a private local review artifact, not narration or public delivery.
if len(sys.argv)>3:
    v=json.loads(Path(sys.argv[3]).read_text())
    assert v['voice_sha256']==cfg['voice_sha256'] and v.get('status')=='observed_picture'
    assert len(v['picture_sha256'])==64 and v['picture_sha256'].isalnum()
    assert v['events'] and all(3219<=e[0]<23095 for e in v['events'])
    events+=v['events']
score=np.zeros((round(duration*RATE),2),dtype=np.float32)
sfx=np.zeros_like(score)
def add(target,start,x,pan,gain):
    n=round(start*RATE)
    length=min(len(x),len(target)-n)
    if length<=0:return
    angles=(pan+1)*math.pi/4
    x=x[:length]*gain
    target[n:n+length,0]+=x*math.cos(angles)
    target[n:n+length,1]+=x*math.sin(angles)
def time(d): return np.arange(round(d*RATE),dtype=np.float32)/RATE
def envelope(t,up,down):
    return np.minimum(1,t/up)*np.exp(-t/down)
def osc(t,f,phase=0): return np.sin(2*np.pi*f*t+phase)
def hz(midi):return 440*2**((midi-69)/12)
# 76 BPM, 4-beat bars, chord changes every four bars; stems run continuously.
# A dry muted felt motif under voice, breathy low sustained 7th, slower harmony, not a click loop.
beat=60/76;bar=beat*4
changes=[(45,52,55,59),(41,48,53,57),(48,55,60,64),(43,50,53,57),(45,52,55,60),(38,45,48,53)]
for block in range(math.ceil(duration/(bar*4))):
    chord=changes[block%len(changes)]
    begin=block*bar*4
    t=time(bar*4+2.0)
    bloom=np.minimum(1,t/2.75)*np.minimum(1,(t[-1]-t)/2.35)
    for i,n in enumerate(chord):
        f=hz(n)
        pad=(osc(t,f+.16*i)*.7+osc(t,f-.11)*.3+osc(t,2*f)*.14)*bloom*(.89+.10*osc(t,.114+i*.067))
        add(score,begin,pad,-.34+i*.19,[.026,.018,.014,.011][i])
    # Deliberately different off-beat gestures; scene cuts should not reset the metronome.
    for i,j in enumerate([.5,2.25,4.0,6.5,8.5,10.75,13.25,14.75]):
        z=time(1.65);h=hz(chord[(i+block)%4]+12)
        bell=(osc(z,h)+.23*osc(z,h*2.013)+.15*osc(z,h*3.017))*envelope(z,.025,.235)
        add(score,begin+j*beat,bell,-.18 if i%2 else .2,.010+(i%3)*.002)
        add(score,begin+j*beat+.165,bell,.24 if i%2 else -.2,.0033)
    for i in [0,5.5,9.25,13.0]:
        z=time(.48);low=osc(z,hz(chord[0]-12))*envelope(z,.061,.14)
        add(score,begin+i*beat,low,0,.022)

for frame,kind,gain,pan,note in events:
    assert note
    t=time({'impact':.48,'click':.19,'glass':.73,'fly':.45,'reverse':.65,'rustle':.40,'decay':.81}[kind])
    rnd=seed.normal(0,1,len(t)).astype('float32')
    fine=np.diff(rnd,prepend=0)*.20
    if kind=='impact': x=np.sin(2*np.pi*(82*t-48*t*t))*envelope(t,.012,.095)+rnd*.09*envelope(t,.007,.055)
    if kind=='click': x=(.62*osc(t,1145)+.19*osc(t,2330)+fine)*envelope(t,.002,.025)
    if kind=='glass': x=(osc(t,860)+osc(t,1384)*.50+osc(t,2380)*.19)*envelope(t,.005,.14)
    if kind=='fly': x=fine*np.sin(np.pi*t/t[-1])**3*.9+osc(t,135)*np.sin(np.pi*t/t[-1])**4*.11
    if kind=='reverse': x=(fine*.55+osc(t,144)*.13)*((t/t[-1])**2)*np.minimum(1,(t[-1]-t)/.036)
    if kind=='rustle': x=(fine*.64+rnd*.13)*np.sin(np.pi*t/t[-1])**2
    if kind=='decay': x=(osc(t,216)*.34+osc(t,398)*.24+fine*.17)*envelope(t,.047,.18)
    onset=frame/FPS-(.65 if kind=='reverse' else 0)
    add(sfx,max(0,onset),x,pan,gain)
    if kind in {'glass','decay'}:add(sfx,onset+.085,x,-pan,gain*.21)

def write(name,data):
    if np.max(np.abs(data))>=.95:raise ValueError(f'Stem clip: {name}')
    with wave.open(str(out/name),'wb') as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(RATE)
        for start in range(0,len(data),RATE*8):
            w.writeframes((data[start:start+RATE*8]*32767).astype('<i2').tobytes())
fade=int(RATE*1.7)
score[:fade]*=np.linspace(.28,1,fade,dtype=np.float32)[:,None]
score[-fade:]*=np.linspace(1,0,fade,dtype=np.float32)[:,None]
write('original-continuous-score.wav',score);write('opening-effects-cue-stem.wav',sfx)
print(f'wrote two original stems, {duration:.3f}s each, {len(events)} cue events')
