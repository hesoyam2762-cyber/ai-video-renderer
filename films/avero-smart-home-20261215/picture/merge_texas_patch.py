"""Insert verified picture-only Texas corrections into the matching original range."""
import json,os,subprocess as sp,sys,tempfile
from pathlib import Path
p=Path(__file__).parent
def get(r,idx,target):
    assert isinstance(r,int) and r>0 and isinstance(idx,int)
    ranges=json.loads((p.parent/'body/texas-patch-ranges.json').read_text())['include']
    assert len(ranges)==20
    env=dict(os.environ,AVERO_FRAME_ARTIFACT_PREFIX='texas-patch-frames-')
    n=0
    for q in ranges:
        if q['bundle']!=idx:continue
        i,a,b=(q[k] for k in ('i','first','last'))
        with tempfile.TemporaryDirectory() as tr:
            sp.run([sys.executable,str(p/'restore_compact_range.py'),str(r),str(i),str(a),str(b),tr],env=env,check=True,stdout=sys.stderr)
            sp.run([sys.executable,str(p/'check_range.py'),tr,str(a),str(b)],check=True,stdout=sys.stderr)
            for f in range(a,b+1):
                name=f'f{f:06}.png'
                old=target/name; assert old.is_file()
                (Path(tr)/name).replace(old);n+=1
    return n
