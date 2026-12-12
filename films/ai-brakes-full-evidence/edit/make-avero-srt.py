"""Timed separate English captions for the actual Algenib voice, not an upload action."""
import argparse,functools,hashlib,json,re,unicodedata
from pathlib import Path
p=argparse.ArgumentParser()
for key in ('words','sections','cues','out'): p.add_argument(key,type=Path)
a=p.parse_args()
raw=a.sections.read_bytes(); m=json.loads(a.words.read_text()); cue=json.loads(a.cues.read_text())
assert m['match_ratio']>=.95 and hashlib.sha256(raw).hexdigest()==m['script_sha256']
assert cue['voice_sha256']==m['voice_sha256']
story='\n\n'.join(json.loads(raw)['sections'])
story=unicodedata.normalize("NFKC",story)
rx=re.compile(r"[^\W_]+(?:['’][^\W_]+)*",re.UNICODE)
tok=list(rx.finditer(story))
rows=m['words']
assert [t.group().lower().replace('’',"'") for t in tok]==[w['word'] for w in rows]
def tss(x):
 x=round(x*1000);h,x=divmod(x,3600000);n,x=divmod(x,60000);s,x=divmod(x,1000)
 return f'{h:02}:{n:02}:{s:02},{x:03}'
def extract(start,stop): return re.sub(r'\s+',' ',story[tok[start].start():tok[stop].start() if stop<len(tok) else len(story)]).strip()
def wrap(txt):
 if len(txt)<=42:return txt,0
 z=txt.split()
 opts=[]
 for i in range(1,len(z)):
  l,r=' '.join(z[:i]),' '.join(z[i:])
  if max(len(l),len(r))<=42:opts.append((abs(len(l)-len(r))+(12 if re.search(r'\b(?:of|the|to|a|an)$',l,re.I) else 0),l+'\n'+r))
 return (min(opts)[1],min(opts)[0]*.036) if opts else (None,0)
def span(i,j):
 r=[w for w in rows[i:j] if w['start'] is not None]
 return (r[0]['start'],r[-1]['end']) if r else None
groups=[]
breaks=[c['word_index'] for c in cue['chapters']]+[len(rows)]
for lo,hi in zip(breaks,breaks[1:]):
 # Minimize bad boundaries; use actual matched word timestamps at both sides.
 @functools.lru_cache(None)
 def opt(i):
  if i==hi:return (0,[])
  best=(1e6,[])
  for j in range(i+1,min(i+21,hi+1)):
   txt=extract(i,j)
   if len(txt)>84: break
   ft,rag=wrap(txt);s=span(i,j)
   if not ft or not s: continue
   age=max(.90,s[1]-s[0]+.10); cps=len(txt)/age
   if age>6.8:break
   weight=1.6+rag+max(0,cps-18)*.39+max(0,1.26-age)*3
   if not re.search(r'[.!?,:;][”’"]?$',txt):
    weight+=1.0 if len(txt)>32 else 2.45
    if re.search(r'\b(?:the|a|an|and|to|of|that|in|over|by|if|but)$',txt,re.I):weight+=1.1
   cost,t=opt(j)
   if cost+weight<best[0]:best=(cost+weight,[(i,j,s,ft)]+t)
  return best
 cost,seq=opt(lo)
 assert seq and seq[-1][1]==hi,(lo,hi)
 groups.extend(seq)
chunks=[]
for k,(i,j,s,txt) in enumerate(groups):
 start=max(0,s[0]); end=s[1]+.09
 if k+1<len(groups):
  nxt=groups[k+1][2][0]
  end=min(nxt-.034,max(end,min(start+1.10,nxt-.034)))
 end=min(m['duration_seconds'],end)
 assert end>start and (not chunks or chunks[-1][1]<start-.010),(k,start,end)
 chunks.append((start,end,txt))
a.out.write_text('\n\n'.join(f'{i}\n{tss(x)} --> {tss(y)}\n{txt}' for i,(x,y,txt) in enumerate(chunks,1))+'\n',encoding='utf-8')
print(len(chunks),'cues;',sum(y-x for x,y,_ in chunks),'captioned seconds; last',chunks[-1][:2])
print('max cps',max(len(t.replace('\n',' '))/(y-x) for x,y,t in chunks))
