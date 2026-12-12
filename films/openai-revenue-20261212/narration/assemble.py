import json, hashlib, subprocess, wave, re, math
from pathlib import Path

def read_integrated_loudness(path):
    result = subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(path),'-af','ebur128=peak=true','-f','null','-'],capture_output=True,check=True,text=True).stderr.split('Summary:')[-1]
    return [float(re.search(k+r':\s+([-\d.]+)',result)[1]) for k in ('I','Peak')]

parts=[]
for n in range(1,4):
    path = Path(f'blocks/{n}.wav')
    meta = json.loads(path.with_suffix('.meta.json').read_text())
    assert meta['voice']=='Algenib' and meta['final_sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
    loud,peak=read_integrated_loudness(path)
    assert math.isfinite(loud) and 155 < meta['final_duration_seconds'] < 700
    parts.append(dict(path=str(path),lufs=loud,peak=peak,meta=meta))
target=min([-18]+[i['lufs']-i['peak']-1.6 for i in parts])
with wave.open('build/voice.wav','wb') as out:
    out.setparams((1,2,24000,0,'NONE','not compressed'))
    for i,part in enumerate(parts):
        part['gain']=target-part['lufs']
        part['start']=out.getnframes()/24000
        out.writeframes(subprocess.check_output(['ffmpeg','-v','error','-i',part['path'],'-af',f"volume={part['gain']}dB",'-f','s16le','-ac','1','-ar','24000','-']))
        part['end']=out.getnframes()/24000
        if i<2:out.writeframes(bytes(2*4800))
    duration=out.getnframes()/24000
Path('build/narration.json').write_text(json.dumps(dict(model=parts[0]['meta']['model'],voice='Algenib',request_count=3,parts=parts,final_duration_seconds=duration,final_sha256=hashlib.sha256(Path('build/voice.wav').read_bytes()).hexdigest(),sample_rate_hz=24000),indent=2))
