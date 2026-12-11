"""Cross-check opening direct Whisper measurement with the whole-track narration clock."""
from pathlib import Path
import hashlib,sys,json,wave,array
p=Path(sys.argv[1]); verify=json.loads(Path(sys.argv[2]).read_text())
assert hashlib.sha256((p/'voice.wav').read_bytes()).hexdigest()==verify['voice_sha256']
ref=json.loads((p/'words.json').read_text())['words'];obs=verify['recognized']
assert [r['word'] for r in ref[:len(obs)]]==[x[0] for x in obs]
q=[]
for i,(w,s,e,original) in enumerate(obs):
 r=ref[i]; assert e>=s>=0
 q.append({'word':w,'start':s,'end':e,'observed':original,'index':i})
 if r.get('start') is not None and abs(r['end']-e)>.34:print('Focused versus full PTS delta',i,w,r['end'],e)
d=json.loads((p/'intro-cues.json').read_text())
d['opening']=q[:90]
d['intro_end']=q[89]['end']
d['speech_trim']=29.15
with wave.open(str(p/'voice.wav'),'rb') as wav:
 rate=wav.getframerate();wav.setpos(round((d['speech_trim']-.025)*rate));tail=array.array('h',wav.readframes(round(.05*rate)));assert tail and max(map(abs,tail))<128
for k in list(d['anchors']):
 d['anchors'][k]=next(x for x in q if x['word']==k)
d['anchors'].update({'epilogue':q[69],'friday':q[81],'update':q[86]})
(p/'intro-cues.json').write_text(json.dumps(d,indent=2))
