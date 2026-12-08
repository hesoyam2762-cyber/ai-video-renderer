"""Private structural edit: all sourced/animated material explicit, no unfilled room sent."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageFont,ImageDraw
import json,subprocess
P=Path('edit/rough')
P.mkdir(exist_ok=True)
t=json.loads(Path('approved/words.json').read_text())
N=round(t['duration_seconds']*30)
# Tracks not yet in assembled review. No placeholder regarded as real video.
rows=[
(0,132,'edit/opener/00-wheel-slip.mp4',0,'Авторская схема: пробуксовка'),
(1780,1914,'media/samples/autonav-terrain.mp4',4,'NASA/JPL-Caltech • навигационная камера + телеметрия'),
(2889,3189,'media/samples/first-autonav.mp4',2,'NASA/JPL-Caltech • первые навигационные кадры'),
(4210,4405,'edit/radio/03-time-delay.mp4',0,'Авторская схема: время в пути'),
(8336,8608,'edit/stereo/04-stereo-vision.mp4',0,'Авторская схема: стереозрение'),
(13276,13461,'media/samples/boulder.mov',4,'NASA/JPL-Caltech • визуализация телеметрии'),
(14269,14534,'edit/drop/02-wheel-drop.mp4',0,'Авторская схема: провал под колесом'),
(22546,22724,'media/samples/pinpoint.mp4',2,'NASA/JPL-Caltech • визуализация локализации'),
(30950,31051,'media/clip-review/earth-rockyard.mp4',4.4,'NASA/JPL-Caltech • испытание на Земле'),
(34769,34936,'media/clip-review/earth-lab.mp4',1,'NASA/JPL-Caltech • сборочный стенд'),
]
ft='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
c=Image.new('RGB',(960,540),(10,22,32));d=ImageDraw.Draw(c)
d.text((80,170),'АВЕРО  /  ВНУТРЕННИЙ МОНТАЖ',font=ImageFont.truetype(ft,25),fill=(150,205,237))
d.text((80,230),'Кадр ещё не выбран',font=ImageFont.truetype(ft,48),fill=(245,244,238))
d.text((80,303),'Не использовать как готовую версию',font=ImageFont.truetype(ft,22),fill=(200,202,199))
plate=P/'not-placed.png';c.save(plate)
seq=[];prev=0
for lo,hi,path,inpt,tag in rows:
 if not Path(path).exists():continue
 assert lo>=prev and hi<=N
 if lo>prev:seq.append((prev,lo,str(plate),0,'',True))
 seq.append((lo,hi,path,inpt,tag,False))
 prev=hi
if prev<N:seq.append((prev,N,str(plate),0,'',True))
def run(q):
 i,(lo,hi,filename,offset,title,still)=q; out=P/f'{i:03}.mp4'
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
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i',str(P/'join.txt'),'-i','approved/voice.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','112k','-af','apad','-shortest',str(P/'internal-structural.mp4')],check=True)
(Path('edit/rough')/'placements.json').write_text(json.dumps({'coverage_is_provisional':True,'frame_count':N,'visual_slots':seq,'placed_frames':sum(hi-lo for lo,hi,_,_,_,still in seq if not still)},ensure_ascii=False,indent=2))
