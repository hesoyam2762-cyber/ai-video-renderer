"""Original, continuous underscore for the AVERO mind-uploading documentary."""
import argparse, wave, math
from pathlib import Path
import numpy as np
def smooth(x):
 x=np.clip(x,0,1)
 return x*x*(3-2*x)
def main(voice, out):
 with wave.open(str(voice),'rb') as q:
  r=q.getframerate()
  n=q.getnframes()
 d=n/r
 palette=[(55.00,82.41,130.81,164.81),(49.00,73.42,123.47,146.83),(58.27,87.31,138.59,174.61),(65.41,98,155.56,196)]
 rng=np.random.default_rng(59)
 phase=rng.uniform(0,2*math.pi,(4,2))
 period=18.0
 with wave.open(str(out),'wb') as w:
  w.setparams((2,2,r,0,'NONE','not compressed'))
  for i0 in range(0,n,r*3):
   t=np.arange(i0,min(n,i0+r*3),dtype=np.float64)/r
   left=np.zeros(t.shape); right=np.zeros(t.shape)
   f=t/d
   contour=(.77+.16*np.sin(np.pi*f)**2-.22*np.exp(-((f-.72)/.11)**2))
   for j in range(max(-1,int(t[0]//period)-1),int(t[-1]//period)+1):
    u=t-j*period
    env=smooth((u+2)/6)*smooth((period+6-u)/6)
    for k,hz in enumerate(palette[j%len(palette)]):
     # Different channel phases and slow detune; no scene-boundary restart.
     common=2*np.pi*hz*t+.18*np.sin(2*np.pi*(.06+k*.011)*t+j*.21)
     g=env*(.042 if k>0 else .058)*(1-.18*np.sin(2*np.pi*.031*t+k)**2)
     left += g*(np.sin(common+phase[k,0])+.055*np.sin(2*common+.53))
     right += g*(np.sin(common+phase[k,1])+.055*np.sin(2*common+.53))
    # A quiet bell-like motif, very sparse. It is music, not a cut-synced sound effect.
    for q,when in enumerate((5.65,11.8)):
     u2=u-when
     z=np.maximum(u2,0)
     env=(u2>=0)*(1-np.exp(-6*z))*np.exp(-1.7*z)*.025
     hz=2*palette[j%len(palette)][(j+q+2)%4]
     x=env*(np.sin(2*np.pi*hz*z)+.17*np.sin(4*np.pi*hz*z+.3))
     left+=x*(.79 if q==0 else .56)
     right+=x*(.56 if q==0 else .79)
   bookends=smooth(t/2.5)*smooth((d-t)/5.5)*contour
   a=np.stack([left*bookends,right*bookends],axis=1)
   w.writeframes((np.clip(a,-.75,.75)*32767).astype('<i2').tobytes())
 with wave.open(str(out),'rb') as q:
  assert (q.getframerate(),q.getnframes(),q.getnchannels())==(r,n,2)
 print(f'Continuous original music: {d:.3f}s exact, stereo, {r} Hz')
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('voice',type=Path)
 p.add_argument('music',type=Path)
 a=p.parse_args()
 main(a.voice,a.music)
