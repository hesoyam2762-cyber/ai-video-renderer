"""Cut frame-verified candidate media into intervals taken from the locked narration track."""
from pathlib import Path
import subprocess,json,shlex
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
P=Path('edit/assigned')
P.mkdir(exist_ok=True)
V=Path('media/parallel-reviewed'); S=Path('media/selected-stills')
def mp(source):return str(next(p for p in V.glob(source+'.*') if p.suffix in ('.mp4','.m4v','.webm','.gif')))
def photo(source):return str(next(p for p in S.glob(str(source)+'.*') if p.suffix in ('.jpg','.png')))
# Each shot below stays in the internal cut pending the final asset/picture review.
items=[
('earth-slip',132,277,mp('buggy-stuck'),3.6,'Земной пример • Vadim Mishin / Pexels','example motion'),
('orbit-context',5753,6031,photo(26726),0,'NASA/JPL-Caltech/University of Arizona • HiRISE','external still'),
('surrounding-slope',6341,6593,photo(26373),0,'NASA/JPL-Caltech/ASU/MSSS • снимок с поверхности','external still'),
('pretty-stereo',8891,9152,photo(24746),0,'NASA/JPL-Caltech/ASU/MSSS • стереоанаглиф','derived still'),
('actual-rock',9152,9325,photo(25658),0,'NASA/JPL-Caltech • камень Betty’s Rock','external still'),
('stone-field',12418,12539,photo(25963),0,'NASA/JPL-Caltech/ASU/MSSS • поле валунов','external still'),
('wheel-macro',12775,12928,photo(24429),0,'NASA/JPL-Caltech • колесо марсохода','external still'),
('slippery-tracks',14792,15008,photo(26379),0,'NASA/JPL-Caltech • следы колёс на подъёме','external still'),
('bench-spin',17238,17411,mp('bench-wheel'),25,'NASA/JPL-Caltech • Curiosity, испытание колёс','example motion'),
('spirit-wheel-in-sand',18381,18561,mp('spinning'),68,'NASA/JPL-Caltech • Spirit, испытание на Земле','example motion'),
('original-track-view',19496,19808,photo(25171),0,'NASA/JPL-Caltech • следы на поверхности','external still'),
('different-light',20106,20366,photo(22071),0,'NASA/JPL-Caltech • тени, марсоход Opportunity','external still'),
('nadirmap',22896,23059,photo(26704),0,'NASA/JPL-Caltech • склейка навигационных снимков','derived still'),
('planning-room',23965,24215,mp('percy-drive-team'),13.5,'NASA/JPL-Caltech/ASU/MSSS • планирование проезда','physical motion'),
('control-screens',28361,28625,mp('cassini-control'),7,'NASA/JPL-Caltech • ЦУП миссии Cassini, пример','example motion'),
('range-course',30698,30950,mp('stunt-double'),31,'NASA/JPL-Caltech • стенд Curiosity, испытание на Земле','example motion'),
('trial-wheel',32707,32902,mp('sandbox'),38,'NASA/JPL-Caltech • колесо Spirit в песке, земной опыт','example motion'),
('final-slip',39832,39997,mp('percy-slip'),1,'NASA/JPL-Caltech • съёмка Navcam, последовательность кадров','captured sequence'),
]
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
