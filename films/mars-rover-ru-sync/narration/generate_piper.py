import hashlib, json, re, sys, wave
from pathlib import Path
from piper import PiperVoice

root=Path.cwd()
script=root/'films/mars-rover-ru-sync/narration/sections.json'
out=root/'build'
models=root/'models'
out.mkdir(exist_ok=True)
original=json.loads(script.read_text())['sections']
voice=PiperVoice.load(models/'ru_RU-denis-medium.onnx')
sha=lambda file:hashlib.sha256(file.read_bytes()).hexdigest()
parts=[]
for i,section in enumerate(original,1):
    f=out/f'{i:02}.wav'
    spoken=section.replace('Perseverance','Персеверанс').replace('AutoNav','Автонав').replace('Curiosity','Кьюриосити').replace('NASA','НАСА')
    with wave.open(str(f),'wb') as wav: voice.synthesize_wav(spoken,wav)
    with wave.open(str(f),'rb') as wav: seconds=wav.getnframes()/wav.getframerate()
    parts.append({'part':i,'words':len(section.split()),'duration_seconds':seconds,'sha256':sha(f)})
    print(f'{i}/{len(original)}: {seconds:.1f}s',flush=True)
final=out/'voice.wav'
with wave.open(str(final),'wb') as w:
    for i in range(len(original)):
        with wave.open(str(out/f'{i+1:02}.wav'),'rb') as r:
            if i==0: w.setparams(r.getparams())
            if i: w.writeframes(b'\x00'*(2*round(r.getframerate()*.23)))
            w.writeframes(r.readframes(r.getnframes()))
with wave.open(str(final),'rb') as w:
    rate=w.getframerate(); duration=w.getnframes()/rate
(out/'narration.json').write_text(json.dumps({'model':'piper/ru_RU-denis-medium','voice':'Denis','language':'ru','exception':'authorized_one_film','parts':parts,'request_count':len(parts),'sample_rate_hz':rate,'final_duration_seconds':duration,'final_sha256':sha(final),'script_sha256':sha(script)},indent=2)+'\n')
