"""Small pre-production sequences around every key editorial claim and a whole-film shot contact sheet."""
import hashlib,sys,json,subprocess,pathlib,wave
from PIL import Image,ImageDraw
E,M,O=map(pathlib.Path,sys.argv[1:])
O.mkdir(exist_ok=True,parents=True)
S=json.loads((M/'plan.json').read_text())
cmd=lambda *s,**kw:subprocess.run(s,check=True,**kw)
samples=[(13.7,17.92,'fsc'),(45,50.7,'independent-evidence'),(147.95,151.8,'identity-share'),(243.5,249.58,'uk-periods'),(309.633333+23,309.633333+28.6,'visa-denominator'),(309.633333+99.26,309.633333+104.51,'actual-screen-track'),(309.633333+138.48,309.633333+144.70,'permission'),(309.633333+251.62,309.633333+257.5,'callback')]
for i,(a,b,n) in enumerate(samples):
  temp=O/f'{n}-silent.mp4';out=O/f'{n}.mp4'
  cmd('python',str(E/'compositor.py'),str(M/'plan.json'),str(M),str(round(a*30)),str(round(b*30)-1),str(temp))
  cmd('ffmpeg','-v','error','-y','-i',str(temp),'-ss',f'{round(a*30)/30:.9f}','-i',str(M/'body-audio.wav'),'-vf','scale=640:360','-c:v','libx264','-preset','veryfast','-threads','2','-c:a','aac','-shortest',str(out))
  temp.unlink()
# Whole-film: one selected frame of each underlying shot, for source, scope and repetition review.
from compositor import Source,draw
import cv2,numpy as np
n=28
for j in range(0,len(S),n):
 sub=S[j:j+n]
 contact=Image.new('RGB',(960,144*7),(25,23,42))
 dw=ImageDraw.Draw(contact)
 for k,s in enumerate(sub):
  a,b=s['first'],s['last']
  f=round((b-a)*.64)
  frame=np.zeros((1080,1920,3),dtype=np.uint8)
  frame[:]=s.get('background_bgr',[37,22,23])
  for l in s['layers']:
   src=Source(l['source'],M);draw(frame,src,l,f+l.get('time_offset',0));src.close()
  zz=Image.fromarray(cv2.cvtColor(cv2.resize(frame,(240,135),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB))
  x,y=k%4*240,k//4*144
  contact.paste(zz,(x,y));dw.text((x+1,y+132),f'{(1719+a)/30:8.2f}s  {s["category"]}',fill='#ffffff')
 contact.save(O/f'whole-film-{j//n+1}.jpg',quality=90)
