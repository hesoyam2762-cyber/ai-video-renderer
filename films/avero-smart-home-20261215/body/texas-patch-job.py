"""Render only assigned Texan picture fixes; use exact existing picture-only input bundles."""
import os, json, shutil, subprocess as sp, sys, time
from pathlib import Path
p=Path(__file__).parent
manifest=json.loads((p/'texas-ring-picture-contract.json').read_text())
bundle,dest=map(lambda v:Path(v).resolve(),sys.argv[1:3])
bl,idx,mode=sys.argv[3:6]
row=json.loads((p/'texas-patch-ranges.json').read_text())['include'][int(idx)]
ref=next(q for q in json.loads((bundle/'job.json').read_text()) if q['id']==row['scene'])
assert row['kind']==ref['kind'] and ref['part_first']<=row['first']<=row['last']<=ref['part_last']
scene=next(q for q in manifest['scenes'] if q['id']==row['scene'])
lo,hi=row['first'],row['last']
gfx=row['kind']=='graphics'
script=p/('texas_cues.py' if gfx else 'texas_ring_cuts.py')
args=[ref['asset']] if gfx else [row['scene'],str(bundle/ref['media'])]
if not gfx:assert Path(args[1]).suffix=='.png'
env=dict(os.environ,AVERO_PART_FIRST=str(lo),AVERO_PART_LAST=str(hi),AVERO_TXR_MEDIA=str(bundle))
run=[bl,'-b','-t','4','--python-exit-code','1','--python',str(script),'--']+args
if mode=='preflight':
    sp.run(run,check=True,env=env)
    raise SystemExit
assert mode=='run' and os.environ.get('GITHUB_ACTIONS')=='true'
dest.mkdir(exist_ok=True,parents=True)
endtime=time.monotonic()+int(sys.argv[6])
def segment(a,b):
    remaining=endtime-time.monotonic()
    if remaining<=5:raise SystemExit(75)
    try:sp.run(run+[str(a),str(b),str(dest)],env=env,check=True,timeout=remaining)
    except sp.TimeoutExpired:raise SystemExit(75)
if gfx:
    segment(lo,hi)
else:
    # VSE static shot changes only at an explicit hard text cue. One identical
    # rendered PNG is reused for every hold frame with exactly the same state.
    cuts=[lo]+[c['at'] for c in scene['cues'] if lo<c['at']<=hi]+[hi+1]
    assert cuts==sorted(set(cuts))
    for a,b in zip(cuts,cuts[1:]):
        frame=lambda n:dest/f'f{n:06}.png'
        if not frame(a).is_file():segment(a,a)
        for n in range(a+1,b):
            out=frame(n)
            if not out.exists():
                tmp=out.with_suffix('.png.part');shutil.copyfile(frame(a),tmp);tmp.replace(out)
