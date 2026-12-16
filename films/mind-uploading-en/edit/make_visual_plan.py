import re, json,math,unicodedata
from pathlib import Path
from collections import Counter
import bisect
W=Path(".")
TOKEN=re.compile(r"[^\W_]+(?:'[^\W_]+)*",re.UNICODE)
w=json.load((W/"audio/words.json").open())
words=w['words']
lines=[p.strip() for p in (W/"locked-narration.txt").read_text().splitlines() if p.strip()]
brief={}
for p in (W/"visual-beats.tsv").read_text().splitlines():
 n,s=p.split("\t",1)
 steps=re.split(r"\s*\|(?=[VPGD]\|)",s)
 brief[int(n)]=[a.split("|",1) for a in steps]
assert len(lines)==len(brief)==71
def frame(sec):return round(sec*30)
def sec(n):return round(n/30,4)
def first_matched(a,b):
 return next(i for i in range(a,b) if words[i]['start'] is not None)
def key_text(i):
 return ' '.join(x['word'] for x in words[i:i+7])
bounds=[];j=0; punct=set(); low=set()
for k,line in enumerate(lines,1):
 s=unicodedata.normalize("NFKC",line).lower().replace("’","'")
 tok=list(TOKEN.finditer(s)); L=len(tok)
 assert [v['word'] for v in words[j:j+L]]==[m.group() for m in tok],k
 for n,m in enumerate(tok[1:],1):
  gap=s[tok[n-1].end():m.start()]
  if re.search(r'[?!.;]',gap):punct.add(j+n)
  elif ',' in gap or ':' in gap:low.add(j+n)
  elif m.group() in ('then','because','instead','but','when','while','and','so'):low.add(j+n)
 bounds.append((j,j+L,first_matched(j,j+L)))
 j+=L
assert j==len(words)
N=round(w['duration_seconds']*30)
limits=[0]+[frame(words[x[2]]['start']) for x in bounds[1:]]+[N]
out=[];counts=Counter()
forced_by_line=json.load(open('anchors-by-line.json'))
for n,(i,j,anchor) in enumerate(bounds,1):
 a,b=limits[n-1:n+1]
 steps=brief[n];K=len(steps)
 poss=[(a,anchor,0)]
 for i0 in range(anchor+1,j):
  t=words[i0]['start']
  if t is None:continue
  f=frame(t)
  if a+18<=f<b-18:
   poss.append((f,i0,0 if i0 in punct else .31 if i0 in low else 1.0))
 poss.append((b,j,0))
 forced={}
 for slot,needle in forced_by_line.get(str(n),{}).items():
  z=TOKEN.findall(needle.lower())
  hits=[idx for idx in range(i,j-len(z)+1) if [v['word'] for v in words[idx:idx+len(z)]]==z]
  assert len(hits)==1,(n,needle,hits)
  idx=first_matched(hits[0],min(j,hits[0]+len(z)+3))
  f=frame(words[idx]['start'])
  hits=[k for k,p in enumerate(poss) if p[1]==idx and p[0]==f]
  assert len(hits)==1,(n,needle,f,hits)
  forced[int(slot)]=hits[0]
 ts=[p[0] for p in poss]
 def plan(strict=True):
  P={(0,0):(0,[])}
  target=(b-a)/K
  for y in range(K):
   kind,desc=steps[y]
   for hi in range(1,len(ts)):
    if (y==K-1)!=(hi==len(ts)-1):continue
    if y+1 in forced and hi!=forced[y+1]:continue
    for lo in range(hi):
     prior=P.get((y,lo))
     if prior is None:continue
     dur=ts[hi]-ts[lo]
     if dur<min(42,(b-a)//max(1,K*2)):continue
     if strict and kind=="V" and dur>300:continue
     transition_bias=(ts[hi]-(a+(y+1)*target))**2/900 if hi<len(ts)-1 else 0
     cost=prior[0]+(dur-target)**2/1600+transition_bias*.27+poss[hi][2]*.74
     if (y+1,hi) not in P or cost<P[y+1,hi][0]:
      P[y+1,hi]=(cost,prior[1]+[hi])
  return P.get((K,len(ts)-1))
 solution=plan(True) or plan(False)
 assert solution,(n,K,b-a)
 for k,(lo,hi) in enumerate(zip([0]+solution[1][:-1],solution[1])):
  ff,wi,_=poss[lo];zz=poss[hi][0]; kind,desc=steps[k]
  cutlimit=poss[hi][1]
  candid=[i0 for i0 in range(wi+1,cutlimit) if words[i0]['start'] is not None and ff+32<frame(words[i0]['start'])<zz-22]
  goal=(ff+zz)//2
  then=None
  if zz-ff>=145 and candid:
   fk=min(candid,key=lambda u:abs(frame(words[u]['start'])-goal)*(.86 if u in punct or u in low else 1))
   then={'at_second':sec(frame(words[fk]['start'])),'word':words[fk]['word'],'index':fk,'action':'Advance attention to the second visible detail or next meaningful movement within this shot; use the stated editorial action, not decorative motion.'}
  typ='P' if kind=='D' else kind
  counts[typ]+=zz-ff
  out.append(dict(id=f'b{len(out)+1:03}',line=n,start_frame=ff,end_frame=zz,start_seconds=sec(ff),end_seconds=sec(zz),duration_seconds=sec(zz-ff),kind=typ,document_insert=kind=='D',spoken=' '.join(x['word'] for x in words[wi:cutlimit]),anchor={'frame':ff,'word_index':wi,'word':words[wi]['word'],'cue':key_text(wi)},secondary=then,visual_and_source=desc.strip(),planned_overlays=[],boundary='Cut or form-match into the next named image without changing narration timing.'))
assert sum(counts.values())==N
assert [x['start_frame'] for x in out]==[0]+[x['end_frame'] for x in out[:-1]]
assert out[0]['kind']=='V'
ratio={k:round(v/N*100,3) for k,v in counts.items()}
docs=[q['start_seconds'] for q in out if q['document_insert']]
assert all(sum(t<=u<t+600 for u in docs)<=4 for t in docs),docs
long=[(x['id'],x['line'],x['duration_seconds']) for x in out if x['kind']=='V' and x['duration_seconds']>10]
print(len(out),N,ratio,"docs",docs,"long video",long)
for q in out[:14]:print(q['id'],q['line'],q['kind'],q['start_seconds'],q['spoken'][:89],q['visual_and_source'][:68])
Path('timeline-draft.json').write_text(json.dumps({'title':'Can You Upload Your Mind?','fps':30,'frame_count':N,'voice_seconds':w['duration_seconds'],'voice_sha256':w['voice_sha256'],'ratio_percent':ratio,'plan_stage':'Step 2, editorial timings only, no clips chosen','shots':out},indent=2))
