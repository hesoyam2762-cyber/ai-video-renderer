"""Repair the original Algenib recording without changing the source voice.
Remove wrongly spoken lead-in and reuse the exact same speaker's in-program
utterance 'hang up' in place of the acoustically ambiguous 'end the call'."""
import sys,wave,hashlib,json,re
from pathlib import Path
src,dst=map(Path,sys.argv[1:]);dst.mkdir(exist_ok=True)
a=json.loads((src/'words.json').read_text())
r=json.loads((src/'recognized-words.json').read_text())
inp=src/'voice.wav'
actual=hashlib.sha256(inp.read_bytes()).hexdigest()
assert actual==a['voice_sha256'],actual
target=Path(__file__).parent/'narration.json'
script=json.loads(target.read_text())['sections'][0]
assert 'Hang up.' in script
idx=next(i for i,w in enumerate(r) if w['word']=='picture')
assert r[idx-1]['end']<13.3 and 14.6<r[idx]['start']<14.8
with wave.open(str(inp),'rb') as f:
    p=f.getparams()
    assert p.sampwidth==2
    rate=p.framerate;sw=p.sampwidth*p.nchannels
    raw=f.readframes(p.nframes)
def piece(start,end):return raw[round(start*rate)*sw:round(end*rate)*sw]
# Give the word “Picture” leading room, removable style ends 1.5 s earlier.
# Copy only “hang up”, not the introductory question before it.
data=piece(14.46,53.025)+piece(24.735,25.25)+piece(54.12,66.9)
with wave.open(str(dst/'voice.wav'),'wb') as f:
    f.setparams(p);f.writeframes(data)
# Re-run Whisper on the repaired recording after this script; these spoken
# timestamps are not guessed or reused for the final cut.
print('Cleaned Google Algenib PCM; original SHA:',actual)
