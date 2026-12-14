import json, math, sys, importlib.util
from pathlib import Path
root=Path(__file__).resolve().parent
loc=root.parent/'narration'/'align_checked.py'
sp=importlib.util.spec_from_file_location('aw',loc);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
assert len(sys.argv)==3
payload=json.loads(Path(sys.argv[1]).read_text())
align=json.loads(Path(sys.argv[2]).read_text())
assert align['match_ratio']>=.95
parts=[p.strip() for s in payload['sections'] for p in s.split('\n\n') if p.strip()]
aw=align['words']; ix=0; marks=[]
for p in parts:
 w=m.words(p)
 assert [x['word'] for x in aw[ix:ix+len(w)]]==w,(ix,p[:70])
 a=[x for x in aw[ix:ix+len(w)] if x['start'] is not None]
 assert len(a)>=min(2,len(w)),p
 left=math.floor(a[0]['start']*30); right=math.ceil(a[-1]['end']*30)
 marks.append(dict(index=len(marks)+1,first_word_frame=left,last_word_end_frame=right,words=len(w),exact_anchor=p.split()[:9],input=p))
 ix+=len(w)
assert ix==len(aw)
assert all(x['first_word_frame']<y['first_word_frame'] for x,y in zip(marks,marks[1:]))
out=Path('map');out.mkdir(exist_ok=True)
plan=dict(frame_rate=30,frames=math.ceil(align['duration_seconds']*30),voice_sha256=align['voice_sha256'],paragraphs=marks)
(out/'actual-word-anchors.json').write_text(json.dumps(plan,indent=2,ensure_ascii=False)+'\n')
for o in marks:print(o['index'],o['first_word_frame'],o['last_word_end_frame'],' '.join(o['exact_anchor']))
