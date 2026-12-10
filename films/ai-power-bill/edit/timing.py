import json,re,sys,math,unicodedata,bisect,hashlib
from pathlib import Path
src=Path(sys.argv[1])
output=Path(sys.argv[2])
d=json.loads((src/'words.json').read_text())
assert hashlib.sha256((src/'voice.wav').read_bytes()).hexdigest()==d['voice_sha256'], 'Locked WAV differs from Whisper take'
expected=Path('../narration/sections.json')
if expected.is_file():
 assert hashlib.sha256(expected.read_bytes()).hexdigest()==d['script_sha256'], 'This Whisper artifact does not match the corrected production script'
assert d['match_ratio']>=.95, 'Whisper validation is below threshold'
rows=d['words']
allwords=[w['word'] for w in rows]
def tokenize(t):
 return re.findall(r"[a-z0-9]+(?:'[a-z0-9]+)?",unicodedata.normalize("NFKC",t).lower())
def align_phrase(text, cursor, seen):
 phrase=tokenize(text)
 for j in range(cursor,len(rows)-len(phrase)+1):
  if allwords[j:j+len(phrase)]==phrase:
   match=[x for x in rows[j:j+len(phrase)] if x['start'] is not None]
   if match and len(match)>=max(2,len(phrase)-2):
    if rows[j]['start'] is None and j-seen>1: raise RuntimeError(f'Shot anchor onset not validated: {text}')
    return j,match[0]['start']
   raise RuntimeError(f'Shot anchor missing from Whisper: {text}')
 raise RuntimeError(f'Missing exact phrase: {text}')
plans=Path('shot-plan.psv').read_text().splitlines()
films=[]
cursor=0
for i,line in enumerate(plans):
 text,mode,asset,action=line.split('|')
 n,t=(0,0.) if not films else align_phrase(text,cursor,cursor-1)
 cursor=n+1
 films.append(dict(id=i, start=round(t*30), cue=text, mode=mode, asset=asset, action=action))
frames=math.ceil(d['duration_seconds']*30)
for i,s in enumerate(films):
 s['end']=films[i+1]['start'] if i<len(films)-1 else frames
 assert s['end']-s['start']>=30,s
# Each visual job owns one exact contiguous global frame interval (end-exclusive).
sample_modes='reserve ohio plate bill heater transformer sites requests national floor virginia bottleneck watchdog boundaries chip demand pjm clamp check closing'.split()
samples=[int(s['start']+.62*(s['end']-s['start'])) for m in sample_modes for s in films if s['mode']==m]
assert len(samples)==20 and len(set(samples))==20
out=dict(samples=samples,fps=30,frames=frames,scene_plan=films,script_match=d.get('match_ratio'),audio_length=d['duration_seconds'])
output.write_text(json.dumps(out,indent=2))
for shot in films: print(shot['id'],shot['start']/30,shot['end']/30,shot['mode'])
