"""One bounded Blender window for the TV picture; no voice or audio ever opened."""
import json,os,subprocess as sp,sys,time
from pathlib import Path
r=Path(__file__).parent
src=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();out.mkdir(parents=True,exist_ok=True)
blender,mode=sys.argv[3:5]
deadline=time.monotonic()+(int(sys.argv[5]) if len(sys.argv)>5 else 720)
for row in json.loads((src/'job.json').read_text()):
    a,b=row['part_first'],row['part_last']
    graphics=row['kind']=='graphics'
    hybrid=row['kind'].startswith('hybrid_')
    script=r/('devices_cues.py' if graphics else 'hybrid_cues.py' if hybrid else 'devices_cuts.py')
    args=[row['asset']] if graphics else [row['id'],str(src/row['media'])]
    env=dict(os.environ,AVERO_PART_FIRST=str(a),AVERO_PART_LAST=str(b))
    if hybrid:args=[row['asset'],str(src/row['media'])]
    cmd=[blender,'-b','-t','4','--python-exit-code','1','--python',str(script),'--']+args
    if mode=='preflight':
        sp.run(cmd,check=True,env=env); continue
    for p in out.glob('*.png'):
        if p.stat().st_size<20000:p.unlink()
        else:assert p.open('rb').read(8)==b'\x89PNG\r\n\x1a\n',p
    while a<=b:
        while a<=b and (out/f'f{a:06}.png').is_file():a+=1
        if a>b:break
        end=a
        while end<b and not (out/f'f{end+1:06}.png').is_file():end+=1
        rest=deadline-time.monotonic()
        if rest<6:raise SystemExit(75)
        try:
            sp.run(cmd+[str(a),str(end),str(out)],timeout=rest,check=True,env=env)
        except sp.TimeoutExpired:
            raise SystemExit(75)
        a=end+1
