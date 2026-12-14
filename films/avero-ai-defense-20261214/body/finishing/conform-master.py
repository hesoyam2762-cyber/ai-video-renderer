"""Conform already rendered pictures against absolute frame numbers. No new imagery is rendered."""
import hashlib,json,math,os,re,subprocess,wave
from pathlib import Path
from itertools import groupby
import numpy as np
ROOT=Path(__file__).resolve().parent
cfg=json.loads((ROOT/'master-plan.json').read_text())
IN=Path(os.environ.get('AVERO_INPUT','inputs')).resolve()
OUT=Path(os.environ.get('AVERO_OUT','output')).resolve();OUT.mkdir(parents=True,exist_ok=True)
WORK=OUT/'conform';WORK.mkdir(exist_ok=True)
FF=['ffmpeg','-hide_banner','-v','error','-y']
def run(args):subprocess.run(list(map(str,args)),check=True)
def get_path(name):
    p=list(IN.rglob(name))
    if len(p)!=1: raise ValueError(f'Expected exactly one {name}; found {len(p)}')
    return p[0]
def probe(p):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(p)]))['streams']
def video(p):
    return next(s for s in probe(p) if s['codec_type']=='video')
def picture_check(p,n):
    v=video(p)
    assert (int(v['nb_frames']),v['width'],v['height'],v['r_frame_rate'])==(n,1920,1080,'30/1'),v
    assert abs(float(v['duration'])-n/30)<.034,v
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(2**20),b''):h.update(b)
    return h.hexdigest()
def concat(paths,dest):
    p=WORK/(dest.stem+'.ffconcat')
    p.write_text("ffconcat version 1.0\n"+"\n".join(f"file '{f.resolve()}'\nduration {n/30:.9f}" for f,n in paths)+"\n")
    run(FF+['-f','concat','-safe','0','-i',p,'-an','-map','0:v:0','-c:v','copy','-video_track_timescale','15360',dest])
def strip(p,dest):
    run(FF+['-i',p,'-map','0:v:0','-an','-c:v','copy','-video_track_timescale','15360',dest])
patch=get_path(cfg['patch']['file'])
patch_map=json.loads(get_path(cfg['patch']['map']).read_text())
assert patch_map['frames']==cfg['patch']['frames'] and patch_map['sha256']==sha(patch)
picture_check(patch,patch_map['frames'])
map_rows=patch_map['frames_manifest']
expect=json.loads((ROOT/'shot-corrections.json').read_text())['edits']
assert [r['frame'] for r in map_rows]==[f for x in expect for a,b in x['shots'] for f in range(a,b)]
idx={r['frame']:j for j,r in enumerate(map_rows)}
segments=[];opening=None
for name,a,b,_run,_artifact,file_name in cfg['artifact_sources']:
    p=get_path(file_name);n=b-a;picture_check(p,n)
    dest=WORK/f'{name}-picture.mp4'
    if a==0: opening=p
    if not any(a<=f<b for f in idx):strip(p,dest)
    else:
        grouped=groupby(range(a,b),key=lambda f:f in idx)
        args=[]; ordered=[]
        for k,g in grouped:
            g=list(g); left,right=(idx[g[0]],idx[g[-1]]+1) if k else (g[0]-a,g[-1]-a+1)
            assert right-left==len(g)
            j=len(ordered); args.append(f'[{int(k)}:v]trim=start_frame={left}:end_frame={right},settb=expr=1/30,setpts=N[p{j}]');ordered.append(f'[p{j}]')
        args.append(''.join(ordered)+f'concat=n={len(ordered)}:v=1:a=0[v]')
        run(FF+['-i',p,'-i',patch,'-filter_complex',';'.join(args),'-map','[v]','-an','-r','30','-c:v','libx264','-preset','medium','-crf','15','-threads','4','-pix_fmt','yuv420p','-video_track_timescale','15360',dest])
    picture_check(dest,n);segments.append((dest,n))
assert sum(n for _,n in segments)==18145 and opening
picture=WORK/'picture.mp4'
concat(segments,picture);picture_check(picture,18145)
voice=get_path('voice.wav')
assert sha(voice)==cfg['voice_sha256']
o=cfg['opening_frames'];n=cfg['frames'];times=n*1600;first=o*1600
# A composed continuous bed, never the temporary per-section preview mixes.
t=np.arange(times-first,dtype=np.float64)/48000
left=np.zeros(len(t),dtype=np.float64)
right=np.zeros_like(left)
for i,f in enumerate((55,65.406,49,58.27,73.416,55,61.735)):
    for st in range(i*13,math.ceil(t[-1])+17,91):
        a,b=max(0,st*48000),min(len(t),(st+19)*48000)
        if b<=a:continue
        z=t[a:b]-st
        env=np.sin(np.pi*np.clip(z/19,0,1))**1.3
        base=np.sin(2*np.pi*f*z+.075*np.sin(2*np.pi*.17*z))
        color=.0038*np.sin(2*np.pi*1.503*f*z)
        left[a:b]+=env*(.0095*base+color)
        right[a:b]+=env*(.0095*base-color*.55)
# Quiet designed accents at selected authored edit marks; never implied to be field sound.
cues=[
    (1934,'tap'),      # Scale visual takes over
    (3786,'air'),      # Queue explanation
    (5067,'paper'),    # Folded citation
    (7707,'paper'),    # Report reconstruction appears
    (9101,'impact'),   # Extreme time, not the average
    (10236,'paper'),   # Page enters
    (10576,'tap'),     # Split permission surfaces
    (14477,'air'),     # Summary assembles
    (16881,'tap'),     # Response surfaces
]
rng=np.random.default_rng(20261214)
for fr,kind in cues:
    k=(fr-o)*1600
    seconds={'tap':.12,'paper':.23,'air':.32,'impact':.26}[kind]
    z=np.arange(round(seconds*48000),dtype=np.float64)/48000
    assert 0<=k and k+len(z)<=len(left)
    window=np.clip(z/.012,0,1)*np.clip((seconds-z)/.035,0,1)
    raw=rng.standard_normal(len(z))
    soft=np.convolve(raw,np.hanning(65)/32,mode='same')
    if kind=='tap':
        accent=.035*np.sin(2*np.pi*580*z)*np.exp(-45*z)
    elif kind=='paper':
        accent=.065*soft*np.sin(np.pi*z/seconds)**2
    elif kind=='air':
        accent=.048*soft*np.sin(np.pi*z/seconds)**2
    else:
        accent=.047*np.sin(2*np.pi*(93*z-48*z*z))*np.exp(-16*z)
    accent*=window
    assert np.max(np.abs(accent))<.08
    left[k:k+len(z)]+=accent*.91
    right[k:k+len(z)]+=accent
env=np.clip(t/.75,0,1)*np.clip((t[-1]-t)/2.0,0,1)
pad=WORK/'body-bed.wav'
with wave.open(str(pad),'wb') as w:
    w.setparams((2,2,48000,0,'NONE','not compressed'))
    w.writeframes((np.stack((left*env,right*env),axis=1)*32767).astype('<i2').tobytes())
mix=WORK/'mix.wav'; body_samples=times-first
graph=(f'[0:a]aresample=48000,atrim=end_sample={first},apad=whole_len={first},asetpts=PTS-STARTPTS[open];'
f'[1:a]atrim=start_sample={o*800}:end_sample={n*800},asetpts=PTS-STARTPTS,aresample=48000,pan=stereo|c0=c0|c1=c0,asplit=2[voice][side];'
f'[2:a][side]sidechaincompress=threshold=0.07:ratio=2:attack=38:release=280[bed];'
f'[voice][bed]amix=inputs=2:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=9,aresample=48000,apad=whole_len={body_samples},atrim=end_sample={body_samples}[body];'
f'[open][body]concat=n=2:v=0:a=1[a]')
run(FF+['-i',opening,'-i',voice,'-i',pad,'-filter_complex',graph,'-map','[a]','-c:a','pcm_s16le',mix])
with wave.open(str(mix),'rb') as m: assert m.getnframes()==times
master=OUT/'AVERO-27-Second-Warning.mp4'
run(FF+['-i',picture,'-i',mix,'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',master])
picture_check(master,n)
ma=next(s for s in probe(master) if s['codec_type']=='audio')
assert ma['channels']==2 and int(ma['sample_rate'])==48000 and abs(float(ma['duration'])-n/30)<.04,ma
def opening_proof(path,frames):
    raw=subprocess.check_output(FF+['-threads','3','-i',str(path),'-map','0:v:0','-frames:v',str(frames),'-f','framemd5','-'])
    return [l.split(b',')[-1].strip() for l in raw.splitlines() if not l.startswith(b'#')]
assert opening_proof(opening,1783)==opening_proof(master,1783), 'Approved opener pixels changed'
run(FF+['-xerror','-i',master,'-f','null','-'])
# Write English subtitles from verified words, with tame phone-width lines.
records=json.loads(get_path('words.json').read_text())
assert records['voice_sha256']==cfg['voice_sha256']
rows=[x for x in records['words'] if isinstance(x.get('start'),(int,float)) and isinstance(x.get('end'),(int,float))]
def timecode(t):
    m=round(t*1000)
    return f'{m//3600000:02}:{m//60000%60:02}:{m//1000%60:02},{m%1000:03}'
def nice(s):
    s=re.sub(r"\b(ai|tts|it|mfa)\b",lambda m:m.group().upper() if m.group()!='it' else m.group(),s)
    s=s.replace('crowdstrike','CrowdStrike').replace('anthropic','Anthropic').replace('google','Google').replace('reuters','Reuters')
    return s[:1].upper()+s[1:]
def subtitles():
    import textwrap
    groups=[]; cur=[]
    for r in rows:
        new=cur+[r]
        if cur and (r['start']-cur[-1]['end']>.74 or r['end']-cur[0]['start']>5.0 or len(' '.join(x['word'] for x in new))>73):groups.append(cur);cur=[]
        cur.append(r)
    if cur:groups.append(cur)
    out=[]
    for i,words in enumerate(groups,1):
        next_start=groups[i][0]['start'] if i<len(groups) else n/30
        aa=words[0]['start'];bb=min(next_start,max(words[-1]['end'],aa+.68))
        if bb<=aa:continue
        txt='\n'.join(textwrap.wrap(nice(' '.join(x['word'] for x in words)),width=40))
        out.append(f'{i}\n{timecode(aa)} --> {timecode(bb)}\n{txt}\n')
    return '\n'.join(out)
(OUT/'AVERO-27-Second-Warning.en.srt').write_text(subtitles(),encoding='utf-8')
# Five semantic chapters. Time-based re-encoding is only for phone delivery; master is unchanged.
parts=[]
for i,(a,b) in enumerate(zip(cfg['releases'],cfg['releases'][1:]),1):
    output=OUT/f'AVERO-27-Second-Warning-Part-{i:02}.mp4'
    span=(b-a)/30
    vb=max(480,int(15900*8/span)-116)
    common=FF+['-i',master,'-ss',f'{a/30:.9f}','-t',f'{span:.9f}','-c:v','libx264','-preset','medium','-threads','4','-pix_fmt','yuv420p','-b:v',f'{vb}k','-passlogfile',WORK/f'pass{i}']
    run(common+['-map','0:v:0','-an','-pass','1','-f','mp4',os.devnull])
    run(common+['-map','0:v:0','-map','0:a:0','-pass','2','-c:a','aac','-b:a','112k','-movflags','+faststart',output])
    picture_check(output,b-a);assert output.stat().st_size<20*1024**2
    pa=next(s for s in probe(output) if s['codec_type']=='audio')
    assert pa['channels']==2 and abs(float(pa['duration'])-span)<.08,pa
    run(FF+['-xerror','-i',output,'-f','null','-'])
    parts.append(dict(number=i,first=a,end_exclusive=b,bytes=output.stat().st_size,sha256=sha(output)))
(OUT/'master-verification.json').write_text(json.dumps(dict(master_sha256=sha(master),frames=n,ranges_only='conform',real_moving_footage_frames=cfg['nat_live_frames'],sound_cues=[dict(frame=fr,kind=kind) for fr,kind in cues],parts=parts),indent=2))
