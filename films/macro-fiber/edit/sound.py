"""Generate a restrained original bed and two optical accents from aligned time."""
from pathlib import Path
import math,json,struct,wave
q=json.loads(Path('words.json').read_text())
hits=[next(w['start'] for w in q['words'] if w['word']==a and w['start'] is not None) for a in ('wrapped','leak')]
n=48000;data=bytearray()
for i in range(30*n):
 t=i/n
 fade=min(1.,t/.6,(30-t)/1.4)
 y=(.021*math.sin(2*math.pi*49*t)+.010*math.sin(2*math.pi*73.42*t)+.004*math.sin(2*math.pi*147*t))*fade*(.72+.28*math.sin(2*math.pi*.2*t))
 for z,p in zip(hits,(340,590)):
  d=t-z
  if 0<=d<.30:y+=.027*math.sin(2*math.pi*(p*d-65*d*d))*math.exp(-13*d)*min(1,d/.014)
 data.extend(struct.pack('<h',round(y*32767)))
with wave.open('original-bed.wav','wb') as f:f.setparams((1,2,n,0,'NONE','not compressed'));f.writeframes(data)
