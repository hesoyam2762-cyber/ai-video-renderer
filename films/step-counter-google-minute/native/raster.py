from composite import *
import argparse
p=argparse.ArgumentParser()
p.add_argument('a',type=int);p.add_argument('b',type=int);p.add_argument('out');x=p.parse_args()
assert 0<=x.a<x.b<=1800, x
t=Cut()
with subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-filter_threads','1','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-bf','0','-g','45','-video_track_timescale','90000',x.out],stdin=subprocess.PIPE) as w:
 try:
  for f in range(x.a,x.b):w.stdin.write(t.get(f).tobytes())
 finally:w.stdin.close();t.close()
 if w.wait()!=0:raise Exception('video encoder error')
v=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=nb_frames,r_frame_rate,width,height','-of','json',x.out]))['streams'][0]
assert v['r_frame_rate']=='30/1' and int(v['nb_frames'])==x.b-x.a and v['width']==1920 and v['height']==1080,v
print(x.a,x.b,v)
