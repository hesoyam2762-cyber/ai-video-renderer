"""Cut frame-verified candidate media into intervals taken from the locked narration track."""
from pathlib import Path
import subprocess,json,shlex
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
P=Path('edit/assigned-hd')
P.mkdir(exist_ok=True)
V=Path('media/parallel-reviewed'); S=Path('media/selected-stills')
def mp(source):return str(next(p for p in V.glob(source+'.*') if p.suffix in ('.mp4','.m4v','.webm','.gif')))
def photo(source):return str(next(p for p in S.glob(str(source)+'.*') if p.suffix in ('.jpg','.png')))
# Each shot below stays in the internal cut pending the final asset/picture review.
items=[['ipex-real-obstacle', 27266, 27560, 'media/strict-cuts/ipex-rock.mp4', 107.2, 'NASA KSC • IPEx, наземное испытание', 'example motion'],
 ['viper-wheel', 38842, 39061, 'media/strict-cuts/viper-broll.mp4', 139.9, 'NASA Glenn • VIPER, земное испытание', 'example motion'],
 ['scarecrow-traction',
  33446,
  33581,
  'media/strict-cuts/scarecrow-traction.mp4',
  1.8,
  'NASA/JPL-Caltech • Scarecrow, проверка сцепления',
  'example motion']]
def work(x):
 key,lo,hi,src,start,cite,kind=x; out=P/f'{key}.mp4'
 if out.exists():
  try:
   n=int(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=nb_frames','-of','csv=p=0',str(out)],stderr=subprocess.DEVNULL))
   if n==hi-lo:return [lo,hi,str(out),0,cite,kind,src,start]
  except (ValueError,subprocess.CalledProcessError):pass
 cmd=['ffmpeg','-hide_banner','-nostdin','-v','error','-y']
 if kind.endswith('still'):
  f=P/f'{key}-native-fit.png'
  if not f.exists():
   with Image.open(src) as im:
    im.thumbnail((1920,956)); im.convert('RGB').save(f)
  cmd+=['-loop','1','-framerate','30','-i',str(f)]
 else:
  cmd+=['-ss',str(start),'-i',src]
 # Fit source without enlarging it. Differently shaped sources retain their original framing.
 vf="scale=w='min(iw,1920)':h='min(ih,956)':force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(994-ih)/2:color=0x101b23,setsar=1,fps=30,tpad=stop_duration=0.15:stop_mode=clone"
 if kind.endswith('still'):
  vf=vf.replace('fps=30','fps=30')
 ft='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
 vf+=f",drawtext=fontfile={ft}:text='{cite}':fontsize=25:fontcolor=white:x=56:y=h-63"
 cmd+=['-vf',vf,'-frames:v',str(hi-lo),'-an','-threads','2','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',str(out)]
 try:
  subprocess.run(cmd,check=True)
  n=int(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=nb_frames','-of','csv=p=0',str(out)]))
  assert n==hi-lo,(n,hi-lo)
  print(key,'rendered',n,flush=True)
  return [lo,hi,str(out),0,cite,kind,src,start]
 except Exception as e:
  print(key,'not placed',e,flush=True)
with ThreadPoolExecutor(max_workers=5) as w:a=list(w.map(work,items))
(P/'assignments.json').write_text(json.dumps([x for x in a if x],ensure_ascii=False,indent=2))
