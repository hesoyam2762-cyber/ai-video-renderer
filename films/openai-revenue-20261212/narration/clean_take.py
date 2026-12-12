"""Remove the spoken instruction before each saved take, cutting in measured silence."""
from pathlib import Path
import wave, json, hashlib, subprocess
source=Path('original/voice.wav')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(source)=='e4cd1c2e293db748f996ddaed880ffe0aceb174347d8e9f0edb405d6106b2e11'
meta=json.loads(Path('original/narration.json').read_text())
# Whisper found the first story words at 15.22, 310.42 and 626.02.
# The waveforms are quiet from 13.74 to 15.36, 309.20 to 310.40 and 624.57 to 626.07.
ranges=[(15.10,296.89),(310.06,608.96),(625.72,964.46)]
dest=Path('build/voice.wav')
with wave.open(str(source)) as src,wave.open(str(dest),'wb') as out:
    rate=src.getframerate()
    assert rate==24000 and src.getnchannels()==1 and src.getsampwidth()==2
    out.setparams(src.getparams())
    for i,((start,end),part) in enumerate(zip(ranges,meta['parts'])):
        if i:out.writeframes(bytes(2*round(rate*.24)))
        src.setpos(round(rate*start))
        audio=src.readframes(round(rate*end)-src.tell())
        part['source_range']=[start,end]
        part['start']=out.getnframes()/rate
        out.writeframes(audio)
        part['end']=out.getnframes()/rate
    meta['final_duration_seconds']=out.getnframes()/rate
meta['final_sha256']=sha(dest)
Path('build/narration.json').write_text(json.dumps(meta,indent=2))
subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(dest),'-af','silencedetect=n=-38dB:d=0.16','-f','null','-'],stderr=open('build/pauses.log','w'),check=True)
print(meta['final_duration_seconds'],meta['final_sha256'])
