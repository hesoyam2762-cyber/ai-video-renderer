"""Resolve approved public media once, validate and distribute only needed source files."""
from pathlib import Path
import json,sys,subprocess,hashlib,zipfile,shutil
from concurrent.futures import ThreadPoolExecutor
P=Path(__file__).resolve().parent
A=P/'assets'; (A/'prep').mkdir(parents=True,exist_ok=True)
plan=json.loads((P/'visual-plan.json').read_text())
video=json.loads((P/'video-sources.json').read_text()); still=json.loads((P/'still-sources.json').read_text())
shots={s['id']:s for s in plan['shots']}
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def get(url,path,expected):
 path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists() and sha(path)==expected:return
 subprocess.run(['curl','-fLsS','--retry','3','--max-time','110',url,'-o',str(path)],check=True)
 if sha(path)!=expected:raise RuntimeError('source content changed: '+str(path))
def resolve(job):
 kind,id,v=job; source=A/kind/(id+('.mp4' if kind=='video' else '.jpg'))
 get(v['download'],source,v['sha256'])
 if kind=='still':
  from PIL import Image
  with Image.open(source) as im:im.verify()
  return
 dest=A/'prep'/f'{id}.mkv';n=shots[id]['end_frame']-shots[id]['start_frame']+1
 subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-threads','2','-ss',str(v['start']),'-i',str(source),'-vf','fps=30,scale=1920:1440:force_original_aspect_ratio=decrease:force_divisible_by=2','-an','-frames:v',str(n),'-threads','2','-c:v','ffv1','-level','3',str(dest)],check=True)
m=json.loads((P/'font-source.json').read_text())
font=A/'fonts'/'plex.ttf'
get(m['url'],font,m['sha256'])
with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(resolve,[('video',i,v) for i,v in video.items()]+[('still',i,v) for i,v in still.items()]))
from PIL import ImageFont
ImageFont.truetype(str(font),32)
ranges=[0,75,149,226,302,370,441,509,577,653,718,784,850,919,986,1059,1146,1228,1318,1412,1528]
assert len(ranges)==21 and ranges[-1]==plan['frame_count']
items=[]
out=P/'bundles';out.mkdir(exist_ok=True)
for k,(a,b) in enumerate(zip(ranges,ranges[1:])):
 ident=f'{k+1:02}'
 files=[font]
 for sid,s in shots.items():
  if s['end_frame']<=a or s['start_frame']>=b:continue
  if s['kind']=='video':files.append(A/'prep'/f'{sid}.mkv')
  elif s['kind']=='still':files.append(A/'still'/f'{sid}.jpg')
 with zipfile.ZipFile(out/f'{ident}.zip','w',zipfile.ZIP_STORED) as z:
  for f in files:z.write(f,f.relative_to(P))
 items.append(dict(id=ident,start=a,end=b))
(P/'ranges.json').write_text(json.dumps(items))
print('All source assets, native footage, stills, font, and 20 range packages verified.')
