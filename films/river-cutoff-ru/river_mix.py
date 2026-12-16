"""Final original soundtrack: locked voice, ducked music, quiet audio illustration."""
import argparse, wave, json,subprocess as sp
from pathlib import Path
import numpy as np
from scipy import signal
def score_sfx(plan,voice,out):
 p={a['shot']:a for a in json.load(open(plan))['scenes']}
 with wave.open(str(voice),'rb') as f: r=f.getframerate();n=f.getnframes()
 x=np.zeros((n,2),np.float32)
 rng=np.random.default_rng(692)
 for shot,off,d,level,f in [('r01',0,4.7,.044,(180,2800)),('r24',.07,5.4,.046,(290,2400)),('r25',1.45,3.8,.020,(160,1800)),('r44',.07,4.65,.029,(230,2150))]:
  st=round((p[shot]['start_frame']/30+off)*r); k=min(n-st,round(d*r)); t=np.arange(k)/r
  taper=np.clip(t/.62,0,1)*np.clip((d-t)/1.1,0,1)
  band=signal.butter(2,f,fs=r,btype='bandpass',output='sos')
  for c in range(2):
   z=signal.sosfilt(band,rng.normal(size=k));z/=max(.1,np.max(np.abs(z)))
   x[st:st+k,c]+=z*taper*(.74+.26*np.sin(2*np.pi*(1.9+c*.11)*t+.8))*level
 with wave.open(str(out),'wb') as f:
  f.setparams((2,2,r,0,'NONE','not compressed'));f.writeframes((x*32767).astype('<i2').tobytes())
def main(root,out):
 root=Path(root);out=Path(out);a=root/'audio';v=a/'voice.wav';m=a/'music.wav';e=out.parent/'river-sfx.wav'
 score_sfx(root/'timeline-plan.json',v,e)
 f='[0:a]pan=stereo|c0=c0|c1=c0,asplit=2[voice][side];[1:a]volume=0.11[bed];[bed][side]sidechaincompress=threshold=0.025:ratio=4:attack=24:release=280[duck];[voice][duck][2:a]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.87:level=0:latency=1,aresample=48000[out]'
 sp.run(['ffmpeg','-hide_banner','-v','error','-y','-i',str(v),'-i',str(m),'-i',str(e),'-filter_complex',f,'-map','[out]','-c:a','pcm_s24le',str(out)],check=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('root');p.add_argument('out');q=p.parse_args();main(q.root,q.out)
