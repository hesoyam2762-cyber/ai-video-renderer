"""Assemble the locked edit, with no transitions that change the narration clock."""
import argparse, concurrent.futures, hashlib, io, json, os, shutil, subprocess as sp
from pathlib import Path
from PIL import Image,ImageDraw
from river_inframe import annotate_still,video_title,fnt
from render_g import main as render_graphic
def j(p):return json.load(open(p))
def sha(f):
 with open(f,'rb') as r:return hashlib.file_digest(r,'sha256').hexdigest()
def ff(*xs):return ['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-filter_threads','2',*map(str,xs)]
def probe(p):
 return json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,nb_frames,duration','-of','json',str(p)]))['streams'][0]
def fetch(url,out):
 if not out.exists():
  tmp=out.with_suffix(out.suffix+'.tmp')
  sp.run(['curl','-fLsS','--max-time','170','--retry','2','--retry-delay','2','-o',str(tmp),url],check=True)
  tmp.rename(out)
def fonts():
 try:return fnt(60,True).path
 except:return '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def dump(o,p): p.write_text(json.dumps(o,indent=2,ensure_ascii=False)+'\n')
def main(root,out,local,limit):
 root=root.resolve();out=out.resolve();out.mkdir(parents=True,exist_ok=True)
 src=out/'source';src.mkdir(exist_ok=True)
 clips=out/'clips';clips.mkdir(exist_ok=True)
 v={a['shot']:a for a in j(root/'footage-placement.json')['placements']}
 p={a['shot']:a for a in j(root/'stills-placement.json')['placements']}
 x=j(root/'visual_transitions.json')
 q=j(root/'timeline-plan.json')
 impact={s['shot']:s for s in q['scenes']}
 plan=q['scenes'] if not limit else [impact[a] for a in limit.split(',')]
 def still_path(shot):
  a=p[shot]; d=root/a['local']; fallback=src/d.name
  if d.exists(): return d
  fetch(a['media_url'],fallback)
  if sha(fallback)!=a['sha256']:raise ValueError(f'Changed archive asset: {shot}')
  return fallback
 def render(s):
  shot=s['shot'];n=s['end_frame']-s['start_frame'];target=clips/(shot+'.mp4')
  if target.exists() and int(probe(target).get('nb_frames',0))!=n:target.unlink()
  codec=['-an','-frames:v',str(n),'-c:v','libx264','-threads','2','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-video_track_timescale','30000','-movie_timescale','30000']
  if s['kind']=='V':
   a=v[shot]; ident=a['source_id'].split('-')[-1]; f=root/'footage'/(ident+'.mp4')
   if not local or not f.exists():
    f=src/(ident+'.mp4');fetch(a['media_url'],f)
   m=probe(f)
   if not target.exists():
    filt=['fps=30','scale=1920:1080:force_original_aspect_ratio=increase','crop=1920:1080','setsar=1']
    for i,(t,sz,bx,by,on,col) in enumerate(video_title(shot,a['caption'])):
     tfile=clips/(shot+f'-{i}.txt');tfile.write_text(t)
     filt.append(f"drawtext=fontfile={fonts()}:textfile={tfile}:fontcolor={col}:fontsize={sz*1.5}:x={bx*1.5}:y={by*1.5}:shadowcolor=0x102842@0.95:shadowx=2:shadowy=3:alpha='clip((t-{on})/0.28,0,1)'")
    sp.run(ff('-ss',a['source_start_seconds'],'-i',f,'-map','0:v:0','-vf',','.join(filt),*codec,target),check=True)
   source=dict(source_id=a['source_id'],source_url=a['source_page'],license=a['license'],credit='Pexels, licensed source '+ident,sha256=sha(f),native_size=[m['width'],m['height']],placed_size=[min(1920,m['width']),min(1080,m['height'])],origin='external_video')
  elif s['kind']=='P':
   a=p[shot]; f=still_path(shot); tr=x.get(shot,{})
   if not target.exists():
    pre=still_path(tr['from']) if tr.get('type')=='fixed_map_wipe' else None
    if pre:
     run=sp.Popen(ff('-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-vf','scale=1920:1080:flags=lanczos,setsar=1',*codec,target),stdin=sp.PIPE)
     encode=lambda i:(lambda b:(i.save(b,'JPEG',quality=93),b.getvalue())[1])(io.BytesIO())
     last=encode(annotate_still(a,f))
     try:
      for i in range(n):
       t=min(1.,i/max(1,tr['frames']-1)); z=t*t*(3-2*t)
       run.stdin.write(last if z>=1 else encode(annotate_still(a,f,previous=pre,wipe=z)))
     finally:
      run.stdin.close()
      if run.wait():raise ValueError(f'Still transition render failed {shot}')
    else:
     img=clips/(shot+'.jpg');annotate_still(a,f).save(img,quality=95)
     sp.run(ff('-loop','1','-framerate','30','-i',img,'-vf','scale=1920:1080:flags=lanczos,setsar=1',*codec,target),check=True)
   source=dict(source_id=a['source_id'].lower(),source_url=a['media_url'],license=a['rights'],credit=a['caption'],sha256=sha(f),native_size=[a['width'],a['height']],placed_size=[min(1428,a['width']),min(1080,a['height'])],origin='external_still')
  else:
   if not target.exists():render_graphic(shot,n,str(target))
   source=None
  if int(probe(target)['nb_frames'])!=n:raise ValueError(f'Incorrect cut length {shot} expected {n}')
  return shot,source
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e:
  data={}
  for k,o in e.map(render,plan):
   data[k]=o;print('verified clip',k,flush=True)
 if limit:return
 concat=out/'concat.txt'
 concat.write_text(''.join(f"file '{clips/(s['shot']+'.mp4')}'\nduration {(s['end_frame']-s['start_frame'])/30:.9f}\n" for s in plan))
 picture=out/'visual.mp4'
 sp.run(ff('-f','concat','-safe','0','-i',concat,'-c','copy','-movflags','+faststart',picture),check=True)
 if int(probe(picture)['nb_frames'])!=q['frame_count']:raise ValueError('Edited frames drifted')
 def frame_pts(p):
  packets=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_packets','-show_entries','packet=pts','-of','json',str(p)]))['packets']
  return sorted(int(p['pts']) for p in packets)
 wanted=list(range(0,q['frame_count']*1000,1000))
 before=frame_pts(picture)
 if before!=wanted:
  first=next((i for i,(a,b) in enumerate(zip(before,wanted)) if a!=b),None)
  print(f'Normalizing packet timestamps for the locked frame sequence; first deviation at frame {first}',flush=True)
  raw=out/'unretimed.mp4'
  picture.rename(raw)
  sp.run(ff('-i',raw,'-map','0:v:0','-vf','settb=expr=1/30000,setpts=N*1000','-fps_mode','passthrough',
   '-an','-c:v','libx264','-threads','3','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',
   '-video_track_timescale','30000','-movie_timescale','30000','-movflags','+faststart',picture),check=True)
  raw.unlink()
 if frame_pts(picture)!=wanted or int(probe(picture)['nb_frames'])!=q['frame_count']:
  raise ValueError('Locked cut frame count or uniform timestamps changed; refusing master')
 timing=j(root/'audio'/'words.json')['words']
 cuts=[]
 for a in plan:
  shot=a['shot']; word=timing[a['idx']]
  u=dict(id=shot,kind={'V':'external_video','P':'external_still','G':'motion'}[a['kind']],start_frame=a['start_frame'],end_frame=a['end_frame'],anchors=[dict(frame=a['start_frame'],word_index=a['idx'],word=word['word'])],what_viewer_sees=a['purpose'],why_this_matches=a['design']+' '+a['spoken'],visual_signature='river-story-'+shot)
  if data[shot]:u['sources']=[data[shot]]
  if a['kind']=='G':u['motion']=dict(method='layered_2_5d',motion_signature=shot+'-river-motion',design_id=shot+'-river-design',layers=['relief-bed','water-plane','light-and-callouts'])
  cuts.append(u)
 dump(dict(schema=1,fps=30,frame_count=q['frame_count'],shots=cuts),out/'shot-plan.json')
 dump(dict(visual_sha256=sha(picture),plan_sha256=sha(out/'shot-plan.json'),words_sha256=sha(root/'audio'/'words.json')),out/'manifest-hashes.json')
 # Source-independent delivery of inspectable beginning, middle, and ending frames for every scene.
 qc=out/'qc';qc.mkdir(exist_ok=True)
 for i,a in enumerate(plan):
  shot=a['shot'];n=a['end_frame']-a['start_frame']
  for j0,fraction in enumerate((.09,.51,.88)):
   sp.run(ff('-ss',n/30*fraction,'-i',clips/(shot+'.mp4'),'-vf','scale=384:216','-frames:v','1','-threads','1',qc/(shot+f'-{j0}.jpg')),check=True)
 for z in range(0,len(plan),8):
  im=Image.new('RGB',(1152,8*235),'#142943');d=ImageDraw.Draw(im)
  for index,a in enumerate(plan[z:z+8]):
   for f in range(3):im.paste(Image.open(qc/(a['shot']+f'-{f}.jpg')),(f*384,index*235))
   d.text((9,index*235+218),f"{a['shot']} | {a['start_frame']/30:.2f}–{a['end_frame']/30:.2f}",fill='white')
  im.crop((0,0,1152,min(8,len(plan)-z)*235)).save(out/(f'review-{z//8}.jpg'),quality=87)
 print('Locked visual',sha(picture),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('output',type=Path);p.add_argument('--local-preview',action='store_true');p.add_argument('--only');a=p.parse_args();main(a.root,a.output,a.local_preview,a.only)
