#!/usr/bin/env python3
"""Check all frame ranges and assemble the approved opening and full 1080p picture."""
import json,shlex,subprocess as sp,sys
from pathlib import Path
plan=json.loads(Path(sys.argv[1]).read_text())
d=Path(sys.argv[2]).resolve(); intro=Path(sys.argv[3]).resolve()
n=plan['total_frames']; opening=plan['intro_frames'];out=Path('output').resolve()
out.mkdir(exist_ok=True)
def run(*a):sp.run(a,check=True)
def probe(p):
    z=sp.check_output(('ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames,avg_frame_rate,width,height','-of','json',str(p)))
    return json.loads(z)['streams'][0]
def check(p,count,w=1920,h=1080):
    a=probe(p)
    assert (int(a['nb_frames']),a['avg_frame_rate'],a['width'],a['height'])==(count,'30/1',w,h),(p,a)
check(intro,opening)
clips=[intro]
for i in range(20):
    k=f'{i:02}'; left=max(opening,n*i//20);right=n*(i+1)//20
    candidates=list((d/'repaired').rglob(f'vis-{k}.mp4'))+list((d/'initial').rglob(f'vis-{k}.mp4'))
    assert candidates,f'Missing range {k}'
    p=candidates[0]; a=json.loads(p.with_suffix('.json').read_text())
    assert (a['first_frame'],a['last_frame'],a['frames'])==(left+1,right,right-left),(p,a,left,right)
    check(p,right-left);clips.append(p)
fmt=lambda f:f'{f/30:.9f}'
tmp=Path('concat-plan.txt').resolve()
tmp.write_text(''.join(f'file {shlex.quote(str(p))}\nduration {fmt(int(probe(p)["nb_frames"]))}\n' for p in clips))
def ff(*a):run('ffmpeg','-hide_banner','-loglevel','error','-y',*a)
master=out/'AI Toys - AVERO 09 - 1080p.mp4'
ff('-f','concat','-safe','0','-i',str(tmp),'-i','master-sound.wav','-map','0:v:0','-map','1:a:0','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-fps_mode','cfr','-r','30','-frames:v',str(n),'-c:a','aac','-b:a','192k','-movflags','+faststart',str(master))
check(master,n)
firsts={1:0}
for shot in plan['shots']:firsts.setdefault(shot['scene'],shot['start_frame'])
marks=[firsts[i] for i in (1,6,11,16,21)]+[n]
reports=[]
for i,(l,r) in enumerate(zip(marks,marks[1:]),start=1):
    p=out/f'AI Toys - Part {i} of 5.mp4'
    max_video=max(530000,int(19*1024**2*8/((r-l)/30)-105000))
    ff('-ss',fmt(l),'-i',str(master),'-t',fmt(r-l),'-vf','scale=960:540:flags=lanczos','-c:v','libx264','-preset','veryfast','-b:v',str(max_video),'-maxrate',str(max_video),'-bufsize',str(2*max_video),'-pix_fmt','yuv420p','-r','30','-frames:v',str(r-l),'-c:a','aac','-b:a','88k','-movflags','+faststart',str(p))
    check(p,r-l,960,540)
    assert p.stat().st_size<20*1024**2,(p,p.stat().st_size)
    reports.append({'file':p.name,'start_frame':l,'end_frame_exclusive':r,'bytes':p.stat().st_size})
(out/'picture-validation.json').write_text(json.dumps({'fps':30,'total_frames':n,'master_bytes':master.stat().st_size,'parts':reports},indent=2))
