"""Generate candidate edit intervals from true recognized word starts, without approving footage."""
import json,re,math
from pathlib import Path
src=Path('films/mars-rover-ru-sync/narration/sections.json')
doc=json.loads(Path('approved/words.json').read_text())
s=json.loads(src.read_text())['sections']
a=doc['words']; w=lambda t: re.findall(r"[^\W_]+(?:'[^\W_]+)*",t.lower().replace("’","'").replace('ё','е'))
h={}; j=0
for chapter,section in enumerate(s,1):
 for sentence in re.split(r'(?<=[.!?…])\s+',section):
  ref=w(sentence)
  if not ref:continue
  assert [z['word'] for z in a[j:j+len(ref)]]==ref
  for i in range(j,min(j+4,j+len(ref))):
   if a[i]['start'] is not None:
    h[i]=dict(section=chapter,text=sentence.strip(),index=i,word=a[i]['word'],frame=round(a[i]['start']*30))
    break
  j+=len(ref)
assert j==len(a)
for shot in json.loads(Path('edit/approved-word-visual-beats.json').read_text())['anchors']:
 v=shot['anchor']; i=v['word_index']
 h.setdefault(i,dict(section=shot['section'],text='',index=i,word=v['word'],frame=v['frame']))['visual_anchor']=shot['action']
stable=[]
current=None
for i in sorted(h):
 n=h[i]
 if current is None or n['frame']-current['frame']>=120 or (n.get('visual_anchor') and n['frame']-current['frame']>=35):
  stable.append(n);current=n;n['narration']=[n['text']];n['embedded_beats']=[]
 else:
  if n['text']:current['narration'].append(n['text'])
  if n.get('visual_anchor'):current['embedded_beats'].append(n)
for n,o in zip(stable,stable[1:]+[dict(frame=math.ceil(doc['duration_seconds']*30))]):
 n['out']=o['frame']
 n['seconds']=(n['out']-n['frame'])/30
 n['asset_status']='not assigned'
Path('edit/unedited-timing-board.json').write_text(json.dumps(stable,ensure_ascii=False,indent=2))
print(f"{len(stable)} real timing-based candidate scenes; {sum(s['seconds'] for s in stable):.2f}s; no asset review asserted")
