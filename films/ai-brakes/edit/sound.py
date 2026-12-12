import array,json,math,random,wave
from pathlib import Path
w=json.loads(Path('words.json').read_text())
t={q['word'].lower().strip('.,!?'):q['start'] for q in w['words'] if q['start'] is not None}
rng=random.Random(44)
duration=float(__import__('sys').argv[1])
s=48000; buf=array.array('h'); wet=0.
tone=[55,82.4069,110,164.8138]
for i in range(math.ceil(duration*s)):
 x=i/s; env=min(1.,x/.6,max(0.,(duration-x)/.7)); wobble=.73+.27*math.sin(2*math.pi*.16*x)
 l=.014*sum(math.sin(2*math.pi*f*x+.07*math.sin(x*.48+j))/(1+j*.35) for j,f in enumerate(tone))
 for key in ('stop','pedal'):
  if key not in t: continue
  d=x-float(t[key])
  if 0<=d<.4:
   click=.052*math.exp(-38*d)*(math.sin(2*math.pi*164*d)+.22*rng.uniform(-1,1))
   l+=click
 buf.append(int(32767*env*wobble*l))
with wave.open('original-bed.wav','wb') as o:o.setparams((1,2,s,0,'NONE','not compressed'));o.writeframes(buf.tobytes())
