"""Private editorial review input: encode only already-cleared silent picture checkpoints."""
import json, os, subprocess as sp, sys, tempfile
from pathlib import Path
from merge_texas_patch import get as add_texas_patch
p=Path(__file__).parent
repo=os.environ['GITHUB_REPOSITORY']
stage, run = sys.argv[1:3]
patch=int(sys.argv[3]) if len(sys.argv)>3 and sys.argv[3] else None
assert patch is None or stage=='texas'
opts={
'tv':('tv-ranges.json','tv-body-frames-',False,3219,5949),
'texas':('texas-ring-ranges.json','texas-ring-frames-',False,5949,12026),
'devices':('devices-batch-ranges.json','devices-frames-',True,12026,16718),
'finale':('finale-batch-ranges.json','finale-frames-',True,16718,23095)}
assert stage in opts and run.isdigit() and int(run)>0
ranges,prefix,compact,begin,end=opts[stage]
jobs=json.loads(sp.check_output(['gh','api',f'repos/{repo}/actions/runs/{run}/jobs?per_page=100']))['jobs']
parts=[j for j in jobs if j['name'].startswith('render')]
assert len(parts)==20 and all(j['conclusion']=='success' for j in parts)
if patch is not None:
    jobs=json.loads(sp.check_output(['gh','api',f'repos/{repo}/actions/runs/{patch}/jobs?per_page=100']))['jobs']
    sub=[j for j in jobs if j['name'].startswith('render')]
    assert len(sub)==20 and all(j['conclusion']=='success' for j in sub)
n=begin
for row in json.loads((p.parent/'body'/ranges).read_text())['include']:
    i,a,b=(row[k] for k in ('i','first','last'))
    assert n==a and b>=a and b<end
    with tempfile.TemporaryDirectory() as td:
        script=p/('restore_compact_range.py' if compact else 'restore_opening.py')
        env=dict(os.environ,AVERO_FRAME_ARTIFACT_PREFIX=prefix)
        sp.run([sys.executable,str(script),run,str(i),str(a),str(b),td],env=env,check=True,stdout=sys.stderr)
        sp.run([sys.executable,str(p/'check_range.py'),td,str(a),str(b)],check=True,stdout=sys.stderr)
        if patch is not None:add_texas_patch(patch,i,Path(td))
        sp.run(['ffmpeg','-nostdin','-v','error','-framerate','30','-start_number',str(a),'-i',str(Path(td)/'f%06d.png'),
                '-frames:v',str(b-a+1),'-an','-vf','scale=768:432','-pix_fmt','yuv420p','-f','rawvideo','-'],check=True)
    n=b+1
assert n==end,n
