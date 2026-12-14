"""Combine separately authored motion with reviewed dominant live/still plates."""
import json
from pathlib import Path
r=Path(__file__).parent
base=json.loads((r/'devices-picture-contract.json').read_text())
a=base['assets'];stock=json.loads((r/'vetted-motion-candidates.json').read_text())
known={}
for k,v in stock.items():
    if v['license']!='Pexels License' or not v['sha256']:continue
    known[k]=dict(direct=v['source_url'],ext='mp4',license='Pexels License',artist=v.get('credit'),source_sha256=v['sha256'],geometry={'streams':[v['video']], 'format':{'duration':v['duration']}})
for path in ('txr-public-source-lock.json','devices-public-source-lock.json','hybrid-public-source-lock.json'):
    known.update(json.loads((r/path).read_text()))
treat=json.loads((r/'hybrid-plan.json').read_text())['treatments']
for row in base['scenes']:
 k=row['asset']
 if k not in treat:continue
 assert row['kind']=='graphics',row
 mode,src,sec,anchor,treatment,qualifier=treat[k]
 q=known[src]
 assert q['source_sha256'] and q['license']
 if mode=='live':
  assert q['ext']=='mp4' and sec+(row['stop']-row['start'])/30<=float(q['geometry']['format']['duration']),row
 else: assert q['ext'] in ('jpg','png')
 row.update(kind='hybrid_'+mode,transfer=src,source_start=sec,anchor=anchor,treatment=treatment,display=qualifier)
 a[src]=q
base['status']='Dominant primary host visuals plus timed overlay; candidate, not passed until actual crop, proportion and action review.'
(r/'devices-hybrid-contract.json').write_text(json.dumps(base,ensure_ascii=False,indent=2)+'\n')
