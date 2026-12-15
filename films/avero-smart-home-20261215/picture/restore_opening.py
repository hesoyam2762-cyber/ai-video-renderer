"""Restore a range from a prior run without rerendering its valid frames."""
import hashlib
import json
import os
from pathlib import Path
import subprocess as sp
import sys
import tempfile

run,idx,first,last,dest=sys.argv[1:]
assert run.isdigit() and idx.isdigit()
a,b=int(first),int(last)
out=Path(dest);out.mkdir(parents=True,exist_ok=True)
repo=os.environ['GITHUB_REPOSITORY']
prefix=os.environ.get('AVERO_FRAME_ARTIFACT_PREFIX','opener-frames-')
assert prefix in {'opener-frames-','opening-patch-frames-','tv-body-frames-','texas-ring-frames-'}
arts=json.loads(sp.check_output(['gh','api',f'repos/{repo}/actions/runs/{run}/artifacts?per_page=100']))
verified=set()
for art in sorted(arts['artifacts'], key=lambda x:x['name'],reverse=True):
    if art['expired'] or not art['name'].startswith(f'{prefix}{idx}-period-'): continue
    with tempfile.TemporaryDirectory() as td:
        d=Path(td)
        sp.run(['gh','run','download','-R',repo,run,'-n',art['name'],'-D',td],check=True)
        m=json.loads((d/'checkpoint.json').read_text())
        if int(m['first'])!=a or int(m['last'])!=b: raise ValueError('Refusing to mix different frame ranges')
        for n,h in m['sha256'].items():
            f=int(n[1:7]); assert a<=f<=b and n==f'f{f:06}.png',n
            p=d/n
            assert hashlib.file_digest(p.open('rb'),'sha256').hexdigest()==h,n
            q=out/n
            if q.exists():
                if f not in verified and hashlib.file_digest(q.open('rb'),'sha256').hexdigest()==h:verified.add(f)
                continue
            q.write_bytes(p.read_bytes());verified.add(f)
        print(art['name'],len(m['sha256']))
        # Checkpoints for the running range are cumulative. All loaded bytes
        # were verified above; skip older downloads only when coverage is complete.
        if len(verified)==b-a+1:
            break
