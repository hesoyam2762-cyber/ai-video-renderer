"""Render only individual G-layer proof frames. This does not assemble the film."""
import os,hashlib,subprocess,re,json,importlib.util
from pathlib import Path
from PIL import Image,ImageDraw,ImageOps,ImageChops,ImageStat
from collections import defaultdict
import concurrent.futures
root=Path(__file__).parent
os.environ['XDG_CACHE_HOME']='/tmp/avero-font-cache'
Path(os.environ['XDG_CACHE_HOME']).mkdir(exist_ok=True)
plan=json.load(open(root.parent/'timeline-plan.json'))
voice=json.load(open(root.parent/'audio/words.json'))
assert voice['voice_sha256']=='c1563d938219ad5795ad7614a8717589a6ce624b313811bdc09998bbbb1151dd'
SCENES={}
for p in sorted(root.glob('*.py')):
 if p.stem in ('avero_svg','check_frames'):continue
 spec=importlib.util.spec_from_file_location(p.stem,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);SCENES.update(m.SCENES)
p=Path('/tmp/mind-g-proof');p.mkdir(exist_ok=True)
words=[w for w in voice['words'] if w['start'] is not None]
def cues(shot):
 out={}
 first=shot['start_frame']/30
 for w in words:
  if first-.04<=w['start']<shot['end_frame']/30+.04:
   out.setdefault(re.sub(r'[^a-z0-9]','',w['word']),max(0,w['start']-first))
 return out
def one(s):
 k=s['id'];d=(s['end_frame']-s['start_frame'])/30;c=cues(s);res=[]
 for i,ratio in enumerate((.1,.46,.88)):
  t=round(d*ratio*30)/30
  svg=p/f'{k}-{i}.svg';png=p/f'{k}-{i}.jpg'
  svg.write_text(SCENES[k](t,d,c))
  subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(svg),'-vf','scale=640:360','-frames:v','1','-threads','1',str(png)],check=True)
  res.append(Image.open(png).convert('RGB'))
 v=round(max(ImageStat.Stat(ImageChops.difference(res[j],res[j+1])).mean[0] for j in (0,1)),2)
 if v<.4: raise RuntimeError(f'{k} needs substantive movement')
 return k,v,res
todo=[s for s in plan['shots'] if s['kind']=='G' and s['id'] in SCENES]
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:rs=list(pool.map(one,todo))
for start in range(0,len(rs),7):
 q=rs[start:start+7];im=Image.new('RGB',(965,196*len(q)),'#202b42');dr=ImageDraw.Draw(im)
 for i,(k,v,tiles) in enumerate(q):
  y=i*196;dr.text((7,y+3),f'{k}   early  /  middle  /  late   ·   local pixel change {v:.2f}',fill='white')
  for j,f in enumerate(tiles):im.paste(f.resize((320,180)),(j*321,y+16))
 im.save(p/f'sheet-{start//7}.jpg',quality=84)
out={'authored':len(rs),'expected':len([s for s in plan['shots'] if s['kind']=='G']),'frame_probes':3*len(rs),'range_metadata':{k:v for k,v,_ in rs}}
(p/'status.json').write_text(json.dumps(out,indent=2)); print(json.dumps(out))
