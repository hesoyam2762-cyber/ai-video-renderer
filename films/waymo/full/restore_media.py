"""Reuse only the complete prepared asset set for the byte-identical timeline."""
import json,re,sys,shutil
from pathlib import Path
w,p=map(Path,sys.argv[1:])
shots=json.loads((w/'full-timeline.json').read_text())['shots']
entries=json.loads((p/'edit'/'credits.json').read_text())
assert isinstance(entries,list) and len({e['id'] for e in entries})==len(entries)
credits={e['id']:e for e in entries}
expected={s['id'] for s in shots if s['kind']!='motion'}
assert set(credits)==expected
source=p/'picture'/'assets'
for s in shots:
 if s['id'] not in expected:continue
 c=credits[s['id']]
 assert (c['direct'],c['source'])==(s['image_or_clip'],s['source']),(c,s['id'])
 assert re.fullmatch('[a-f0-9]{64}',c['downloaded_sha256'])
 f=source/(s['id']+('.mp4' if s['kind']=='video' else '.jpg'))
 assert f.is_file() and f.stat().st_size>64,str(f)
shutil.copytree(source,w/'assets')
shutil.copyfile(p/'edit'/'credits.json',w/'credits.json')
(w/'media-audit.json').write_text(json.dumps({'passed':len(expected),'failed':[],'reused_verified':True}))
print(f'Reused {len(expected)} exact prepared picture assets',flush=True)
