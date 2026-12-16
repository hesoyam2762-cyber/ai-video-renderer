"""Generate and mix original meaning-driven accents against the locked AVERO audio."""
import argparse,hashlib,json,math,subprocess,re,wave
from pathlib import Path
import numpy as np
from collections import Counter
FS=48000
SHOTS=[
 ('b003','quarter','mechanical',.145,-25,0.42,'Price plate seats against the glass after the amount cue.'),
 ('b008','uploaded','glass',.39,-31,-.34,'The glass boundary shifts as the uploaded claim is questioned.'),
 ('b064','headlines','material',.38,-28,.39,'Paper turns in the real cutaway; not a new news event.'),
 ('b068','tiny','air',.46,-30,.31,'The camera starts moving out from the fixed specimen landmark.'),
 ('b073','stitched','reverse',.39,-32,-.17,'Build into the moment the graphic section plane aligns with the image.'),
 ('b078','petabytes','low',.27,-27,.37,'A single low accent when the data magnitude lands.'),
 ('b157','keyhole','decay',.63,-32,.63,'The research keyhole eases away into quiet.'),
]
def SHA(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def ramp(x):return np.clip(x,0,1)
def band(a,fs,f0,f1):
 z=np.fft.rfft(a); ff=np.fft.rfftfreq(len(a),1/fs)
 v=np.exp(-.5*((ff-(f0+f1)/2)/((f1-f0)/2))**2)
 return np.fft.irfft(z*v,n=len(a))
def sound(kind,d,seed):
 n=int(FS*d);t=np.arange(n)/FS;u=t/d;gen=np.random.default_rng(seed)
 noise=gen.standard_normal(n)
 if kind=='mechanical':
  s=band(noise,FS,900,4500)*np.exp(-t*48)*.55
  s+=np.sin(2*np.pi*620*t)*np.exp(-t*77)*.28
 elif kind=='glass':
  s=(np.sin(2*np.pi*1767*t)*.46+np.sin(2*np.pi*2573*t)*.24+np.sin(2*np.pi*3411*t)*.09)*np.exp(-t*10.4)
 elif kind=='material':
  b=band(noise,FS,1200,4700)
  s=b*np.sin(np.pi*u)**1.85*(.62+.38*np.sin(2*np.pi*19*t)**2)
 elif kind=='air':
  low=band(noise,FS,350,1460);hi=band(noise,FS,1180,3890)
  s=(low*(1-u)+hi*u)*np.sin(np.pi*u)**2
 elif kind=='reverse':
  s=band(noise,FS,350,1670)*ramp(u/.92)**2*ramp((1-u)/.15)
 elif kind=='low':
  s=(np.sin(2*np.pi*(79*t-23*t*t))*.76+.22*np.sin(2*np.pi*122*t))*np.exp(-t*14.5)
 elif kind=='decay':
  s=(np.sin(2*np.pi*534*t)*.20+np.sin(2*np.pi*903*t)*.24+band(noise,FS,330,1500)*.20)*np.exp(-t*7)
 else: raise ValueError(kind)
 s=s*ramp(t/.008)*ramp((d-t)/.043)
 return s/max(.000001,float(np.max(np.abs(s))))
def build():
 p=Path('timeline-plan.json')
 j=json.load(p.open());N=j['frame_count']*FS//30
 assert j['frame_count']==28089
 info=json.load(open('audio/words.json'));words=info['words']
 assert SHA('audio/voice.wav')==info['voice_sha256']=='c1563d938219ad5795ad7614a8717589a6ce624b313811bdc09998bbbb1151dd'
 assert SHA('audio/music.wav')=='7d790afabe01c1d822d74c6da7ce9aabf821e4745a61cfc280a10ee15604062a'
 slots={s['id']:s for s in j['shots']}
 S=np.zeros((N,2),dtype=np.int16);ledger=[]
 for i,(k,word,kind,d,gain,delta,note) in enumerate(SHOTS):
  s=slots[k];st=s['start_frame']/30;ed=s['end_frame']/30
  xs=[w for w in words if w.get('start') is not None and st-.14<=w['start']<=ed+.04 and re.sub('[^a-z]','',w['word'])==word]
  if k=='b068' and xs: tx=xs[0]['start']
  elif xs:tx=xs[0]['start']
  else:
   v=s.get('secondary') or s['anchor'];tx=v.get('at_second',v.get('frame',s['start_frame'])/30)
  tt=max(st+.03,min(ed-.16,tx+delta))
  at=round(tt*30);ix=at*FS//30
  raw=sound(kind,d,29901+i*31)*10**(gain/20)
  pan=[-.14,.24,-.18,.22,.07,-.15,.22][i]
  left=np.round(raw*32767*math.sqrt((1-pan)/2)).astype(np.int16)
  right=np.round(raw*32767*math.sqrt((1+pan)/2)).astype(np.int16)
  S[ix:ix+len(raw),0]+=left;S[ix:ix+len(raw),1]+=right
  ledger.append({'shot':k,'effect':kind,'frame':at,'seconds':round(at/30,5),'duration_seconds':d,'peak_before_pan_dbfs':gain,'spoken_cue':xs[0]['word'] if xs else (s.get('secondary') or s['anchor']).get('word'),'visual_reason':note})
 with wave.open('audio/foley.wav','wb') as f:
  f.setparams((2,2,FS,N,'NONE','not compressed'));f.writeframes(S.astype('<i2').tobytes())
 # Original narration stays on its exact tape. A separate side-chain ducks the original score, not the speech.
 graph=(" [0:a]aresample=48000,aformat=channel_layouts=stereo,volume=1.09,asplit=2[voice][side];"
        " [1:a]aresample=48000,aformat=channel_layouts=stereo,volume=.12[bed];"
        " [bed][side]sidechaincompress=threshold=.024:ratio=4.5:attack=18:release=245:makeup=1[ducked];"
        " [2:a]aresample=48000,aformat=channel_layouts=stereo[fx];"
        f" [voice][ducked][fx]amix=inputs=3:duration=first:normalize=0,alimiter=limit=.83:attack=4:release=80:level=0:latency=1,apad=whole_len={N},atrim=end_sample={N},asetpts=N/SR/TB[mix]")
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i','audio/voice.wav','-i','audio/music.wav','-i','audio/foley.wav','-filter_complex',graph,'-map','[mix]','-c:a','pcm_s16le','audio/mix-locked.wav'],check=True)
 with wave.open('audio/mix-locked.wav','rb') as f:assert f.getnframes()==N
 out={'locked_plan_sha256':SHA(p),'voice_sha256':SHA('audio/voice.wav'),'music_sha256':SHA('audio/music.wav'),'output_sha256':SHA('audio/mix-locked.wav'),'frames':j['frame_count'],'fps':30,'audio_sample_rate':FS,'audio_samples':N,'channels':2,'cue_track':ledger,'check_notes':'Original sound effects. Voice unchanged. Voice-led score, sparse transparent timing accents.'}
 Path('edit_audio/final-audio-edl.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
 print('Audio frame count:',N,'effects:',len(ledger),flush=True)
if __name__=='__main__':build()
