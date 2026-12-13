"""Original atmospheric AVERO continuation, tuned to the approved opening motif."""
import os
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io.wavfile import write
assert os.environ.get("GITHUB_ACTIONS")=="true"
sr=48000
start=31
end=27598/30
N=round((end-start)*sr)
rng=np.random.default_rng(128)
x=np.zeros((N,2),dtype=np.float32)
def t(d): return np.arange(int(sr*d),dtype=np.float32)/sr
def put(a,y,g,pan=0):
 i=round((a-start)*sr)
 lo=max(i,0); hi=min(i+len(y),N)
 if hi<=lo:return
 x[lo:hi]+=y[lo-i:hi-i,None]*np.array([np.sqrt(1-pan),np.sqrt(1+pan)],dtype=np.float32)*g
def tone(a,m,d,g,p=0,mode="felt"):
 u=t(d); v=2*np.pi*440*(2**((m-69)/12))*u
 if mode=="felt":
  z=sum(amp*np.sin(v*k+np.sin(2*v)*np.exp(-u*16)*.09)*np.exp(-u*k*2.6/d) for k,amp in [(1,1),(2.003,.39),(3.001,.13),(4.06,.039)])
  z*=1-np.exp(-u*170)
 elif mode=="air":
  z=(np.sin(v)+.42*np.sin(v*1.003)+.25*np.sin(2.001*v))*np.maximum(0,np.sin(u*np.pi/d))**1.5
 else:
  z=np.tanh(np.sin(v)+.38*np.sin(2*v)+.14*np.sin(3*v))*np.minimum(u*26,1)*np.exp(-u*2.7/d)
 z*=np.clip((d-u)*12,0,1)
 put(a,z,g,p)
 if mode=="felt":
  for j in (1,2,3): put(a+j*.186,z,g*.24**j,-p*.8)
def room(a,d,lo,hi,g,pan=0):
 v=t(d)
 y=signal.sosfilt(signal.butter(2,[lo,hi],btype="bandpass",fs=sr,output="sos"),rng.standard_normal(len(v)))
 put(a,y/(np.std(y)+1e-8)*np.sin(np.pi*v/d)**2,g,pan)
chords=[(38,[53,57,64,69]),(34,[50,57,60,65]),(36,[52,55,62,67]),(33,[52,57,60,67])]
acts=[
 (31.7,83.0,7.3,[2,0,1,2],.80,[0,.78,2.4,4.7]),
 (83.25,198.8,9.0,[0,3,2,1],.76,[.4,2.1,4.8,6.4]),
 (199.0,298.0,10.6,[1,2,3,0],.72,[1.15,3.8,7.2]),
 (298.0,421.56,8.0,[3,0,2,1],.68,[.0,1.8,3.0,5.9]),
 (421.56,484.0,11.1,[2,3,1,0],.65,[.6,3.7,7.3]),
 (484.0,582.7,6.8,[0,2,1,3],.74,[.3,1.72,3.27,5.38]),
 (582.7,653.4,9.6,[2,3,1,2],.64,[.75,3.17,6.5]),
 (653.4,716.4,9.75,[1,0,3,2],.65,[.4,2.1,6.05]),
 (716.4,778.0,7.35,[2,0,3,1],.67,[.1,1.79,4.4]),
 (778.0,842.0,8.56,[0,2,3,1],.68,[.4,2.1,5.91]),
 (842.0,894.5,10.0,[2,1,0,2],.64,[.35,3.7,7.2]),
 (894.5,end,7.5,[2,0,1,0],.80,[1.2,3.27,6.8]),
]
for beg,stop,step,prog,level,pattern in acts:
 for j,a in enumerate(np.arange(beg,stop,step)):
  root,notes=chords[prog[j%len(prog)]]
  for k,m in enumerate(notes):tone(a+k*.10,m,min(step+1.15,11.8),.0033*level,(-1)**k*.45,"air")
  tone(a,root,step*.53,.016*level,0,"bass")
  for k,delay in enumerate(pattern):
   u=a+delay
   if u<stop-.18: tone(u,notes[(k+2*j)%4]+(12 if k==len(pattern)-1 and j%2 else 0),min(1.63,stop-u),(.0095 if k%2==0 else .0062)*level,(-1)**k*.38)
# Sparse quiet tactile events, not claimed as source audio.
for a,d,lo,hi,g,pan in [(39.1,.22,350,2400,.006,-.12),(58.06,.40,190,1150,.008,.24),(78.62,.16,980,2400,.004,.12),(101.60,.14,630,2100,.005,-.19),(148.3,.24,210,1200,.005,.04),(199.18,.53,160,590,.007,-.22),(295.84,.22,450,2350,.006,.37),(339.62,.10,800,2300,.004,.1),(362.88,.27,371,1800,.005,-.3),(374.52,.40,135,800,.007,0),(417.26,.19,220,900,.006,.27),(474.92,.17,470,1800,.004,.1),(506.14,.42,120,680,.006,-.12),(542.38,.22,296,2100,.004,.21),(602.74,.22,720,2960,.004,.11),(636.78,.40,88,395,.0067,0),(678.10,.18,310,1850,.004,-.15),(745.02,.16,620,1900,.0036,.2),(842.20,.32,210,1560,.006,-.25),(897.18,.37,310,1710,.004,.16)]:
 room(a,d,lo,hi,g,pan)
# Hold sound continuity while giving legibility/silence to the questions.
for a,b in [(75,79.8),(195.9,199),(327.5,333.4),(399.0,403.2),(575.7,582.7),(649.0,653.4),(836.4,842.2),(892.8,897.1)]:
 i=max(0,int((a-start)*sr)); j=min(N,int((b-start)*sr))
 u=np.linspace(0,np.pi,j-i,dtype=np.float32)
 x[i:j]*=(1-.43*np.sin(u)**2)[:,None]
x[:sr*2]*=np.linspace(0,1,sr*2,dtype=np.float32)[:,None]
x[-sr*5:]*=np.linspace(1,0,sr*5,dtype=np.float32)[:,None]
assert np.max(np.abs(x))<.2
write("continuation-score.wav",sr,np.int16(x*32767))
