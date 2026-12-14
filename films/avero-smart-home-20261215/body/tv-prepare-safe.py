"""Verify actual media and fonts before Blender timeline authoring. Source files stay runner-local."""
import hashlib
import json
import math
import subprocess as sp
import sys
from pathlib import Path
from PIL import Image,ImageOps

p=Path(__file__).parent
manifest=json.loads((p/'tv-vetted-media.json').read_text())
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
original=out/'src';original.mkdir(exist_ok=True)
samples=[]
for k,v in manifest['assets'].items():
    assert v['ext'] in ('mp4','jpg','png','pdf')
    assert v['direct'].startswith(('https://www.pexels.com/download/video/','https://upload.wikimedia.org/','https://www.ftc.gov/','https://www.texasattorneygeneral.gov/'))
    f=original/(k+'.'+v['ext'])
    sp.run(['curl','-fsSL','--retry','2','--max-time','90','-o',str(f),v['direct']],check=True)
    sha=hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
    assert sha==v['source_sha256'],(k,sha,v['source_sha256'])
    if v['ext']=='pdf':
        # The regulator PDF used as provenance, not republished. Validate a known excerpt rather than export an entire protected page.
        pg=str(v['page'])
        report=sp.check_output(['pdftotext','-f',pg,'-l',pg,str(f),'-']).decode('utf-8')
        assert ('over 200 clicks' in report) if k=='texas-hisense' else ('VIZIO' in report.upper())
        samples.append(dict(id=k,page=v['page'],sha=sha,recognized=True))
    elif v['ext']=='mp4':
        probe=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height:format=duration','-of','json',str(f)]))
        assert probe['streams'][0]['width']>=720
        assert float(probe['format']['duration'])>=v['in_s']+.70
        # The source has already been pooled. The review captures historical timing check,
        # as well as native geometry. Never output program/actual app screenshot for these candidates.
        if v['safe_crop'] in {'portrait-mask-media','anchor-screen-pending','crop-blank-receipt'}:
            samples.append(dict(id=k,sha=sha,probe=probe,status='source decoded; hold screen or details until crop verified'))
            continue
        sp.run(['ffmpeg','-hide_banner','-v','error','-y','-ss',str(v['in_s']),'-i',str(f),
                '-frames:v','2','-an','-f','null','-'],check=True)
        samples.append(dict(id=k,sha=sha,probe=probe,status='source decodes; selected motion timing still requires viewing'))
    else:
        with Image.open(f) as img:
            px=img.size
            img.verify()
        samples.append(dict(id=k,sha=sha,size=px,status='original still verified'))
(out/'tv-media-geometry.json').write_text(json.dumps(samples,ensure_ascii=False,indent=2)+'\n')
print(f'Verified {len(samples)} actual assets; review-only metadata, no audio output.')
