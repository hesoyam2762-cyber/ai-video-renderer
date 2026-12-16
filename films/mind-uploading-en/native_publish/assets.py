"""Stage once: reconstruct the private verified asset set from its pinned public inputs."""
import base64,csv,hashlib,io,json,math,os,re,shutil,subprocess,sys,tarfile,urllib.parse
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageOps
import numpy as np
from threading import Lock
from verify_media import ff,cmd,run,readj,writj
ROOT=Path.cwd()
STATE=ROOT/'native-state'
CACHE=STATE/'remote'
STILL_DIR=STATE/'stills'
RAW=Path('/tmp/mind-p/raw')
VIDEO=STATE/'video'
for p in (CACHE,STILL_DIR,RAW,VIDEO):p.mkdir(exist_ok=True,parents=True)
AU=ROOT/'audio'
PPS=Path('edit/still-edl.json')
VPS=Path('edit/live-edl.json')
AUDIO_EDL=Path('edit_audio/final-audio-edl.json')
locks={};lock=Lock()
def fetch(u):
 if not (isinstance(u,str) and u.startswith('https://')):raise ValueError(f'No public source URL: {u}')
 host=urllib.parse.urlparse(u).hostname
 if not host or not any(host==q or host.endswith('.'+q) for q in ('pexels.com','cloudfront.net','wikimedia.org','elifesciences.org','nih.gov','plos.org','eso.org','eon.systems','googleapis.com','springernature.com','squarespace-cdn.com','mxschons.com','frontiersin.org')):
  raise ValueError(f'Unpinned source host {host}')
 key=hashlib.sha256(u.encode()).hexdigest();p=CACHE/(key+'.source')
 with lock:
  q=locks.setdefault(key,Lock())
 with q:
  if p.is_file() and p.stat().st_size>10000:return p
  stage=p.with_suffix('.partial')
  run('curl','--proto','=https','--tlsv1.2','-fLsS','--connect-timeout','16','--retry','3','--max-time','130',u,'-o',stage)
  if stage.stat().st_size<10000:raise ValueError(f'Suspiciously short media response for {host}')
  stage.replace(p)
 return p
DERIVED={
 'shiu-panel-a':('fly-shiu-nature','.img'),
 'flybody-panel':('flybody-nature','.img'),
 'male-fly-panel':('fly-male-nature','.img'),
 'microns-frame':('microns-nature','.img'),
 'pig-section-context':('pig-002','.img'),
 'pig-cell-context':('pig-002','.img')}
FALLBACK_SOURCE={
 'flybody-panel':'https://media.springernature.com/full/springer-static/image/art%3A10.1038%2Fs41586-025-09029-4/MediaObjects/41586_2025_9029_Fig1_HTML.png',
 'mouse-hippo':'https://upload.wikimedia.org/wikipedia/commons/6/65/Hippocampal_Neurons%2C_stained.jpg',
 'mouse-hippo-fl':'https://upload.wikimedia.org/wikipedia/commons/thumb/f/f6/Hyppocampus_beauty.jpg/1920px-Hyppocampus_beauty.jpg'}
SHOT_FRAME={'eon-demo-a':17.30,'eon-demo-b':23.00,'mouse-study-frame':98.00}
def dlstill(e):
 a=e['asset_id']
 if a.startswith(('quote-','plates-','h01raw-')):return
 u=e.get('download_url') or FALLBACK_SOURCE.get(a)
 q=fetch(u)
 if a in SHOT_FRAME:
  ff('-ss',f'{SHOT_FRAME[a]:.8f}','-i',q,'-map','0:v:0','-frames:v','1','-threads','1',RAW/(a+'.png'));return
 if a in DERIVED:
  k,ext=DERIVED[a]
 else:k=a;ext='.jpg' if k.isdigit() else '.img'
 p=RAW/(k+ext)
 if not p.is_file():
  try:os.link(q,p)
  except FileExistsError:pass
def normstill(e,fps):
 a=e['asset_id'];src=next(iter(RAW.glob(a+'.*')))
 img=ImageOps.exif_transpose(Image.open(src)).convert('RGB');img.load()
 if [img.width,img.height]!=[e['original_width'],e['original_height']]:
  raise ValueError(f'{e["id"]} original dimensions changed: {img.size}')
 if max(img.size)>2400:img.thumbnail((2400,2400),Image.Resampling.LANCZOS)
 out=STILL_DIR/e['media_path'];out.parent.mkdir(exist_ok=True,parents=True)
 if out.suffix=='.png':img.save(out,format='PNG',compress_level=8)
 else:img.save(out,format='JPEG',quality=92,optimize=True,subsampling=0)
 sha=hashlib.sha256(out.read_bytes()).hexdigest()
 if sha==e['production_image_sha256']:return (e['id'],'exact')
 with Image.open(out) as z: arr=np.asarray(z.convert('RGB').resize((16,9),Image.Resampling.BOX),dtype=np.int16).ravel()
 ref=np.array(list(base64.b64decode(fps[e['id']])),dtype=np.int16)
 mean=float(np.mean(np.abs(arr-ref)))
 if mean>3.1 or np.percentile(np.abs(arr-ref),95)>11:
  raise ValueError(f'Image divergence {e["id"]}: mean {mean:.2f}')
 return (e['id'],f'identity confirmed from known URL and pixel signature: avg difference {mean:.2f}')
def ingest_video(items):
 a=items[0]['source_id'];u=items[0]['download_url'];raw=fetch(u)
 lo=min(e['in_seconds'] for e in items)
 hi=max(e['out_seconds_exclusive'] for e in items)
 keyget=cmd('ffprobe','-v','error','-select_streams','v:0','-skip_frame','nokey','-show_entries','frame=best_effort_timestamp_time','-of','json',raw)
 keys=[float(x['best_effort_timestamp_time']) for x in json.loads(keyget).get('frames',[]) if 'best_effort_timestamp_time' in x]
 seek=max([k for k in keys if k<=lo+.000001]+[0.0])
 sl=VIDEO/(a+'.mkv')
 # Transfer only the original compressed source slice with the preceding keyframe; no lossy transcoding.
 ff('-ss',f'{seek:.9f}','-i',raw,'-map','0:v:0','-an','-t',f'{hi-seek+.30:.9f}','-c:v','copy','-map_metadata','-1','-avoid_negative_ts','make_zero',sl)
 out=[]
 for e in items:
  offset=max(0,e['in_seconds']-seek)
  for t in (offset,offset+e['frames']/30-.095):
   assert t>=0
   data=cmd('ffmpeg','-hide_banner','-v','error','-threads','2','-ss',f'{t:.7f}','-i',sl,'-map','0:v:0','-vf','scale=32:18,format=rgb24','-frames:v','1','-threads','1','-f','rawvideo','-')
   if len(data)!=32*18*3:raise ValueError(f'Source cannot decode slot {e["id"]} at {t:.2f}')
  out.append([e['id'],str(sl.relative_to(STATE)),round(offset,9)])
 return out
def main():
 plan=readj('timeline-plan.json');still=readj(PPS)['placement'];vid=readj(VPS)['placement']
 p_signature=readj('native_publish/still-fingerprints.json')
 groups={}
 for e in vid:groups.setdefault(e['source_id'],[]).append(e)
 exceptions=[]
 def maybe(fn,arg):
  try:return fn(arg)
  except Exception as x:
   exceptions.append(str(x));return None
 with ThreadPoolExecutor(max_workers=5) as movies, ThreadPoolExecutor(max_workers=7) as photos:
  pending=[movies.submit(maybe,ingest_video,x) for x in groups.values()]
  list(photos.map(lambda x:maybe(dlstill,x),still))
  videores=[t.result() for t in pending]
 if exceptions:raise RuntimeError('Asset preflight failed: '+str(exceptions))
 run(sys.executable,'native_publish/make_source_stills.py')
 run(sys.executable,'native_publish/h01_build.py')
 run(sys.executable,'native_publish/prepare_plates.py')
 verified=[normstill(e,p_signature) for e in still]
 assert len(vid)==63 and len(still)==57 and len(verified)==57
 files={k:{'file':f,'offset':t} for group in videores for k,f,t in group}
 planids={x['id'] for x in plan['shots']}
 if set(files)!={s['id'] for s in plan['shots'] if s['kind']=='V'}:raise ValueError('Live source set drift')
 writj(STATE/'asset-index.json',{'video':files,'verified_stills':dict(verified),'frames':plan['frame_count'],'fps':30})
 print('Validated all 63 right-trimmed live source windows and 57 exact/perceptual stills.')
if __name__=='__main__':main()
