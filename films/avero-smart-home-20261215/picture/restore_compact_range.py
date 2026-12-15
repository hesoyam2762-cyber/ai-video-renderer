"""Private-data-free retrieval of the latest verified picture checkpoint."""
import json,os,subprocess as sp,sys,tempfile
from pathlib import Path
run,idx,first,last,dest=sys.argv[1:]
assert run.isdigit() and idx.isdigit()
path=Path(dest).resolve();path.mkdir(parents=True,exist_ok=True)
prefix=os.environ['AVERO_FRAME_ARTIFACT_PREFIX']
assert prefix in {'devices-frames-','finale-frames-','texas-patch-frames-'}
repo=os.environ['GITHUB_REPOSITORY']
all_=json.loads(sp.check_output(['gh','api',f'repos/{repo}/actions/runs/{run}/artifacts?per_page=100']))
for art in sorted(all_['artifacts'], key=lambda x:x['name'],reverse=True):
    if art['expired'] or not art['name'].startswith(f'{prefix}{idx}-period-'): continue
    with tempfile.TemporaryDirectory() as d:
        sp.run(['gh','run','download','-R',repo,run,'-n',art['name'],'-D',d],check=True)
        py=str(Path(__file__).with_name('lossless-checkpoint.py'))
        sp.run([sys.executable,py,'restore',d,str(path),first,last],check=True)
        print('restored',art['name'])
        break
