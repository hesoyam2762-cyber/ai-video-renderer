import array, math, wave, random, json,sys
from pathlib import Path
p=Path(sys.argv[1]); t=json.loads((p/'timeline.json').read_text());sr=24000;N=t['frames']*800
waves=(55,82.407,110,146.83,65.41,98)
r=random.Random(606);state=0;beat=0
events=[j for j in t['shots'][1:] if j['mode'] in ['gates','toggle','quote','rotor','timer','beacon']]
A=[(x['frame']+.29*x['frames'])/30 for x in events];A.append(1e9)
buf=array.array('h')
with wave.open(str(p/'bed.wav'),'wb') as f:
 f.setparams((2,2,sr,0,'NONE','not compressed'))
 for i in range(N):
  x=i/sr
  if i%4==0:state=.98*state+.02*r.uniform(-1,1)
  e=x-A[beat]
  if e>.44:beat+=1;e=x-A[beat]
  tone=.0025*math.sin(math.tau*float(waves[0])*x)+.0035*math.sin(math.tau*float(waves[1])*x+.14*math.sin(.4*x))+.0020*math.sin(math.tau*float(waves[2])*x)+.0059*state
  stay=min(1.,max(0.,x-29.4)/.55,(N-i)/sr/.9)
  fx=.018*min(1,e*200)*math.exp(-21*e)*math.sin(math.tau*143*e) if 0<e<.36 else 0
  side=.0007*stay*math.sin(math.tau*float(waves[3])*x)
  v=(tone*stay+fx)*32767
  buf.extend((round(v+32767*side),round(v-32767*side)))
  if len(buf)>=48000:f.writeframesraw(buf.tobytes());buf=array.array('h')
 f.writeframesraw(buf.tobytes())
