import array,math,random,sys,wave
d=float(sys.argv[1]);sr=24000;buf=array.array('h');rng=random.Random(30156)
for i in range(round(d*sr)):
 t=i/sr;s=0
 for j,f in enumerate((55,82.4,110,164.8)):
  s+=math.sin(2*math.pi*f*t+.22*math.sin(t*(.37+j*.08)))*(.008/(1+j*.35))
 for tj,f in ((1.24,185),(10.1,151),(15.84,190),(20.2,110),(24.83,195)):
  u=t-tj
  if 0<u<.65:
   s+=(.012*math.sin(2*math.pi*f*u)+.004*(rng.random()*2-1))*min(u*110,1)*math.exp(-u*9.5)
 s*=min(t/.8,1,(d-t)/1.8)
 buf.append(max(-32768,min(32767,round(s*32767))))
with wave.open('original-bed.wav','wb') as h:
 h.setparams((1,2,sr,0,'NONE','not compressed'));h.writeframes(buf.tobytes())
