import os,sys,subprocess,json,argparse,bisect
from pathlib import Path
from PIL import Image
from cuts import *
plan=json.loads((P/'visual-plan.json').read_text())
shots=plan['shots']; bounds=[s['start_frame'] for s in shots]
video=json.loads((P/'video-sources.json').read_text())
def exact_source(id,i, prepared=True):
 # prepared data is one overscan-safe high-quality copy per shot, plus input headroom
 v=video[id]
 if prepared:
  path=P/'assets/prep'/f'{id}.mkv'; t=i/30
 else:
  path=P/'assets/video'/f'{id}.mp4'; t=v['start']+i/30
 s=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-threads','2','-ss',f'{t:.7f}','-i',str(path),'-frames:v','1','-an','-vcodec','png','-f','image2pipe','-'])
 return Image.open(io.BytesIO(s)).convert('RGB')
def stage(f,source=None):
 shot=shots[bisect.bisect_right(bounds,f)-1];i=shot['id'];a=shot['start_frame']
 if shot['kind']=='video':
  if source is None:source=exact_source(i,source_frame(i,f,a),False)
  source=source_post(i,source,f)
  im=base(i,f,source)
 elif shot['kind']=='still':
  im=base(i,f)
  if i=='s09' and f>=742:
   cf=source_post(i,picture(i),f)
   c,b,focus,variant=LAY[i];im=sheet(c);cut(im,cf,b,focus,variant)
 else:im=base(i,f)
 return fx(ov(im,i,f,a),i,f)
def decode_plates(id):
 path=P/'assets/prep'/f'{id}.mkv'
 info=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','json',path]))['streams'][0]
 w,h=info['width'],info['height']; n=w*h*3
 # Read frames as needed and cache only a small window, not a whole clip.
 p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-threads','2','-i',str(path),'-threads','2','-an','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
 count=-1; shelf={}
 def get(i):
  nonlocal count
  while i>count:
   raw=p.stdout.read(n)
   if len(raw)!=n: raise RuntimeError(f'{id} missing frame {i} after {count}')
   count+=1
   shelf[count]=Image.frombytes('RGB',(w,h),raw)
   if count-10 in shelf:del shelf[count-10]
  return shelf[i]
 return p,get
def close_source(proc):
 # A frame decoder can block writing a full pipe if this range ends mid-shot.
 proc.stdout.close()
 if proc.poll() is None:proc.terminate()
 try:proc.wait(timeout=4)
 except subprocess.TimeoutExpired:
  proc.kill();proc.wait()
def render(a,b,out):
 cmd=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-video_size',f'{W}x{H}','-framerate','30','-i','-','-an','-threads','3','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-bf','0','-g','900','-sc_threshold','0','-video_track_timescale','90000','-movflags','+faststart']
 k=[f'{(j-a)/30:.7f}' for j in plan['chapter_boundaries'] if a<j<b]
 if k:cmd+=['-force_key_frames',','.join(k)]
 cmd.append(out)
 p=subprocess.Popen(cmd,stdin=subprocess.PIPE);sub=None;get=None; prev=None
 try:
  for f in range(a,b):
   s=shots[bisect.bisect_right(bounds,f)-1];i=s['id']
   if i!=prev:
    if sub:close_source(sub);sub=None;get=None
    if s['kind']=='video':sub,get=decode_plates(i)
    prev=i
   raw=get(source_frame(i,f,s['start_frame'])) if get else None
   p.stdin.write(stage(f,raw).tobytes())
 finally:
  if sub:close_source(sub)
  p.stdin.close()
 if p.wait()!=0:raise RuntimeError('video encoder failed')
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--frame',type=int);a.add_argument('--start',type=int);a.add_argument('--end',type=int);a.add_argument('--out',required=True);p=a.parse_args()
 if p.frame is not None:stage(p.frame).save(p.out)
 else:render(p.start,p.end,p.out)
