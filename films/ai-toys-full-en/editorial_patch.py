#!/usr/bin/env python3
"""Cut in source-verified pictures without touching the 30 fps dialogue clock."""
import concurrent.futures as cf, json, os, shlex, subprocess as sp, sys
from pathlib import Path
src=Path(sys.argv[1]).resolve(); d=Path('editorial').resolve(); d.mkdir(exist_ok=True)
o=Path('output').resolve(); o.mkdir(exist_ok=True)
N=22239; fps=30
font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
# Exact timeline windows, rationalized to 30 fps. Stock never depicts a described test or product.
# Stock licenses verified individually; fetch the provider, do not redistribute source assets.
cues=[
 (30.50,36.40,42122,0.10,'ILLUSTRATIVE PACKAGING'),
 (64.50,71.80,10390,0.40,'ILLUSTRATIVE FOOTAGE'),
 (146.10,151.80,'pirg',0,'PIRG EDUCATION FUND  /  TROUBLE IN TOYLAND 2026'),
 (203.60,210.50,42169,0.40,'ILLUSTRATIVE PLAY  /  NOT RESEARCH FOOTAGE'),
 (272.00,278.60,10471,0.60,'ILLUSTRATIVE PLAY  /  NOT RESEARCH FOOTAGE'),
 (291.60,298.50,10466,0.40,'ILLUSTRATIVE FOOTAGE'),
 (346.30,351.90,4553,1.30,'ILLUSTRATIVE HOME FOOTAGE'),
 (561.60,565.60,43344,1.30,'ILLUSTRATIVE HOME FOOTAGE'),
 (662.00,667.20,2300,0.50,'ILLUSTRATIVE UNBOXING'),
 (736.80,741.30,'callback',0,'') ]
spn=lambda ss: f'{ss/30:.9f}'
def run(*a):sp.run(a,check=True)
def ff(*a):run('ffmpeg','-hide_banner','-loglevel','error','-y',*a)
def probe(p,entry):
 return sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream='+entry,'-of','csv=p=0',str(p)],text=True).strip()
def text_file(name,text):
 p=d/name;p.write_text(text);return p
def draw(txt,y,size,color,spacing=0):
 return ('drawtext=fontfile='+font+':textfile='+str(txt)+f':x=112:y={y}:fontsize={size}:fontcolor={color}:line_spacing={spacing}:fix_bounds=1')
def fetch(code):
 path=d/f'{code}.mp4'
 run('curl','-fLsS','--retry','3','--max-time','60',f'https://assets.mixkit.co/videos/{code}/{code}-720.mp4','-o',str(path))
 return path
with cf.ThreadPoolExecutor(max_workers=5) as pool:
 raw=dict(zip([x[2] for x in cues if isinstance(x[2],int)],pool.map(fetch,[x[2] for x in cues if isinstance(x[2],int)])))
# An exact, short quotation from the named source, legible at phone size.
# Source: https://pirg.org/edfund/resources/trouble-in-toyland-2026/
title=text_file('headline.txt','WE TESTED SEVEN\nTOYS ON THE MARKET.')
scope=text_file('scope.txt','Report excerpt  /  Not a finding about every toy or child')
credit=text_file('credit.txt','U.S. PIRG EDUCATION FUND  /  TROUBLE IN TOYLAND 2026')
spans=[]
cursor=0
for lo,hi,kind,seek,label in cues:
 l=round(lo*fps); r=round(hi*fps)
 assert cursor<l<r<=N
 spans.extend([(cursor,l,'base',0,''),(l,r,kind,seek,label)])
 cursor=r
if cursor<N:spans.append((cursor,N,'base',0,''))
def make(item):
 i,(l,r,kind,seek,label)=item; n=r-l
 f=d/f'cut-{i:02d}.mp4'
 enc=('-map','0:v:0','-an','-frames:v',str(n),'-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-video_track_timescale','30000','-threads','2')
 norm='fps=30,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1'
 if kind=='base':
  ff('-ss',spn(l),'-i',str(src),*enc,str(f))
 elif kind=='pirg':
  filters='drawbox=x=112:y=210:w=156:h=12:color=0xec946b:t=fill,'+draw(credit,123,36,'0x8dd3d5')+','+draw(title,288,104,'0xfff2d8',22)+','+draw(scope,835,35,'0xfff2d8')
  ff('-f','lavfi','-i','color=c=0x143540:s=1920x1080:r=30','-vf',filters,*enc,str(f))
 elif kind=='callback':
  freeze=d/'teddy-portrait.png'
  ff('-ss','28.50','-i',str(src),'-frames:v','1','-vf','crop=1088:612:812:190,scale=1920:1080',str(freeze))
  ff('-loop','1','-framerate','30','-i',str(freeze),'-vf','zoompan=z=1.018+on*0.00019:x=iw/2-iw/zoom/2:y=ih*0.48-ih/zoom/2:d=1:s=1920x1080:fps=30',*enc,str(f))
 else:
  cap=text_file(f'cover-{i}.txt',label)
  filt=norm+',drawbox=x=0:y=959:w=1920:h=121:color=0x10232e@0.91:t=fill,'+draw(cap,992,31,'0xfff0d7')
  ff('-ss',f'{seek:.4f}','-i',str(raw[kind]),'-vf',filt,*enc,str(f))
 assert int(probe(f,'nb_frames'))==n,(f,n)
 return f,n
with cf.ThreadPoolExecutor(max_workers=2) as pool: vis=list(pool.map(make,enumerate(spans)))
concat=d/'cuts.txt'; concat.write_text(''.join(f'file {shlex.quote(str(f))}\nduration {spn(n)}\n' for f,n in vis))
master=o/'AI Toys - AVERO 09 - 1080p.mp4'
ff('-f','concat','-safe','0','-i',str(concat),'-i',str(src),'-map','0:v:0','-map','1:a:0','-c','copy','-video_track_timescale','30000','-movflags','+faststart',str(master))
assert int(probe(master,'nb_frames'))==N
def fp(path,frame):
 return sp.check_output(['ffmpeg','-hide_banner','-loglevel','error','-ss',spn(frame),'-i',str(path),'-map','0:v:0','-frames:v','1','-vf','scale=32:18,format=gray','-f','rawvideo','-'])
for (l,r,kind,seek,label),(clip,n) in zip(spans,vis):
 k=n//2
 a,b=fp(master,l+k),fp(clip,k)
 assert len(a)==len(b)==576 and sum(abs(x-y) for x,y in zip(a,b))/576<6,(l,r,kind)
marks=[0,4555,8576,13557,17931,N]
def part(i):
 l,r=marks[i-1:i+1]
 p=o/f'AI Toys - Part {i} of 5.mp4'
 br=max(530000,int(18*1024**2*8/((r-l)/30)-105000))
 ff('-ss',spn(l),'-i',str(master),'-t',spn(r-l),'-vf','scale=960:540:flags=lanczos','-c:v','libx264','-preset','veryfast','-b:v',str(br),'-maxrate',str(br),'-bufsize',str(2*br),'-pix_fmt','yuv420p','-r','30','-frames:v',str(r-l),'-c:a','aac','-b:a','88k','-movflags','+faststart','-threads','2',str(p))
 assert int(probe(p,'nb_frames'))==r-l and p.stat().st_size<20*1024**2
 return {'file':p.name,'start_frame':l,'end_frame_exclusive':r,'bytes':p.stat().st_size}
with cf.ThreadPoolExecutor(max_workers=2) as pool: parts=list(pool.map(part,range(1,6)))
(o/'picture-validation.json').write_text(json.dumps({'frames':N,'fps':30,'timed_visual_revisions':len(cues),'parts':parts},indent=2))
