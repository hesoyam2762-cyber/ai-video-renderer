import array,hashlib,json,math,sys,wave
from pathlib import Path
src,dst=map(Path,sys.argv[1:]);dst.mkdir(exist_ok=True,parents=True)
base=(src/'voice.wav').read_bytes()
assert hashlib.sha256(base).hexdigest()=="8e63806cdb874eb43373cbfb37dbef1895666520b45c0d746f21919dabaff4d9"
xs=json.loads((src/'recognized-words.json').read_text())
assert [r['word'] for r in xs[27:34]]==['translate','any','words','picture','a','video','call']
cut=14.70
assert xs[29]['end']+.40<cut<xs[30]['start']-.10
with wave.open(str(src/'voice.wav'),'rb') as r:
    cfg=r.getparams();assert cfg.nchannels==1 and cfg.sampwidth==2
    n=round(cut*cfg.framerate);r.setpos(n-720)
    buf=array.array('h',r.readframes(1440))
    assert math.sqrt(sum(x*x for x in buf)/len(buf))<32768*.004
    r.setpos(n);body=r.readframes(r.getnframes()-n)
with wave.open(str(dst/'voice.wav'),'wb') as w:w.setparams(cfg);w.writeframes(body)
(dst/'cleanup.json').write_text(json.dumps({'cut_seconds':cut,'kept_original_synthesis':True,'excluded_instruction_words':30,'remaining_seconds':len(body)/2/cfg.framerate},indent=2))
