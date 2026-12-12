import array, json, math, sys, wave
D=float(sys.argv[1]);s=48000
w=json.load(open('words.json'))['words']; cues={x['word']:x['start'] for x in w if x['start'] is not None}
buf=array.array('h')
for i in range(math.ceil(D*s)):
 t=i/s
 vol=min(1.,t/.5,max(0.,(D-t)/1.1))
 pulse=.78+.22*math.sin(2*math.pi*.3*t)
 sound=.012*sum(math.sin(2*math.pi*f*t+.12*math.sin(t*.65+j))/(1+j*.35) for j,f in enumerate((48.999,73.416,97.998,146.83)))
 # Soft acoustic cues only at actual road-anchor and physical aperture gestures.
 for key in ('stop','pedal'):
  dt=t-cues[key]
  if 0<=dt<.46:
   sound+=.045*math.exp(-21*dt)*(math.sin(2*math.pi*155*dt)+.31*math.sin(2*math.pi*390*dt))
 buf.append(int(32767*vol*pulse*sound))
with wave.open('original-bed.wav','wb') as o:o.setparams((1,2,s,0,'NONE','not compressed'));o.writeframes(buf.tobytes())
