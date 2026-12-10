#!/usr/bin/env python3
"""Continuous English mix. Retain the approved opening and duck original score under Algenib."""
import json, math, subprocess as sp
from pathlib import Path
import numpy as np
from scipy.ndimage import maximum_filter1d, gaussian_filter1d
from scipy.io.wavfile import write
R=48000
T=741.3; N=round(T*R)
def pcm(src,n):
 a=np.frombuffer(sp.check_output(('ffmpeg','-hide_banner','-loglevel','error','-i',src,'-map','0:a:0','-ac','2','-ar',str(R),'-f','f32le','-')),dtype='<f4').reshape(-1,2)
 return np.pad(a[:n],((0,max(0,n-len(a))),(0,0)))
intro=pcm('avero-ai-toys-google-intro.mp4',30*R)
voice=pcm('locked/full-voice.wav',N)
voice *= .83
score=np.zeros((N,2),np.float32)
rng=np.random.default_rng(16)
def event(at,length,render,gain,pan=0):
 i=round(at*R); n=min(round(length*R),N-i)
 if i<0 or n<=0:return
 t=np.arange(n,dtype='float64')/R
 env=np.minimum(t/.014,1)*np.minimum((n/R-t)/.11,1)
 v=(env*render(t)*gain).astype(np.float32)
 score[i:i+n,0]+=v*math.sqrt(.5-.5*pan);score[i:i+n,1]+=v*math.sqrt(.5+.5*pan)
def hz(m): return 440*2**((m-69)/12)
harmonies=((45,52,55,59),(41,48,53,57),(48,55,59,64),(43,50,55,57),(38,45,48,52),(45,52,55,62))
picture=json.load(open('timeline.json'))['shots']
firsts={1:0}
for shot in picture:firsts.setdefault(shot['scene'],shot['start_frame'])
scene=[{'scene':k,'start_frame':i} for k,i in sorted(firsts.items())]
assert len(scene)==25
def softpad(f,t):
 return (1-np.exp(-2.2*t))*(.65*np.sin(2*np.pi*f*t)+.21*np.sin(2*np.pi*(f+.22)*t)+.09*np.sin(4*np.pi*f*t))*(.87+.13*np.sin(2*np.pi*.17*t))
def mallet(f,t):return (np.sin(2*np.pi*f*t)+.3*np.sin(2*np.pi*f*2.013*t))*np.exp(-5*t)
def knock(f,t):return (.8*np.sin(2*np.pi*(f*t+1.6*(1-np.exp(-t*16))))+.18*np.sin(2*np.pi*2*f*t))*np.exp(-11*t)
for b,at in enumerate(np.arange(30,737,3.54)):
 ch=sum(at>=scene[i]['start_frame']/30 for i in [3,6,9,13,16,19,23]); root,*notes=harmonies[(b//2+2*ch)%len(harmonies)]
 for j,n in enumerate([root,*notes[:2]]):
  event(at,4.46,lambda t,f=hz(n):softpad(f,t),.015 if j==0 else .009,(-.25,0,.24)[j])
 if ch in (0,1,4,6,7) or b%3==0:
  for i,t in enumerate((.58,1.66,2.52) if b%2==0 else (.86,2.2)):
   note=notes[(i+b+ch)%len(notes)]+(12 if (i+b)%4 else 0)
   event(at+t,.91,lambda t,f=hz(note):mallet(f,t),.027 if ch in (0,6,7) else .018,(-.32,.19,.3)[i%3])
 if ch in (0,1,4,7):
  for dt in (0,1.76):event(at+dt,.43,lambda t:knock(48,t),.024)
for s in scene[1:-1]:
 if s['scene'] not in (2,3,7,10,13,15,16,18,21,24):continue
 at=s['start_frame']/30
 for j,dt in enumerate((0,.15,.29)):
  event(at+dt,.49,lambda t,f=hz([81,76,69][j]):mallet(f,t),(.024,.012,.008)[j],(.14,.02,-.1)[j])
voice_level=np.sqrt(np.mean(voice.reshape(-1,480,2)**2,axis=(1,2))) if N%480==0 else None
duck=1-.50*np.clip(gaussian_filter1d(maximum_filter1d(voice_level,size=12),5)/.115,0,1)
mix=voice+score*np.repeat(duck,480)[:,None]
delta=np.arange(36000,dtype=np.float32)/36000
mix[30*R:30*R+len(delta)]+=(score[30*R:30*R+len(delta)]*(delta-1)[:,None])
mix[:30*R]=intro
mix[29*R+43200:30*R]*=np.linspace(1.,0.,4800)[:,None]
tail=np.linspace(1.,0.,R*2,dtype=np.float32);mix[-len(tail):]*=tail[:,None]
mix=np.clip(mix,-.97,.97);write('master-mix.wav',R,(mix*32767).astype('<i2'))
