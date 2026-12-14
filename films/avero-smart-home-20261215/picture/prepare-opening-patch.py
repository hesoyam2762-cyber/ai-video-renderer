"""Stage exact original silent source pieces for the selective patch render."""
from pathlib import Path
import json,sys,hashlib,subprocess as sp
r=Path(__file__).parent
o=Path(sys.argv[1]);o.mkdir(parents=True,exist_ok=True)
m=json.loads((r/'opening-patch.json').read_text())
assets={}
for key,info in m['assets'].items():
    url=info['source_url']
    assert url.startswith(('https://www.pexels.com/download/video/','https://upload.wikimedia.org/','https://videos.pexels.com/'))
    f=o/(key+('.mp4' if 'pexels.com' in url else Path(url).suffix))
    sp.run(['curl','-fsSL','--retry','2','--max-time','90','-o',str(f),url],check=True)
    with f.open('rb') as h: assert hashlib.file_digest(h,'sha256').hexdigest()==info['sha256'],key
    assets[key]=f
for rr in m['changes']:
    a,b=rr['first'],rr['last'];d=o/'bundles'/str(rr['i']);d.mkdir(parents=True,exist_ok=True)
    s=next(x for x in m['scenes'] if x['id']==rr['shot'])
    source=assets[s['asset']]
    wide='scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1'
    if s['kind']=='still':
        f=d/'source.png'
        filt='scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x171625,setsar=1'
        sp.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(source),'-vf',filt,'-frames:v','1',str(f)],check=True)
    else:
        f=d/'source.mkv'
        sp.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(s['source_start']+(a-s['start'])/30),'-i',str(source),'-vf','fps=30,'+wide,
          '-frames:v',str(b-a+1),'-an','-c:v','ffv1','-level','3','-threads','2',str(f)],check=True)
    (d/'job.json').write_text(json.dumps([dict(s,part_first=a,part_last=b,media=f.name)])+'\n')
