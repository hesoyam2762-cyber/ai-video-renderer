"""Private structural edit: all sourced/animated material explicit, no unfilled room sent."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageFont,ImageDraw
import json,subprocess,hashlib
P=Path('edit/rough')
P.mkdir(exist_ok=True)
t=json.loads(Path('approved/words.json').read_text())
N=round(t['duration_seconds']*30)
# Tracks not yet in assembled review. No placeholder regarded as real video.
rows=[
(0,132,'edit/opener/00-wheel-slip.mp4',0,'Авторская схема: пробуксовка'),
(925,1556,'edit/route/08-three-actions.mp4',0,'Авторская схема: тень, объезд, остановка'),
(1780,1914,'media/samples/autonav-terrain.mp4',4,'NASA/JPL-Caltech • навигационная камера + телеметрия'),
(2889,3189,'media/samples/first-autonav.mp4',2,'NASA/JPL-Caltech • первые навигационные кадры'),
(3841,4139,'media/expanded-dsn/dish-flat.mp4',2,'NASA/JPL-Caltech • наземная антенна DSN'),
(4210,4405,'edit/radio/03-time-delay.mp4',0,'Авторская схема: время в пути'),
(8336,8608,'edit/stereo/04-stereo-vision.mp4',0,'Авторская схема: стереозрение'),
(12928,13112,'edit/width/05-width-envelope.mp4',0,'Авторская схема: ширина машины'),
(13112,13276,'media/expanded/cadre-obstacle.mp4',.4,'NASA/JPL-Caltech • CADRE, земное испытание'),
(13276,13461,'media/samples/boulder.mov',4,'NASA/JPL-Caltech • визуализация телеметрии'),
(14269,14534,'edit/drop/02-wheel-drop.mp4',0,'Авторская схема: провал под колесом'),
(15920,16004,'media/hd-tests/spirit-boulder.gif',1,'Архив NASA/JPL/Cornell/USGS • Spirit, серия кадров'),
(18122,18381,'edit/odom/06-matching-features-v2.mp4',0,'Авторская схема: сопоставление признаков'),
(22546,22724,'media/samples/pinpoint.mp4',2,'NASA/JPL-Caltech • визуализация локализации'),
(25123,25190,'media/hd-tests/percy-shadow.mp4',6,'NASA/JPL-Caltech • изменение освещения'),
(30950,31051,'media/clip-review/earth-rockyard.mp4',4.4,'NASA/JPL-Caltech • испытание на Земле'),
(34769,34936,'media/clip-review/earth-lab.mp4',1,'NASA/JPL-Caltech • сборочный стенд'),
(34936,35113,'media/hd-tests/percy-first-earth.mp4',16,'NASA/JPL-Caltech • испытание Perseverance на Земле'),
(35113,35315,'media/expanded/cadre-cleanroom.mp4',.05,'NASA/JPL-Caltech • CADRE, автономный заезд на Земле'),
]
ft='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
c=Image.new('RGB',(960,540),(10,22,32));d=ImageDraw.Draw(c)
d.text((80,170),'АВЕРО  /  ВНУТРЕННИЙ МОНТАЖ',font=ImageFont.truetype(ft,25),fill=(150,205,237))
d.text((80,230),'Кадр ещё не выбран',font=ImageFont.truetype(ft,48),fill=(245,244,238))
d.text((80,303),'Не использовать как готовую версию',font=ImageFont.truetype(ft,22),fill=(200,202,199))
plate=P/'not-placed.png'
if not plate.exists():c.save(plate)
for group in ('assigned-fast','assigned-hd'):
 approved_inputs=Path('edit',group,'assignments.json')
 if approved_inputs.is_file():
  for a in json.loads(approved_inputs.read_text()):
   rows.append(tuple(a[:4])+('',))
rf=Path('edit/plan/07-plan-and-actual.mp4')
if rf.is_file():
 rows.append((26882,27266,str(rf),0,'Авторская схема: план и факт'))
rows.sort(key=lambda t:t[0])

seq=[];prev=0
for lo,hi,path,inpt,tag in rows:
 if not Path(path).exists():continue
 assert lo>=prev and hi<=N
 if lo>prev:seq.append((prev,lo,str(plate),0,'',True))
 seq.append((lo,hi,path,inpt,tag,False))
 prev=hi
if prev<N:seq.append((prev,N,str(plate),0,'',True))
def run(q):
 i,(lo,hi,filename,offset,title,still)=q
 asset=Path(filename)
 key=hashlib.sha256(repr((filename,asset.stat().st_size,asset.stat().st_mtime_ns,hi-lo,offset,title,still)).encode()).hexdigest()[:18]
 out=P/f'cached-{key}.mp4'
 if out.exists():
  try:
   cached_frames=int(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=nb_frames','-of','csv=p=0',str(out)],stderr=subprocess.DEVNULL))
   if cached_frames==hi-lo:return out.name
  except (ValueError,subprocess.CalledProcessError):pass
 cmd=['ffmpeg','-hide_banner','-nostdin','-v','error','-y']
 cmd+=['-loop','1','-framerate','30','-i',filename] if still else ['-ss',str(offset),'-i',filename]
 vf="scale=w='min(iw,960)':h='min(ih,540)':force_original_aspect_ratio=decrease,pad=960:540:(ow-iw)/2:(oh-ih)/2:color=0x111823,setsar=1,fps=30,tpad=stop_duration=0.1:stop_mode=clone"
 if title and not title.startswith('Авторская'):
  vf+=f",drawtext=fontfile={ft}:text='{title}':fontsize=16:fontcolor=white:box=1:boxcolor=black@0.76:boxborderw=9:x=32:y=h-45"
 cmd+=['-vf',vf,'-frames:v',str(hi-lo),'-an','-threads','2','-c:v','libx264','-preset','ultrafast','-crf','25','-pix_fmt','yuv420p',str(out)]
 subprocess.run(cmd,check=True)
 frames=int(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=nb_frames','-of','csv=p=0',str(out)]))
 assert frames==hi-lo,(i,frames,hi-lo)
 return out.name
with ThreadPoolExecutor(max_workers=5) as w: paths=list(w.map(run,enumerate(seq)))
(P/'join.txt').write_text(''.join(f"file '{x}'\n" for x in paths))
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i',str(P/'join.txt'),'-i','approved/voice.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','112k','-af','apad','-shortest',str(P/'internal-structural-next.mp4')],check=True)
(P/'internal-structural-next.mp4').replace(P/'internal-structural.mp4')
(Path('edit/rough')/'placements.json').write_text(json.dumps({'coverage_is_provisional':True,'frame_count':N,'visual_slots':seq,'placed_frames':sum(hi-lo for lo,hi,_,_,_,still in seq if not still)},ensure_ascii=False,indent=2))
