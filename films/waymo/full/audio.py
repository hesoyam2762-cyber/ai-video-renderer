"""One continuous original bed starting from the previously approved audio mix."""
from pathlib import Path
import json,math,sys,subprocess,random,wave
from array import array
w=Path(sys.argv[1]); t=json.loads((w/'full-timeline.json').read_text())
# Pattern repeat horizon exceeds narration; slow spectral/tempo variations by thought.
sr=48000; low=24000; N=t['frame_count']*1600; duration=N/sr; rng=random.Random(510183)
from math import sin
arr=array("h")
for i in range(math.ceil(duration*low)):
 x=i/low
 envelope=min(1.,max(0.,(x-24.65)/.95),max(0.,(duration-x)/.9))
 section=(sin(x*.036)+1)*.5
 f=48.999+1.25*sin(x*.018)
 ch=.0062*sin(2*math.pi*f*x+.27*sin(x*.11))+.0049*sin(2*math.pi*73.416*x+.11*sin(x*.04))
 p=(max(0,sin(x*.567))**3)*(.0013*math.sin(2*math.pi*98.0*x))
 arr.append(round(32767*(ch+p)*envelope*(.6+.4*section)))
with wave.open(str(w/'body-bed.wav'),'wb') as h:
 h.setparams((1,2,low,0,'NONE','not compressed'));h.writeframes(arr.tobytes())
def ff(*x):subprocess.run(['ffmpeg','-nostdin','-v','error','-y',*x],check=True)
# Use original audio mix in approved 25.3s; a 120 ms transition occurs after
# “both things can be true” and before the following spoken sentence.
ff('-i',str(w/'approved.mp4'),'-i',str(w/'voice.wav'),'-i',str(w/'body-bed.wav'),
 '-filter_complex','[0:a]atrim=end=25.3,aresample=48000[a0];[1:a]aresample=48000,pan=stereo|c0=c0|c1=c0,apad[bv];[2:a]aresample=48000,pan=stereo|c0=c0|c1=c0[bm];[bv][bm]amix=inputs=2:duration=first:normalize=0,atrim=start=25.18,asetpts=PTS-STARTPTS[b1];[a0][b1]acrossfade=d=0.12:c1=tri:c2=tri,alimiter=limit=0.93:level=false:latency=true[a]',
 '-map','[a]','-t',f'{duration:.8f}','-c:a','pcm_s16le',str(w/'locked-mix.wav'))
