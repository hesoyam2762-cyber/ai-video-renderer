"""Fetch exactly once, verify bytes, supply lossless source ranges to Blender jobs."""
import hashlib
import json
import subprocess as sp
import sys
from pathlib import Path

root=Path(__file__).parent
m=json.loads((root/'opening.json').read_text())
r=json.loads((root/'opening-20-ranges.json').read_text())['include']
scenes=m['scenes']
if [p['first'] for p in r[1:]]!=[p['last']+1 for p in r[:-1]]:raise ValueError('bad ranges')
assert len(r)==20 and r[0]['first']==0 and r[-1]['last']==m['absolute_end_exclusive']-1
output=Path(sys.argv[1]).resolve()
orig=output/'originals';orig.mkdir(parents=True,exist_ok=True)
bundles=output/'bundles';bundles.mkdir(exist_ok=True)
for k,v in m['assets'].items():
    url=v['source_url']
    ext=('.mp4' if 'pexels.com' in url else Path(url).suffix)
    assert ext in ('.mp4','.webm','.jpg')
    f=orig/(k+ext)
    if not f.exists():sp.run(['curl','-fsSL','--retry','3','--max-time','90','-o',str(f),url],check=True)
    h=hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
    assert h==v['sha256'], (k,h,v['sha256'])
for job in r:
    j=job['i']
    d=bundles/str(j);d.mkdir(exist_ok=True)
    rows=[]
    for s in scenes:
        a=max(job['first'],s['start'])
        b=min(job['last']+1,s['stop'])
        if a>=b: continue
        row=dict(s,part_first=a,part_last=b-1,media=None)
        if s['kind']!='graphics':
            k=s['asset']
            f=next(orig.glob(k+'.*'))
            shape=m['assets'][k]['video']
            stock_filter='scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1'
            if shape['width']<shape['height']:
                # No stretch. Compose portrait source in empty editorial negative space.
                stock_filter='scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x171625,setsar=1'
            if s['kind']=='still':
                dst=d/(s['id']+'.png')
                filt='scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x171625,setsar=1'
                sp.run(['ffmpeg','-v','error','-y','-i',str(f),'-vf',filt,'-frames:v','1',str(dst)],check=True)
            else:
                dst=d/(s['id']+'.mkv')
                # Deliver only the lossless frames assigned to this chunk.
                # This pad path is intentional for portrait and does not invent scenery.
                # Television takes for the opening pilot remove the active program area;
                # a separate contact-sheet inspection checks the mask actually contains it.
                if k=='tv':stock_filter+=',drawbox=x=730:y=0:w=1190:h=670:color=0x151422:t=fill'
                sp.run(['ffmpeg','-v','error','-y','-ss',str(s['source_start']+(a-s['start'])/30),'-i',str(f),
                 '-vf','fps=30,'+stock_filter,'-frames:v',str(b-a),'-an',
                 '-c:v','ffv1','-level','3','-threads','2',str(dst)],check=True)
            row['media']=dst.name
        rows.append(row)
    (d/'job.json').write_text(json.dumps(rows,ensure_ascii=False)+'\n')
