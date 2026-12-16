"""Stage 7 proof across each significant cut with the locked voice, not a local full render."""
import io,json,math,os,subprocess,sys
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageFilter
from concurrent.futures import ThreadPoolExecutor
P=Path('/tmp/mind-fx')
R=Path.cwd()
sys.path[:0]=[str(R/'graphics'),str(R/'overlays'),str(R/'edit_fx')]
from opening_scenes import SCENES as a
from networks import SCENES as b
from insects import SCENES as c
from human_lab import SCENES as e
from memory import SCENES as f
from identity import SCENES as g
from inside_frame import RENDERERS,optics
from timeline_fx import *
SCENES=a|b|c|e|f|g
S=json.load(open('timeline-plan.json'))['shots'];A={s['id']:s for s in S}
L={p['id']:p for p in json.load(open('live-edl.json'))['placement']}
I={p['id']:p for p in json.load(open('still-layer/still-edl.json'))['placement']}
F=json.load(open('edit_fx/fx-edl.json'));fx={x['incoming']:x for x in F['effected_cuts']}
voice=Path('audio/voice.wav')
words=json.load(open('audio/words.json'))['words']
os.environ['XDG_CACHE_HOME']='/tmp/avero-font-cache'
cache=P/'proof';cache.mkdir(parents=True,exist_ok=True)
def svg(s,p):
 p.write_text(s)
 v=subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-i',str(p),'-vf','scale=640:360,format=rgba','-frames:v','1','-c:v','png','-threads','1','-f','image2pipe','-'])
 return Image.open(io.BytesIO(v)).convert('RGBA')
def srcv(k,t):
 file=P/'vid'/f'{k}.src'
 if not file.is_file():raise RuntimeError('missing media '+k)
 p=L[k];t=p['in_seconds']+source_fraction(k,t/((p['end_frame_exclusive']-p['start_frame'])/30))*((p['end_frame_exclusive']-p['start_frame'])/30)
 pattern={'study_left_panel_crop':'crop=444:444:0:0,scale=640:360:force_original_aspect_ratio=decrease,pad=640:360:(ow-iw)/2:(oh-ih)/2',
          'contain_warm_neutral':'scale=640:360:force_original_aspect_ratio=decrease,pad=640:360:(ow-iw)/2:(oh-ih)/2'}
 vf=pattern.get(p['fit'],'scale=640:360:force_original_aspect_ratio=increase,crop=640:360')
 v=subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-threads','2','-ss',str(t),'-i',str(file),'-map','0:v:0','-vf',vf,'-frames:v','1','-c:v','png','-threads','1','-f','image2pipe','-'])
 return Image.open(io.BytesIO(v)).convert('RGBA')
def overlayopt(k,t,d,c,base):
 o=optics(k,t,d,c)
 scale=o['scale'];px,py=(x/3 for x in o['pivot'])
 if scale!=1:
  base=base.transform((640,360),Image.Transform.AFFINE,(1/scale,0,px-px/scale,0,1/scale,py-py/scale),Image.Resampling.BICUBIC)
 if 'front_patch' in o:
  x0,y0,x1,y1=[int(x/3) for x in o['front_patch']]
  a=base.crop((x0,y0,x1,y1));m=Image.new('L',a.size);z=ImageDraw.Draw(m);z.rounded_rectangle((4,4,a.width-4,a.height-4),radius=6,fill=220);m=m.filter(ImageFilter.GaussianBlur(2.2));px,py=o['front_shift']
  base.paste(a,(x0+int(px/3),y0+int(py/3)),m)
 return base
def source_frame(k,t,key):
 s=A[k];d=(s['end_frame']-s['start_frame'])/30;t=max(0,min(d-1/30,t));cue=s['start_frame']/30
 if s['kind']=='G':
  c={w['word']:w['start']-cue for w in words if w.get('start') is not None and cue<=w['start']<cue+d}
  return svg(SCENES[k](t,d,c),cache/f'{key}-g.svg')
 if s['kind']=='V':base=srcv(k,t)
 else:
  z=I[k];img=Image.open(P/'stills'/z['media_path']).convert('RGBA')
  if z['fit']=='contain_preserve_original' or k=='b109':
   fg=ImageOps.contain(img,(640,360));base=Image.new('RGBA',(640,360),'#12263d');base.paste(fg,((640-fg.width)//2,(360-fg.height)//2))
  else:base=ImageOps.fit(img,(640,360),method=Image.Resampling.LANCZOS)
 if k in RENDERERS:
  c=max(.0,min(d-.35,s['planned_overlays'][0]['time_seconds']-cue))
  base=overlayopt(k,t,d,c,base)
  base=Image.alpha_composite(base,svg(RENDERERS[k](t,d,c),cache/f'{key}-ov.svg'))
 return base
def one(e):
 k=e['incoming'];prev=e['outgoing'];s=A[k];r=A[prev];d=(s['end_frame']-s['start_frame'])/30;pr=(r['end_frame']-r['start_frame'])/30
 ts=[-.26,-.04,0,(e['length_frames']-1)/60,e['length_frames']/30+.11,min(d-.04,.68)]
 res=[]
 outgoing=source_frame(prev,pr-1/30,k+'-prev')
 for i,t in enumerate(ts):
  if t<0:z=source_frame(prev,pr+t,k+f'discrete{i}')
  else:
   a=source_frame(k,t,k+f'discrete{i}')
   z=composite(a,outgoing,e['effect'],min(1.0,(t*30+1)/e['length_frames']))
  res.append(z.convert('RGB'))
 return e,ts,res
with ThreadPoolExecutor(max_workers=5) as pool:
 results=list(pool.map(one,F['effected_cuts']))
for start in range(0,len(results),6):
 b=results[start:start+6];im=Image.new('RGB',(965,108*len(b)),'#202b42');dr=ImageDraw.Draw(im)
 for i,(e,ts,imgs) in enumerate(b):
  y=i*108;dr.text((7,y+3),f"{e['outgoing']} → {e['incoming']} {e['effect']} · lock {e['frame']}",fill='white')
  for j,im0 in enumerate(imgs):im.paste(im0.resize((160,90)),(j*160,y+16))
 im.save(cache/f'stitch-QC-{start//6}.jpg',quality=84)
out={"affected_cuts":len(results),"both_sides_probed":sum(len(r[-1]) for r in results),"audio_cue_windows":[]}
for e,ts,r in results:
 t=e['frame']/30
 ws=[w['word'] for w in words if w.get('start') is not None and t-.40<=w['start']<=t+.49]
 out['audio_cue_windows'].append({'cut_frame':e['frame'],'left_right_words':ws})
def proof_motion(k):
 e=fx[k];prev=e['outgoing'];s=A[k];r=A[prev];d=(r['end_frame']-r['start_frame'])/30;z=(s['end_frame']-s['start_frame'])/30
 t0=max(-1.35,-d+.03);t1=min(1.35,z-.033)
 n=int((t1-t0)*10);assert n>10
 last=source_frame(prev,d-1/30,k+'-motion-late')
 cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','640x360','-framerate','10','-i','-','-ss',str(e['frame']/30+t0),'-i',str(voice),'-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','96k','-shortest',str(cache/f'{k}-transition-proof.mp4')]
 enc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 def f(i):
  t=t0+i/10
  if t<0:return source_frame(prev,d+t,k+f'-motion{i}').convert('RGB').tobytes()
  a=source_frame(k,t,k+f'-motion{i}')
  return composite(a,last,e['effect'],min(1,(t*30+1)/e['length_frames'])).tobytes()
 with ThreadPoolExecutor(max_workers=4) as pool:
  for rgb in pool.map(f,range(n)):enc.stdin.write(rgb)
 enc.stdin.close();assert enc.wait()==0,k
 return n
out['motion_with_voice']={k:proof_motion(k) for k in ('b019','b069','b081','b103','b144','b158')}
Path('edit_fx/fx-qa.json').write_text(json.dumps(out,indent=2)+'\n')
print(f"{out['affected_cuts']} special cuts, {out['both_sides_probed']} probes, {len(out['motion_with_voice'])} transition proofs with real speech")
