"""31 s stereo score, generated and printed once before mixing with the locked voice."""
import numpy as np
from scipy import signal
from scipy.io.wavfile import write
sr=48000
rg=np.random.default_rng(128)
x=np.zeros((sr*31,2))
def put(start,y,amp,pan=0):
 i=round(start*sr);n=min(len(y),len(x)-i)
 x[i:i+n]+=y[:n,None]*np.array([np.sqrt(1-pan),np.sqrt(1+pan)])*amp
def sec(d):return np.arange(int(sr*d))/sr
def note(a,m,d,g,p=0,mode='felt'):
 t=sec(d);f=440*2**((m-69)/12);q=t*f*2*np.pi
 if mode=='felt':
  y=sum(v*np.sin(q*i+np.sin(q*2)*np.exp(-t*18)*.12)*np.exp(-t*i*2.7/d) for i,v in [(1,1),(2.003,.46),(3.001,.17),(4.06,.051),(6.1,.026)])
  y*=1-np.exp(-t*280)
 if mode=='air':
  env=np.sin(t*np.pi/d)**1.6
  y=(np.sin(q)+.73*np.sin(q*1.003)+.31*np.sin(q*2.001)+.25*np.sin(q*2.998))*env
 if mode=='bass':
  y=np.tanh(np.sin(q)+.55*np.sin(q*2)+.18*np.sin(q*3))*np.minimum(t*55,1)*np.exp(-t*2/d)
 y*=np.clip((d-t)*12,0,1)
 put(a,y,g,p)
 if mode!='bass':
  for j in range(1,5):put(a+.186*j,y,g*.29**j,-p*.8)
def air(a,d,lo,hi,g,pan=0):
 t=sec(d);v=signal.sosfilt(signal.butter(3,[lo,hi],'bandpass',fs=sr,output='sos'),rg.normal(size=len(t)))
 put(a,v/np.std(v)*np.sin(t*np.pi/d)**2,g,pan)
def fall(a):
 t=sec(.78);put(a,np.sin(2*np.pi*(56*t+6*(1-np.exp(-22*t))))*np.exp(-t*6)*np.minimum(250*t,1),.093)
for i,(a,m,chord) in enumerate([(0,38,[53,57,64,69]),(5.18,34,[50,57,60,65]),(10.47,36,[52,55,62,67]),(16.22,33,[52,57,60,67]),(21.54,34,[50,53,60,65]),(25.46,38,[53,57,64,69]),(29.37,36,[52,55,62,67])]):
 for k,h in enumerate(chord):
  note(a+.04*k,h,6 if i!=4 else 4.7,.009,(-1)**k*.59,'air')
 note(a,m,3,.064,0,'bass')
 for j in ([0,3,6,9,10,12] if i<4 else [0,3,6,7,9]):
  u=a+j*.33
  if 14.15<u<16.2 or u>=29.5 or u>=a+3.82 and i>=4:continue
  note(u,chord[[0,2,1,3,2,1][[0,3,6,9,10,12].index(j) if j!=7 else 5]]+(12 if j in (9,10) else 0),1.6,.026 if j%2==0 else .015,(-1)**j*.32)
  if j%3==0:note(u,m,.49,.038,0,'bass')
for a in [0,2.88,11.62,21.56,25.55,29.52]:fall(a)
for a in [2.44,2.59,2.74,2.89,3.04]:air(a,.046,1300,3600,.009,.18)
for a in [5.0,16.14,21.28]:
 air(a,.37,310,1720,.012,-.3)
 for i in range(32):air(a+.18+rg.uniform(0,.15),rg.uniform(.01,.064),600,5000,.004,rg.uniform(-.6,.6))
for a in [7.6,10.13,19.1,25.09,26.4,28.69]:air(a,.6,75,550,.017,.19)
for a in [22.38,23.68]:
 air(a,.51,450,2380,.006,-.28)
 air(a+.1,.32,2500,4200,.002,.25)
note(11.9,74,2,.021,.5);note(14.24,76,.8,.022,-.36);note(29.63,69,2,.03,.24)
t=sec(31)
x*=np.interp(t,[0,13.7,14.4,15.65,16.45,30.50,31],[.94,1,.28,.26,.88,.93,0])[:,None]
write('score.wav',sr,np.int16(x*31000))
