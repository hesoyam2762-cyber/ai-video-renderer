import os,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from check_placement import make,ids,P,render_sample
audio=Path('audio/voice.wav')
keys=['b057','b068','b073','b079','b116']
fps=10
root=Path('/tmp/mind-o/motion');root.mkdir(exist_ok=True)
for k in keys:
 s=ids[k];start=s['start_frame']/30
 duration=(s['end_frame']-s['start_frame'])/30
 cue=max(0.0,min(duration-.35,s['planned_overlays'][0]['time_seconds']-start))
 T=min(max(0,cue-.53),max(0,duration-2.6))
 L=min(3.35,duration-T)
 count=int(L*fps)
 def f(i):
  t=T+i/fps
  im,coverage=render_sample(k,t,duration,cue,100+i)
  return im.tobytes()
 cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','640x360','-framerate',str(fps),'-i','-','-ss',str(start+T),'-i',str(audio),'-map','0:v:0','-map','1:a:0','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','96k','-shortest',str(root/f'{k}-proof.mp4')]
 enc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 with ThreadPoolExecutor(max_workers=5) as pool:
  for rgb in pool.map(f,range(count)):enc.stdin.write(rgb)
 enc.stdin.close();assert enc.wait()==0,k
 print(k,count,'frames',flush=True)
