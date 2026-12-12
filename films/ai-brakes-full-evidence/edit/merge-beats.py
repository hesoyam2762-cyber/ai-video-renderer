"""Consolidate exact timing, never intuited durations; structural, not editorial QA."""
import json,re,sys
from pathlib import Path
w,c,a,b,d=[json.loads(Path(p).read_text()) for p in sys.argv[1:6]]
out=Path(sys.argv[6])
assert all(z['voice_sha256']==w['voice_sha256'] for z in [c,a,b,d])
n=c['frame_count']; h=[x for f in (a,b,d) for x in f['shots']]
assert len(h)==119 and h[0]['start_frame']==900 and h[-1]['end_frame_exclusive']==n
assert all(x['start_frame']<x['end_frame_exclusive'] for x in h)
assert all(x['end_frame_exclusive']==y['start_frame'] for x,y in zip(h,h[1:]))
assert len({x['id'] for x in h})==len(h)
for x in h:
 i=x.get('matched_word_index',x['word_index'])
 assert abs(w['words'][i]['start']*30-x['start_frame'])<=.51, x
ranges=[]
for i in range(20):
 f0=n*i//20; f1=n*(i+1)//20
 ranges.append({'index':i+1,'start_frame':f0,'end_frame_exclusive':f1})
data={'status':'Actual timing verified; creative scene coverage, licensed-clip ledger and final sound/picture QA not complete','fps':30,'width':1920,'height':1080,'frame_count':n,'voice_sha256':w['voice_sha256'],'scene_count_body':len(h),'scenes':[{'id':'approved_intro_locked','start_frame':0,'end_frame_exclusive':900,'motion':'exact approved original'}]+h,'render_ranges':ranges}
out.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
print(f"{len(h)} body timing anchors, plus untouched 900-frame intro, total {n} frames.")
