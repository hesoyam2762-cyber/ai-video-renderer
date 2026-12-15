"""Plan exactly twenty disjoint patch ranges; all unaffected pixels are preserved."""
from pathlib import Path
import json
p=Path(__file__).parent
manifest=json.loads((p/'texas-ring-picture-contract.json').read_text())
origin=json.loads((p/'texas-ring-ranges.json').read_text())['include']
affected={'txr-05','txr-06','txr-07','txr-12','txr-18','txr-20','txr-25','txr-27','txr-32','txr-35','txr-38'}
items=[]
for s in manifest['scenes']:
 if s['id'] not in affected:continue
 for r in origin:
  a=max(s['start'],r['first']);b=min(s['stop']-1,r['last'])
  if a<=b:items.append(dict(scene=s['id'],bundle=r['i'],first=a,last=b,kind=s['kind']))
def cost(v):return (v['last']-v['first']+1)*(6 if v['kind']=='graphics' else 1)
assert len(items)<=20
while len(items)<20:
 j=max(range(len(items)),key=lambda i:cost(items[i]))
 s=items[j];m=(s['first']+s['last'])//2
 assert m<s['last']
 items[j:j+1]=[dict(s,last=m),dict(s,first=m+1)]
assert len(items)==20
for i,r in enumerate(items):r['i']=i
for s in manifest['scenes']:
 if s['id'] in affected:
  got=[f for r in items if r['scene']==s['id'] for f in range(r['first'],r['last']+1)]
  assert got==list(range(s['start'],s['stop']))
(p/'texas-patch-ranges.json').write_text(json.dumps({'include':items},separators=(',',':'))+'\n')
