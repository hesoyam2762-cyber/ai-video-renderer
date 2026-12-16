"""Frame-locked, original short cues plus the tested voice and continuous score."""
import sys,wave,subprocess
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
SR=48000;N=1528*1600
# Cue amplitudes and stereo pan are specified independently of voice. Every cue follows an action.
C=[(197,'whoosh'),(351,'reverse'),(374,'paper'),(419,'click'),(522,'thump'),(606,'click'),(693,'glass'),(747,'whoosh'),(867,'paper'),(932,'whoosh'),(970,'reverse'),(1066,'glass'),(1101,'thump'),(1264,'paper'),(1310,'click'),(1508,'space')]
def ff(*a):subprocess.run(['ffmpeg','-nostdin','-v','error','-y',*a],check=True)
def write(path,a):
 with wave.open(str(path),'wb') as w:
  w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes())
def make(out):
 v=np.zeros((N,2));rng=np.random.default_rng(108)
 for f,k in C:
  nn=round(SR*{'whoosh':.38,'reverse':.45,'thump':.22,'click':.071,'paper':.25,'glass':.39,'space':.50}[k]); t=np.arange(nn)/SR
  noise=rng.normal(0,1,nn);tma=np.minimum(t/.009,1)*np.minimum((t[-1]-t)/.014,1);tau=2*np.pi
  if k=='whoosh':y=.030*noise*np.sin(np.pi*t/t[-1])**2+.031*np.sin(tau*(210*t+930*t*t))*np.sin(np.pi*t/t[-1])**2
  if k=='reverse':y=.026*noise*(t/t[-1])**2+.028*np.sin(tau*(300*t+650*t*t))*(t/t[-1])**2
  if k=='thump':y=.09*np.sin(tau*(82*t-32*t*t))*np.exp(-22*t)
  if k=='click':y=.09*np.sin(tau*1530*t)*np.exp(-80*t)+.042*noise*np.exp(-95*t)
  if k=='paper':y=.043*noise*np.exp(-13*t)*(.55+.45*np.cos(tau*10*t))
  if k=='glass':y=.059*(np.sin(tau*1411*t)+.39*np.sin(tau*1887*t))*np.exp(-14*t)
  if k=='space':y=.038*(np.sin(tau*243*t)+.41*np.sin(tau*487*t))*np.exp(-8*t)
  j=f*1600-(nn if k=='reverse' else 0); j=max(0,j); n=min(nn,N-j); y=(y*tma)[:n]
  pan=.62+(f%4)*.06;v[j:j+n,0]+=y*np.sqrt(pan);v[j:j+n,1]+=y*np.sqrt(1-pan)
 write(out,v)
if __name__=='__main__':
 source, work = Path(sys.argv[1]),Path(sys.argv[2]);work.mkdir(exist_ok=True,parents=True)
 ff('-i',str(source),'-af','atrim=start_sample=322080:end_sample=1544480,asetpts=N/SR/TB','-c:a','pcm_s16le',str(work/'voice-locked.wav'))
 ff('-i',str(work/'voice-locked.wav'),'-af','aresample=48000,volume=2.3dB,alimiter=limit=0.82:attack=4:release=45:level=false:latency=true','-c:a','pcm_s24le',str(work/'voice.wav'))
 subprocess.run([sys.executable,str(P/'make_score.py'),str(1528/30),str(work/'music.raw.wav')],check=True)
 ff('-i',str(work/'music.raw.wav'),'-af','volume=-1.3dB','-c:a','pcm_s24le',str(work/'music.wav'))
 make(work/'effects.wav')
 ff('-i',str(work/'voice.wav'),'-i',str(work/'music.wav'),'-i',str(work/'effects.wav'),'-filter_complex','[0:a]pan=stereo|c0=0.70710678*c0|c1=0.70710678*c0[v];[v][1:a][2:a]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.79:attack=3:release=45:level=false:latency=true,atrim=end_sample=2444800','-c:a','flac',str(work/'mix.flac'))
