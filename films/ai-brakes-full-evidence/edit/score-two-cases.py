"""Original understated cue bed in three related movements. Not stock music.
Run in hosted audio stage, independent of any picture shards.
"""
import json, math, sys, wave
from pathlib import Path
import numpy as np
p=Path(sys.argv[1]);out=Path(sys.argv[2])
d=json.loads(p.read_text());sc={r['id']:r['start_frame']/30-30 for r in d['scenes'][1:]}
end=(d['frame_count']-900)/30
sr=48000; n=round(end*sr)
beats=[
 ('02_report_index',0.15,0,-0.05),('15_authors_byline',0.14,2,.08),
 ('22_six_setup',.12,4,.28),('34_alert_scope',.13,0,-.17),('35_30m',.09,2,.11),
 ('37_statement',.15,4,-.14),('54_december_motions',.10,7,.16),('69_prayer_relief',.14,5,-.10),
 ('76_growth_ratio',.11,4,.10),('87_nov30_pair',.12,2,-.09),('93_two_weeks',.11,4,.10),
 ('101_perplexity',.14,9,.03),('104_independent_check',.15,2,-.10)
]
marks=[(sc[k],am,note,p) for k,am,note,p in beats]
def arr(x):return np.array(x,dtype='float64')
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def freq(m):return 440*2**((m-69)/12)
harmonies=[
 (0,(42,49,54,57),.67),(95,(45,52,57,59),.62),(179.2,(40,47,52,55),.66),
 (240,(42,49,54,57),.25),(364.4,(39,46,51,54),.76),
 (447,(43,50,55,57),.45),(539,(40,47,52,59),.73),
 (636.17,(45,52,57,61),.65),(746.8,(42,49,54,57),.57),
 (810,(40,47,52,55),.36),(864,(42,49,54,61),.44)
]
assert all(a<b for a,b in zip([x[0] for x in harmonies],[x[0] for x in harmonies][1:]))
out.parent.mkdir(parents=True,exist_ok=True)
with wave.open(str(out),'wb') as f:
 f.setparams((2,2,sr,n,'NONE','not compressed'))
 for st in range(0,n,sr*3):
  ts=np.arange(st,min(st+sr*3,n),dtype='float64')/sr
  mid=np.zeros_like(ts); side=np.zeros_like(ts)
  for j,(at,notes,inten) in enumerate(harmonies):
   t_next=harmonies[j+1][0] if j+1<len(harmonies) else end+2
   if ts[-1]<at-4 or ts[0]>t_next+4:continue
   env=smooth((ts-at+3)/6)*(1-smooth((ts-t_next+3)/6))*inten
   for k,note in enumerate(notes):
    a=2*np.pi*freq(note)*ts+(.22*np.sin(ts*(.22+.07*k)))
    mid+=env*(.53*np.sin(a)+.11*np.sin(a*2.005)+.04*np.sin(a*3.009))/(k+1)
    side+=env*.19*np.sin(a+(-1)**k*.42)/(k+1)
   # Soft gestures change position by section without a repeated metronome.
   gest=1+(.04+.013*j)*np.sin(ts*(.29+.016*j)+j*.66)
   mid*=gest
  noise=.5*np.sin(ts*2*np.pi*107.2)*np.sin(ts*2*np.pi*43.27)
  mid=.0155*mid+.0019*noise*(.7+.3*np.sin(ts*.24))
  side*=.011
  for at,am,note,p in marks:
   x=ts-at
   if x[-1]<0 or x[0]>1.7:continue
   env=np.where(x>=0,np.exp(-np.maximum(x,0)*5.7)*smooth(np.maximum(x,0)/.055),0)
   signal=np.sin(2*np.pi*freq(61+note)*x)*env*am*.054
   mid+=signal;side+=signal*p
  # Bed crosses in under the retained intro mix and ends under the visual question.
  master=smooth(ts/2.5)*(1-smooth((ts-(end-2.45))/2.45))
  stereo=np.stack([(mid-side)*master,(mid+side)*master],axis=1)
  f.writeframes(np.rint(np.clip(stereo,-1,1)*32767).astype('<i2').tobytes())
print('Original stereo bed',n,'samples /',n/sr,'seconds')
