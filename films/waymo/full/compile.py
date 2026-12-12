"""Compile selected six independently directed chapters against the locked words."""
from pathlib import Path
import math,json,csv,sys,re
D=Path(sys.argv[1]); here=Path(__file__).parent
d=json.loads((D/'words.json').read_text()); words=d['words']; N=math.ceil(d['duration_seconds']*30)
# Cut points are indexes into audio's exact narration, not extrapolated paragraph lengths.
cuts=[759,4283,8633,12222,15960,19454,N]
opening=json.loads((D/'opening-timeline.json').read_text())
assert opening['frame_count']==759
rows=[]
def read(path):return json.loads(path.read_text())
for chapter in range(1,7):
 part=read(here/'shots'/f'ch{chapter}.json')
 assert isinstance(part,list) and len(part)>9,(chapter,len(part))
 for i,x in enumerate(part):
  x['start']=float(x['start']); x['lo']=round(x['start']*30)
  x['end']=round(float(part[i+1]['start'])*30) if i+1<len(part) else cuts[chapter]
  x['chapter']=chapter;x['id']=f'{chapter:02d}-{i+1:02d}'
  assert x['end']>x['lo'] and 45<=x['end']-x['lo']<=420,(x['id'],x)
  assert x['kind'] in {'video','still','motion'} and x.get('visual') and x.get('caption'),x
  if x['kind']!='motion': assert str(x.get('image_or_clip','')).startswith('https://') and x.get('source'),x
  cue=x.get('cue_time')
  if cue is None and x['kind']=='motion':
   embedded=[float(m) for m in re.findall(r'(?<![\d.])([1-9]\d{1,2}\.\d{2})(?![\d.])',x['visual'])]
   cue=next((v for v in embedded if x['lo']+2<=30*v<x['end']-10),None)
  # Snap documented event anchors to the existing measured word timestamps.
  if cue is not None:
   near=[z['start'] for z in words if z['start'] is not None and x['lo']<=z['start']*30<x['end']]
   cue=min(near,key=lambda v:abs(v-float(cue))) if near else None
  if cue is None:
   m=x.get('cue_word')
   hits=[v for v in words if v['start'] is not None and x['lo']+8<=v['start']*30<x['end']-8 and (not m or v['word'].casefold()==str(m).casefold())]
   if not hits: hits=[v for v in words if v['start'] is not None and x['lo']<v['start']*30<x['end']]
   assert hits,x
   cue=hits[min(2,len(hits)-1)]['start']
  x['cue_frame']=int(float(cue)*30+.5)
  assert x['lo']<=x['cue_frame']<x['end'],x
  if i==0:assert x['lo']==cuts[chapter-1],(chapter,x['lo'],cuts[chapter-1])
  rows.append(x)
bs=opening['shots']+rows
assert all(a['end']==b['lo'] for a,b in zip(bs,bs[1:]))
r={k:round(sum(x['end']-x['lo'] for x in bs if x['kind']==k)/N*100,3) for k in ('video','still','motion')}
assert r['video']>=35 and all(abs(r[k]-v)<4 for k,v in zip(r,(40,30,30))),r
(D/'full-timeline.json').write_text(json.dumps({'frame_count':N,'opening_frames':759,'chapter_cuts':cuts,'shots':rows,'proportions':r,'voice_sha256':d['voice_sha256']},ensure_ascii=False,indent=2))
with (D/'edit-second-map.csv').open('w',newline='') as f:
 st=csv.writer(f);st.writerow(('sec','first_frame','spoken','before_and_after','graphic_or_cut','audio_and_transition'))
 for n in range(0,N,30):
  x=next(s for s in bs if s['lo']<=n<s['end'])
  txt=' '.join(z['word'] for z in words if z['start'] is not None and n<=z['start']*30<n+30)
  st.writerow((n/30,n,txt,x.get('visual',x.get('action')),json.dumps({k:x.get(k) for k in ('lo','end','cue_frame','kind','family')},ensure_ascii=False),'Locked Algenib voice; continuous original score; '+x.get('transition','use adjacent visual anchor; native timing')))
print(f'{N} frames, {len(rows)} body shots; ratios {r}',flush=True)
