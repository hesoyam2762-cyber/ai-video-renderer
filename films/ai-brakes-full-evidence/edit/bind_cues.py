import argparse,hashlib,json,math,sys
from pathlib import Path
from align_avero_narration import words
p=argparse.ArgumentParser()
p.add_argument('map',type=Path);p.add_argument('wav',type=Path);p.add_argument('sections',type=Path)
p.add_argument('contract',type=Path);p.add_argument('output',type=Path)
a=p.parse_args()
load=lambda f:json.loads(f.read_text())
w=load(a.map);c=load(a.contract);sec=load(a.sections)['sections']
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert w['voice_sha256']==sha(a.wav) and w['script_sha256']==sha(a.sections)
assert w['match_ratio']>=.95
narration='\n\n'.join(sec);v=words(narration)
assert [x['word'] for x in w['words']]==v
head=0;ss=[]
for k,(name, phrase, kind,motive) in enumerate(c):
 seq=words(phrase)
 ids=[i for i in range(head,len(v)-len(seq)+1) if v[i:i+len(seq)]==seq]
 assert ids,(phrase,'not found')
 idx=ids[0];head=idx+len(seq)
 candidates=[(i,w['words'][i]['start']) for i in range(idx,min(len(v),idx+len(seq))) if w['words'][i]['start'] is not None]
 assert candidates,(name,'no actual timestamps')
 pos,t=candidates[0]
 if k==0:start=0
 elif k==1:start=900;assert abs(t-30)<=.6,(t,'first body cue not on opening boundary')
 else:start=round(t*30)
 ss.append(dict(id=k,name=name,kind=kind,motive=motive,word=phrase,word_index=idx,matched_word_index=pos,source_onset=t,start_frame=start))
total=math.ceil(w['duration_seconds']*30)
for k,row in enumerate(ss):
 end=ss[k+1]['start_frame'] if k+1<len(ss) else total
 assert end>row['start_frame']
 row['end_frame_exclusive']=end
 row['duration_seconds']=(end-row['start_frame'])/30
 row['editor_review_density']=not 15<=row['duration_seconds']<=55
a.output.write_text(json.dumps(dict(width=1920,height=1080,fps=30,frame_count=total,voice_sha256=w['voice_sha256'],chapters=ss),indent=2,ensure_ascii=False)+'\n')
print(f'{len(ss)} story anchors | {total} frames | {sum(r["editor_review_density"] for r in ss)} pacing flags')
