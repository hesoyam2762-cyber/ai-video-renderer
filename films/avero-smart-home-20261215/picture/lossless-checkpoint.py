"""Portable video-only checkpoints, create and restore verified pixel-identical frame sequences."""
import hashlib
import json
import re
import subprocess as sp
import sys
from pathlib import Path

mode=sys.argv[1]
def sha_file(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def framesha(cmd):
    s=sp.check_output(['ffmpeg','-nostdin','-v','error']+cmd+['-an','-c:v','rawvideo','-pix_fmt','rgb24','-f','framehash','-hash','sha256','-']).decode()
    return [l.rsplit(',',1)[1].strip() for l in s.splitlines() if l.strip() and not l.startswith('#')]
if mode=='pack':
    _,_,indir,outdir,start,end=sys.argv
    inp=Path(indir);out=Path(outdir);out.mkdir(exist_ok=True,parents=True)
    lo,hi=int(start),int(end)
    wanted=set(range(lo,hi+1))
    found={int(p.stem[1:]) for p in inp.glob('f*.png') if re.fullmatch(r'f\d{6}',p.stem)}
    assert found<=wanted
    for p in out.glob('*'):
        if p.is_file():p.unlink()
    if not found: raise SystemExit(75)
    groups=[]
    for f in sorted(found):
        if not groups or groups[-1][-1]+1!=f:groups.append([])
        groups[-1].append(f)
    meta=dict(first=lo,last=hi,codec='ffv1 RGB (pixel-verified)',groups=[],complete=found==wanted)
    for group in groups:
        a,b=group[0],group[-1]; n=b-a+1
        args=['-framerate','30','-start_number',str(a),'-i',str(inp/'f%06d.png'),'-frames:v',str(n)]
        dest=out/f'{a:06}-{b:06}.mkv'
        sp.run(['ffmpeg','-nostdin','-v','error','-y']+args+['-an','-c:v','ffv1','-level','3','-pix_fmt','bgr0','-threads','3',str(dest)],check=True)
        pixels=framesha(args)
        actual=framesha(['-i',str(dest)])
        assert n==len(pixels) and pixels==actual, (a,b,len(pixels),len(actual))
        meta['groups'].append(dict(a=a,b=b,bytes_sha256=sha_file(dest),pixel_sha256=pixels,file=dest.name))
    (out/'checkpoint.json').write_text(json.dumps(meta,sort_keys=True)+'\n')
    print(f'{len(found)}/{len(wanted)} frames in RGB-identical lossless checkpoints')
elif mode=='restore':
    _,_,indir,outdir,start,end=sys.argv
    inp=Path(indir);out=Path(outdir);out.mkdir(exist_ok=True,parents=True)
    lo,hi=int(start),int(end)
    m=json.loads((inp/'checkpoint.json').read_text())
    assert (lo,hi)==(m['first'],m['last']) and m['codec']=='ffv1 RGB (pixel-verified)'
    for g in m['groups']:
        a,b=g['a'],g['b'];n=b-a+1
        assert lo<=a<=b<=hi and g['file']==f'{a:06}-{b:06}.mkv'
        clip=inp/g['file'];assert sha_file(clip)==g['bytes_sha256']
        assert framesha(['-i',str(clip)])==g['pixel_sha256'] and len(g['pixel_sha256'])==n
        # A retry starts in a fresh frames directory. Regenerated PNG file
        # bytes may differ, but each decoded RGB pixel is identical.
        sp.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(clip),'-an','-c:v','png','-pix_fmt','rgb24','-start_number',str(a),str(out/'f%06d.png')],check=True)
        check=framesha(['-framerate','30','-start_number',str(a),'-i',str(out/'f%06d.png'),'-frames:v',str(n)])
        assert check==g['pixel_sha256']
    print('Restored pixel-identical checkpoint frames')
else:raise SystemExit('invalid mode')
