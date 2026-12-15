"""Feed the final encoder only verified silent Blender picture frames."""
import json,os,subprocess as sp,sys,tempfile
from pathlib import Path
from merge_texas_patch import get as add_texas_patch
p=Path(__file__).parent
film=p.parent
request=json.loads(Path(sys.argv[1]).read_text())
raw={
 'opener':('opening-20-ranges.json','opener-frames-',False),
 'tv':('../body/tv-ranges.json','tv-body-frames-',False),
 'texas':('../body/texas-ring-ranges.json','texas-ring-frames-',False),
 'devices':('../body/devices-batch-ranges.json','devices-frames-',True),
 'finale':('../body/finale-batch-ranges.json','finale-frames-',True),
}
assert set(request)==set(raw)|{'opener_patch','texas_patch'}
repo=os.environ['GITHUB_REPOSITORY']
for name,id in request.items():
    assert isinstance(id,int) and id>0
    j=json.loads(sp.check_output(['gh','api',f'repos/{repo}/actions/runs/{id}/jobs?per_page=100']))
    jobs=[q for q in j['jobs'] if q['name'].startswith('render')]
    assert len(jobs)==20 and all(q['conclusion']=='success' for q in jobs),(name,id)
def restore(run,i,a,b,target,prefix,compact):
    env=dict(os.environ,AVERO_FRAME_ARTIFACT_PREFIX=prefix)
    command=p/('restore_compact_range.py' if compact else 'restore_opening.py')
    sp.run([sys.executable,str(command),str(run),str(i),str(a),str(b),str(target)],env=env,check=True,stdout=sys.stderr)
    sp.run([sys.executable,str(p/'check_range.py'),str(target),str(a),str(b)],check=True,stdout=sys.stderr)
plan=json.loads((film/'delivery/five-part-boundaries.json').read_text())
edges=[0]+plan['boundaries']+[plan['frame_count']]
idx=int(sys.argv[2]); assert 0<=idx<5 and len(edges)==6
lo,hi=edges[idx:idx+2]
n=lo
texas_patched=0; expected_patch=0
patch_ranges=json.loads((film/'body/texas-patch-ranges.json').read_text())['include']
with tempfile.TemporaryDirectory() as patchdir:
    patches=Path(patchdir)
    # Only each of the verified corrected frames are consumed: no old audio
    # artifact retrieval or execution from any prior workflow.
    for rr in json.loads((p/'opening-patch.json').read_text())['changes'] if lo==0 else []:
        i,a,b=(rr[k] for k in ('i','first','last'))
        with tempfile.TemporaryDirectory() as dd:
            rawpath=Path(dd)
            restore(request['opener_patch'],i,a,b,rawpath,'opening-patch-frames-',False)
            for q in rawpath.glob('f*.png'):
                assert not (patches/q.name).exists()
                q.replace(patches/q.name)
    assert len(list(patches.glob('f*.png')))==(573 if lo==0 else 0)
    for name,(ranges_file,prefix,compact) in raw.items():
        ran=json.loads((p/ranges_file).read_text())['include']
        assert len(ran)==20
        for rr in ran:
            i,a,b=(rr[k] for k in ('i','first','last'))
            first,last=max(a,lo),min(b,hi-1)
            if first>last:continue
            assert first==n and b>=a,(name,n,a,b)
            print(f'validated part {idx+1} pending {name} range {i}: frames {first}..{last}',file=sys.stderr,flush=True)
            with tempfile.TemporaryDirectory() as dd:
                q=Path(dd)
                restore(request[name],i,a,b,q,prefix,compact)
                if name=='opener':
                    for f in range(first,last+1):
                        z=patches/f'f{f:06}.png'
                        if z.exists():z.replace(q/z.name)
                if name=='texas':
                    texas_patched+=add_texas_patch(request['texas_patch'],i,q)
                    expected_patch+=sum(k['last']-k['first']+1 for k in patch_ranges if k['bundle']==i)
                sp.run(['ffmpeg','-nostdin','-v','error','-framerate','30','-start_number',str(first),'-i',str(q/'f%06d.png'),
                  '-frames:v',str(last-first+1),'-an','-pix_fmt','yuv420p','-f','rawvideo','-'],check=True)
            n=last+1
    assert n==hi and not list(patches.glob('f*.png')),n
    assert texas_patched==expected_patch,texas_patched
