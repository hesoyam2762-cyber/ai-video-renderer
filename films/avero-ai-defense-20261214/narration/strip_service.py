import hashlib, json, wave
from pathlib import Path
src=Path('voice.wav')
assert hashlib.sha256(src.read_bytes()).hexdigest()=='d4f5d779cea0d680a63aff7581c7dab6529e9dade7d8e0007690ec66a5b0cff9'
with wave.open(str(src),'rb') as w:
    assert (w.getframerate(),w.getsampwidth(),w.getnchannels())==(24000,2,1)
    def take(a,b):
        w.setpos(round(a*24000));return w.readframes(round(b*24000)-round(a*24000))
    parts=[take(14.54,347.4),take(361.44,w.getnframes()/24000)]
with wave.open('clean.wav','wb') as w:
    w.setparams((1,2,24000,0,'NONE','not compressed'));w.writeframes(parts[0]+b'\0'*12000+parts[1])
print(json.dumps({'original_seconds_kept':[[14.54,347.4],[361.44,633.15]],'inter_block_silence_s':.25,'output_wav_sha256':hashlib.sha256(Path('clean.wav').read_bytes()).hexdigest()}))
