from pathlib import Path
import math,json,subprocess as sp,hashlib,tarfile,sys,os
from concurrent.futures import ThreadPoolExecutor
P=Path('.');A=json.loads((P/'timeline-editable.json').read_text());L=json.loads((P/'live-placement.json').read_text());S=json.loads((P/'stills-placement.json').read_text())
N=A['frames']; B=[0,1768,3625,5285,7019,8889]
# Partition separately by narrative blocks to preserve keyframes for delivery.
# Give motion footage more weight than held vector/photo plates.
def plan():
 rows=A['rows']; weights=[0.0]*N
 for r in rows:
  d={'V':2.65,'P':1.26,'G':1.75}[r['primary']]
  for f in range(r['start'],r['end']):weights[f]=d
 for e in json.loads(Path('fx-7A.json').read_text())['effects']:
  for f in range(e['a'],e['b']+1):weights[f]+=1.45
 weights2=[sum(weights[a:b]) for a,b in zip(B,B[1:])]
 counts=[4,4,4,4,4]
 for j,t in enumerate(weights2):
  pass
 out=[]
 for index, (a,b) in enumerate(zip(B,B[1:])):
  n=counts[index];target=weights2[index]/n; borders=[a]
  running=0; taken=1
  for f in range(a,b):
   running+=weights[f]
   if running>=taken*target and taken<n and f+1>a:
    borders.append(f+1);taken+=1
  borders.append(b)
  for s,e in zip(borders,borders[1:]):
   out.append({'id':f'{len(out)+1:02}','a':s,'b':e,'chapter':index+1,'cost':round(sum(weights[s:e]),1)})
 assert len(out)==20 and all(x['b']==y['a'] for x,y in zip(out,out[1:]))
 return out
ranges=plan()
Path('render-ranges.json').write_text(json.dumps(ranges,indent=2))
if sys.argv[1]=='matrix':
 print(json.dumps({'shard':[r['id'] for r in ranges]}));sys.exit()
dir=Path('prepared');dir.mkdir(exist_ok=True)
clips=L['clips']; used={x['source'] for x in clips}
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def get_files(items):
 def get(t):
  k,src,dest=t
  if dest.exists() and sha(dest)==src['sha256']:return
  dest.parent.mkdir(parents=True,exist_ok=True)
  sp.run(['curl','-A','Mozilla/5.0 Avero editorial video','--retry','3','--retry-delay','2','--max-time','90','-fLsS',src['download'],'-o',str(dest)],check=True)
  if sha(dest)!=src['sha256']:raise ValueError(f'Origin bytes changed for {k}: {sha(dest)}')
 with ThreadPoolExecutor(max_workers=5) as pool:list(pool.map(get,items))
get_files([(k,L['sources'][k],dir/(k+'-original.mp4')) for k in sorted(used)])
get_files([(k,x,Path(x['path'])) for k,x in S['sources'].items() if 'download'in x])
def prep_key(k):
 x=L['sources'][k]; c=[it for it in clips if it['source']==k]
 a=max(0,min(i['in_sec'] for i in c)-.38); b=min(float(x['duration']),max(i['in_sec']+(i['end']-i['start'])/30*i['rate'] for i in c)+.38)
 ori=dir/(k+'-original.mp4')
 dest=dir/(k+'.mkv')
 sp.run(['ffmpeg','-hide_banner','-v','error','-y','-threads','2','-ss',str(a),'-i',str(ori),'-an','-t',str(b-a),'-vf','fps=30,scale=w=min(1920\\,iw):h=min(1080\\,ih):force_original_aspect_ratio=decrease:force_divisible_by=2','-c:v','ffv1','-level','3','-threads','2','-pix_fmt','yuv420p',str(dest)],check=True)
 return k,{'origin':a,'out':b,'path':str(dest),'sha256':sha(dest)}
with ThreadPoolExecutor(max_workers=3) as pool:index=dict(pool.map(prep_key,sorted(used)))
Path('prepared/index.json').write_text(json.dumps(index,indent=2))
# Native sanity check on both source types, vector shapes and exact installed font.
sp.run([sys.executable,'native-render.py','smoke'],check=True)
if sys.argv[1]=='preflight':sys.exit()
dir=Path('packages');dir.mkdir(exist_ok=True)
for r in ranges:
 a,b=r['a'],r['b']
 # Current-cut overlap for the object transition requires preceding box even if range starts on the cut.
 vset={c['source'] for c in clips if c['end']>a and c['start']<b}
 if a<1783 and b>1754:vset.add('7855145')
 pset={S['sources'][l['asset']]['path'] for s in S['clips'] if s['end']>a and s['start']<b for l in s['layers']}
 with tarfile.open(dir/f"part-{r['id']}.tar",'w') as t:
  for k in sorted(vset):t.add(index[k]['path'])
  for p in sorted(pset):t.add(p)
  for p in ('prepared/index.json','render-ranges.json'):t.add(p)
