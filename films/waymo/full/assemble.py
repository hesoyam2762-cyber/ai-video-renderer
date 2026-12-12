from pathlib import Path
import json,math,subprocess,sys
w=Path('work'); p=Path('chunks'); out=Path('result');out.mkdir(exist_ok=True)
d=json.loads((w/'full-timeline.json').read_text()); n=d['frame_count']
def run(*a,read=False):
 if read:return subprocess.check_output(a)
 subprocess.run(a,check=True)
def ff(*a):return run('ffmpeg','-nostdin','-v','error','-y',*a)
def count(path):return int(run('ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','default=nk=1:nw=1',str(path),read=True))
assert count(w/'approved.mp4')==759
ff("-i",str(w/"approved.mp4"),"-map","0:v:0","-c","copy",str(w/"approved-video.mp4"))
lines=[f"file '{(w/'approved-video.mp4').resolve()}'\n"]
csv=sorted(p.glob('range-*.csv'));assert len(csv)==20
for i,f in enumerate(csv,1):
 j,a,b=map(int,f.read_text().strip().split(','))
 assert j==i and a==max(759,n*(j-1)//20) and b==n*j//20
 assert count(f.with_suffix('.mp4'))==b-a
 lines.append(f"file '{f.with_suffix('.mp4').resolve()}'\n")
lst=p/'concat.txt';lst.write_text(''.join(lines))
target=out/'AVERO-Waymo.mp4'
ff('-f','concat','-safe','0','-i',str(lst),'-i',str(w/'locked-mix.wav'),'-map','0:v:0','-map','1:a:0','-vf','setpts=N/(30*TB)','-r','30','-fps_mode','cfr','-frames:v',str(n),'-t',str(n/30),'-c:v','libx264','-threads','4','-preset','fast','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',str(target))
assert count(target)==n
ff('-xerror','-i',str(target),'-map','0:v','-map','0:a','-f','null','-')
# Five semantic chapters (hook + reporting, evidence, recalls, people, safeguards & verdict).
ends=[0,4283,8633,12222,15960,n]
for i,(l,h) in enumerate(zip(ends,ends[1:]),1):
 sec=(h-l)/30; kb=int((19.1*1024*1024*8)/(1000*sec)-91)
 part=out/f'AVERO-Waymo-{i:02}-of-05.mp4'
 base=['-ss',str(l/30),'-i',str(target),'-t',str(sec),'-frames:v',str(h-l),'-c:v','libx264','-preset','fast','-b:v',f'{kb}k','-pix_fmt','yuv420p','-passlogfile',str(out/f'pass{i}')]
 ff(*base,'-pass','1','-an','-f','null','-')
 ff(*base,'-pass','2','-c:a','aac','-b:a','80k','-movflags','+faststart',str(part))
 assert count(part)==h-l and part.stat().st_size<20*1024*1024,part
