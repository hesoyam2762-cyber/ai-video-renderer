"""A single bounded render period. Verified PNGs can be restored then reused."""
import sys, os, json, time, subprocess as sp
from pathlib import Path
picture=Path(__file__).parent
scratch,dest,blender=map(Path,sys.argv[1:4])
mode=sys.argv[4]
budget=int(sys.argv[5]) if len(sys.argv)>5 else 720
dest.mkdir(parents=True,exist_ok=True)
deadline=time.monotonic()+budget
rows=json.loads((scratch/'job.json').read_text())
for row in rows:
    a,b=row['part_first'],row['part_last']
    if row['kind']=='graphics':
        script=picture/'blender_cues.py'; spec=[row['asset']]
    else:
        script=picture/'blender_cuts.py';spec=[row['id'],str(scratch/row['media'])]
    cmd=[str(blender),'-b','-t','4','--python-exit-code','1','--python',str(script),'--']+spec
    env=dict(os.environ,AVERO_PART_FIRST=str(a),AVERO_PART_LAST=str(b))
    if mode=='preflight':
        sp.run(cmd,check=True,env=env)
        continue
    for p in dest.glob('*.png'):
        if p.stat().st_size<20000:
            p.unlink()
        else:
            assert p.open('rb').read(8)==b'\x89PNG\r\n\x1a\n',p
    while a<=b:
        while a<=b and (dest/f'f{a:06}.png').is_file():a+=1
        if a>b:break
        end=a
        while end<b and not (dest/f'f{end+1:06}.png').is_file():end+=1
        rest=deadline-time.monotonic()
        if rest<6:raise SystemExit(75)
        try:
            sp.run(cmd+[str(a),str(end),str(dest)],timeout=rest,check=True,env=env)
        except sp.TimeoutExpired:
            raise SystemExit(75)
        a=end+1
