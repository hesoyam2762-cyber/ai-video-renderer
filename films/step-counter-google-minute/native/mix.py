import os,subprocess,math,tempfile
import numpy as np
from pathlib import Path
R=48000;N=R*60
def enc(x,p):
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','f32le','-ar',str(R),'-ac','2','-i','-','-c:a','flac',p],input=x.astype('<f4').tobytes(),check=True)
m=np.zeros((N,2),dtype=np.float32);s=np.zeros_like(m)
def put(dest,x,k,y):
 x=max(0,x)
 for i,a in enumerate((math.sqrt(.5*(1-y)),math.sqrt(.5*(1+y)))):dest[x:min(N,x+len(k)),i]+=k[:min(N-x,len(k))]*a
def tone(t,f):return np.sin(math.tau*f*t)+.18*np.sin(math.tau*f*2*t)
notes=[57,60,64,69,67,64,62,60,55,59,62,67,65,62,60,59]
for i in range(84):
 beg=int((.16+i*.704)*R);p=notes[i%len(notes)];f=440*2**((p-69)/12);dt=np.arange(round(R*1.6))/R
 a=.0156*tone(dt,f)*np.minimum(1,dt/.076)*np.exp(-2.2*dt)
 if i%2==0:a+=.013*tone(dt,440*2**((p-24-69)/12))*np.minimum(1,dt/.16)*np.exp(-1.6*dt)
 put(m,beg,a,(i%3-1)*.32)
for i,(fr,kind,db) in enumerate([(31,'thump',-34),(129,'airy',-32),(188,'reverse',-32),(273,'bell',-33),(397,'bell',-35),(501,'click',-35),(565,'tail',-34),(738,'material',-33),(772,'airy',-34),(812,'thump',-34),(895,'click',-36),(968,'thump',-36),(1033,'reverse',-33),(1086,'bell',-36),(1186,'click',-34),(1259,'material',-34),(1413,'material',-37),(1514,'click',-35),(1635,'click',-36),(1740,'tail',-34)]):
 t=np.arange(int(R*.32))/R;u=t/.32;noise=np.random.default_rng(358+i).normal(0,1,len(t));lo=np.convolve(noise,np.hanning(13)/6,mode='same')
 if kind=='thump':a=tone(t,66)*np.exp(-23*t)
 elif kind=='bell':a=(tone(t,831)+.2*tone(t,1418))*np.exp(-15*t)
 elif kind=='click':a=(.4*lo+.6*tone(t,1210))*np.exp(-57*t)
 elif kind=='tail':a=tone(t,312)*np.exp(-7*t)
 else:a=lo*(u**2 if kind=='reverse' else np.sin(np.pi*u)**2)
 a*=np.minimum(1,t/.01)*np.minimum(1,(.32-t)/.03)
 a*=10**(db/20)/max(1e-8,np.max(np.abs(a)))
 put(s,round((fr/30-(.27 if kind=='reverse' else 0))*R),a,(i%3-1)*.25)
ramp=np.minimum(1,np.minimum(np.arange(N)/R/.6,(N-1-np.arange(N))/R/2.5))[:,None];m*=ramp
Path('voice').mkdir(exist_ok=True)
enc(m,'voice/music-raw.flac');enc(s,'voice/effects.flac')
base=['ffmpeg','-hide_banner','-loglevel','error','-y']
subprocess.run(base+['-i','voice/music-raw.flac','-af','loudnorm=I=-37:LRA=7:TP=-8,aresample=48000','-ar','48000','-c:a','flac','voice/music.flac'],check=True)
subprocess.run(base+['-i','voice/voice-locked.flac','-i','voice/music.flac','-i','voice/effects.flac','-filter_complex','[0:a][1:a][2:a]amix=inputs=3:normalize=0,alimiter=limit=0.82:latency=1:level=0,apad=whole_dur=60,atrim=duration=60','-ar','48000','-ac','2','-c:a','aac','-b:a','160k','voice/mix.m4a'],check=True)
