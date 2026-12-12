from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,sys,subprocess,re,hashlib
work=Path(sys.argv[1]); dest=work/'assets';dest.mkdir(exist_ok=True)
shots=json.loads((work/'full-timeline.json').read_text())['shots']
def run(*a):return subprocess.check_output(a,stderr=subprocess.STDOUT)
def ff(*a):return run('ffmpeg','-nostdin','-v','error','-threads','2','-y',*a)
def item(s):
 if s['kind']=='motion':return None
 ident=s['id']; query,page=(s['image_or_clip']+'#').split('#')[:2]; page=int(page.split('=')[1]) if page.startswith('page=') else 1
 a=dest/(ident+'.source')
 if not a.exists():print(ident,'fetch',query,flush=True)
 run('curl','-fLsS','--retry','3','--retry-all-errors','--max-time','95','-A','AVERO evidence production; credited source media',query,'-o',str(a))
 sha=hashlib.sha256(a.read_bytes()).hexdigest()
 video=s['kind']=='video'; out=dest/(ident+('.mp4' if video else '.jpg'))
 if video:
  dt=(s['end']-s['lo'])/30
  offset=float(s.get('offset',s.get('source_start',s.get('in_point',0))) or 0)
  meta=json.loads(run('ffprobe','-v','error','-show_entries','format=duration','-of','json',str(a)))
  length=float(meta['format']['duration'])
  if length+.025<dt:raise ValueError((ident,'live duration shorter than window',length,dt))
  offset=min(offset,max(0,length-dt-.05))
  ff('-ss',f'{offset:.4f}','-i',str(a),'-t',str(dt),'-an','-vf','fps=30,scale=1600:900:force_original_aspect_ratio=increase,crop=1600:900,setsar=1','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',str(out))
 else:
  b=a
  if a.open('rb').read(5)==b'%PDF-':
   base=dest/(ident+'-paper');run('pdftoppm','-f',str(page),'-l',str(page),'-singlefile','-scale-to','2110','-jpeg',str(a),str(base));b=base.with_suffix('.jpg')
  crop=s.get('crop')
  filters=[]
  if crop and isinstance(crop,list) and len(crop)==4 and all(0<=float(z)<=1 for z in crop):
   l,t,r,bt=crop;assert r>l and bt>t,crop
   filters.append(f'crop=iw*{r-l}:ih*{bt-t}:iw*{l}:ih*{t}')
  filters.append("scale='min(1920,iw)':-2")
  ff('-i',str(b),'-vf',','.join(filters),'-frames:v','1','-q:v','2',str(out))
  if b!=a:b.unlink()
 a.unlink()
 print(ident,sha,query,flush=True)
 return {'id':ident,'downloaded_sha256':sha,'source':s['source'],'direct':s['image_or_clip']}
with ThreadPoolExecutor(max_workers=6) as pool: entries=[x for x in pool.map(item,shots) if x]
(work/'credits.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2))
