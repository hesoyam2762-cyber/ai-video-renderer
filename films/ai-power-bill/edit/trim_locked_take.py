"""Remove only two independently diagnosed spoken style preambles, retaining the Google take."""
import hashlib,sys,wave,io,json
from pathlib import Path
src,dst=map(Path,sys.argv[1:3])
raw=src.read_bytes()
want='ab8d97fa6ed90c2666025c29945ca7c10fd70f9fc44388e7d2c5a7b98968bf91'
assert hashlib.sha256(raw).hexdigest()==want
with wave.open(io.BytesIO(raw),'rb') as r:
 params=r.getparams();dur=params.nframes/params.framerate
 assert params.sampwidth==2 and params.nchannels==1 and params.framerate==24000
 spans=((0,292.004),(307.72,597.23),(610.90,dur))
 dst.parent.mkdir(exist_ok=True,parents=True)
 with wave.open(str(dst),'wb') as w:
  w.setparams(params)
  for a,b in spans:
   st=round(a*params.framerate); en=round(b*params.framerate)
   r.setpos(st)
   pcm=r.readframes(en-st);assert len(pcm)==(en-st)*2
   w.writeframes(pcm)
 print(json.dumps({'service':'Google Gemini', 'voice':'Algenib','sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),'source_sha256':want,'removed_seconds':[(292.004,307.72),(597.23,610.90)],'why':'Spoken workflow preambles, confirmed by separate Whisper excerpts'}))
