from pathlib import Path
from subprocess import run,check_output
import json,sys,math
w=Path('work'); c=Path('chunks');o=Path('result');o.mkdir(exist_ok=True)
d=json.loads((w/'timeline.json').read_text());n=d['frames'];p=d['parts'];tick=lambda f:f'{f/30:.7f}'
def call(*args):run(list(args),check=True)
def frames(f):return int(check_output(['ffprobe','-v','error','-select_streams','v:0','-count_packets','-show_entries','stream=nb_read_packets','-of','default=nk=1:nw=1',str(f)]))
def ff(*args):call('ffmpeg','-nostdin','-v','error','-y',*args)
vid=o/'AVERO-Gemini-full.mp4';original=w/'approved.mp4'
assert frames(original)==882
files=sorted(c.glob('range-*.csv'));assert len(files)==20
segments=[original.resolve()]
for j,f in enumerate(files):
 i,a,b=map(int,f.read_text().split(','))
 assert (i,a,b)==(j+1,max(882,n*j//20),n*(j+1)//20)
 s=f.with_suffix('.mp4').resolve();assert frames(s)==b-a
 segments.append(s)
(w/'chunks.txt').write_text(''.join(f"file '{x}'\n" for x in segments))
ff('-f','concat','-safe','0','-i',str(w/'chunks.txt'),'-i',str(original),'-i',str(w/'voice.wav'),'-i',str(w/'bed.wav'),'-filter_complex',
   '[1:a]aresample=48000,atrim=end=29.4,asetpts=PTS-STARTPTS[oa];[2:a]aresample=48000,atrim=start=29.4,asetpts=PTS-STARTPTS,pan=stereo|c0=c0|c1=c0[v];[3:a]atrim=start=29.4,asetpts=PTS-STARTPTS[b];[v][b]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.93:level=false:latency=true[x];[oa][x]concat=n=2:v=0:a=1,apad[out]',
   '-map','0:v:0','-map','[out]','-vf','setpts=N/(30*TB)','-r','30','-fps_mode','cfr','-frames:v',str(n),'-t',tick(n),'-c:v','libx264','-threads','4','-preset','veryfast','-crf','18','-g','60','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',str(vid))
assert frames(vid)==n
ff('-xerror','-i',str(vid),'-f','null','-')
for i,(a,b) in enumerate(zip(p,p[1:]),1):
 obj=o/f'AVERO-Gemini-{i:02d}-of-05.mp4'
 ff('-ss',tick(a),'-i',str(vid),'-t',tick(b-a),'-frames:v',str(b-a),'-c:v','libx264','-threads','4','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',str(obj))
 assert frames(obj)==b-a
 for f in [obj]:
  t=json.loads(check_output(['ffprobe','-v','error','-show_streams','-of','json',str(f)]))['streams'];assert len(t)==2 and t[1]['codec_type']=='audio' and abs(float(t[1]['duration'])-float(t[0]['duration']))<.10
print('exact assembled master and 5 real English-audio parts:',p)
