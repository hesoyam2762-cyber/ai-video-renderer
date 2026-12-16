import os,sys,json,subprocess as sp,hashlib,math
from pathlib import Path
from collections import OrderedDict
from functools import lru_cache
import cv2,numpy as np
from PIL import Image,ImageChops,ImageStat
from fx_engine import *
cv2.setNumThreads(1)
class Decoder:
 def __init__(self):
  self.index=json.loads(Path('prepared/index.json').read_text());self.readers={}; self.last={}
 def __call__(self,k,t):
  rec=self.index[k];f=max(0,round((t-rec['origin'])*30))
  if k not in self.readers:
   self.readers[k]=cv2.VideoCapture(rec['path']); assert self.readers[k].isOpened(),rec
  cap=self.readers[k]
  item=self.last.get(k)
  if item is not None and item[0]==f:return item[1]
  pos=int(cap.get(cv2.CAP_PROP_POS_FRAMES)); maxn=round(cap.get(cv2.CAP_PROP_FRAME_COUNT))
  if maxn>0:f=min(f,maxn-1)
  if f!=pos:
   if f>pos and f-pos<=5:
    for _ in range(f-pos):assert cap.grab(),(k,pos,f)
   else:cap.set(cv2.CAP_PROP_POS_FRAMES,f)
  ok,mat=cap.read()
  if not ok:
   cap.set(cv2.CAP_PROP_POS_FRAMES,max(0,f-1))
   ok,mat=cap.read(); assert ok,(k,f,t,rec)
  im=Image.fromarray(cv2.cvtColor(mat,cv2.COLOR_BGR2RGB))
  self.last[k]=(f,im)
  return im
rd=Decoder()
if sys.argv[1]=='smoke':
 out=Path('native-smoke');out.mkdir(exist_ok=True)
 for i in [0,1,2,4,5,8,11,13,16,19,21,23,27,34,35,37,43,44,46,49,51]:
  t=T[i]; f=t['start']+int((t['end']-t['start'])*.72)
  im=frame_at(f,rd,640,360);im.save(out/f'{i:02}.jpg',quality=91)
 assert ImageChops.difference(frame_at(0,rd,640,360),frame_at(9,rd,640,360)).getbbox()
 print('Native photo, font, video and SVG preflight: OK')
 sys.exit()
r=next(o for o in json.loads(Path('render-ranges.json').read_text()) if o['id']==sys.argv[1]);W,H=1920,1080
out=Path('clips');out.mkdir(exist_ok=True)
def write_chunk(a,b,p):
 if p.exists():
  try:
   u=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=nb_frames','-of','json',str(p)]));assert int(u['streams'][0]['nb_frames'])==b-a;return
  except Exception:p.unlink()
 t=p.with_suffix('.tmp.mp4')
 cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','20','-maxrate','2350k','-bufsize','3600k','-pix_fmt','yuv420p','-g','60','-keyint_min','1','-sc_threshold','35','-video_track_timescale','90000','-movflags','+faststart',str(t)]
 job=sp.Popen(cmd,stdin=sp.PIPE)
 try:
  for f in range(a,b):
   im=frame_at(f,rd,W,H);job.stdin.write(im.tobytes())
 finally:job.stdin.close()
 if job.wait():raise RuntimeError('ffmpeg failed')
 t.replace(p)
 print('durable chunk',a,b,p.name,flush=True)
files=[]
for a in range(r['a'],r['b'],210):
 b=min(r['b'],a+210); p=out/f"{r['id']}_{a:04}_{b:04}.mp4";write_chunk(a,b,p);files.append(p.name)
(out/f"{r['id']}.json").write_text(json.dumps({**r,'chunks':files},indent=2))
