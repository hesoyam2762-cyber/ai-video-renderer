from pathlib import Path
import hashlib, json, wave
def sha(f):
 with f.open('rb') as r:return hashlib.file_digest(r,'sha256').hexdigest()
raw=Path('raw-narration');out=Path('build');out.mkdir(exist_ok=True)
original=raw/'voice.wav'
speech=json.loads((raw/'words.json').read_text())
assert sha(original)==speech['voice_sha256']=='de1fefcb8eea23cd50c66d071d349778d29259e3d823a5c9a865c940fb7e04f3'
assert sha(raw/'words.json')=='743f004e420acda1b03d209be1a0d87e7541d263049ca1198211415d7435a069'
assert sha(Path('films/mind-uploading-en/narration/sections.json'))==speech['script_sha256']
cut=33.92
with wave.open(str(original),'rb') as audio:
 params=audio.getparams(); n=round(cut*audio.getframerate())
 assert round(n/audio.getframerate(),6)==cut
 audio.setpos(n)
 with wave.open(str(out/'voice.wav'),'wb') as f:
  f.setparams(params)
  while (b:=audio.readframes(262144)):
   f.writeframesraw(b)
for row in speech['words']:
 if row['start'] is None:continue
 assert row['start']>=cut
 row['start']=round(row['start']-cut,6)
 row['end']=round(row['end']-cut,6)
speech['duration_seconds']=round(speech['duration_seconds']-cut,6)
speech['voice_source_sha256']=speech['voice_sha256']
speech['voice_sha256']=sha(out/'voice.wav')
speech['verified_intro_trim_seconds']=cut
(out/'words.json').write_text(json.dumps(speech,ensure_ascii=False,indent=2)+'\n')
m=json.loads((raw/'narration.json').read_text())
m['source_narration_hash']=sha(original)
m['trimmed_spoken_production_directions_seconds']=cut
m['duration_seconds']=speech['duration_seconds']
m['voice_sha256']=speech['voice_sha256']
(out/'narration.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
assert speech['words'][0]['start']<.5
print('Trimmed production directions, not story content. Decoded PCM only; no voice regeneration.')
print('Verified narration begins at',speech['words'][0]['start'],'s; program duration',speech['duration_seconds'],'s.')
