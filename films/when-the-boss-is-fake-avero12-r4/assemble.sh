#!/usr/bin/env bash
set -euo pipefail
mkdir -p out
python - <<'PY'
import json,subprocess
from pathlib import Path
plan=json.load(open('audit/audit.json')); lines=[];n=0
for r in plan['ranges']:
 p=Path('pieces')/f'p{r["index"]:02}.mp4'
 assert r['first']==n
 k=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames,width,height,r_frame_rate','-of','json',p]))['streams'][0]
 assert k['nb_frames']==str(r['last']-r['first']+1)
 assert (k['width'],k['height'],k['r_frame_rate'])==(1920,1080,'30/1')
 n=r['last']+1;lines.append(f"file '{p.resolve()}'")
assert n==1719 and len(lines)==20
Path('ordered.txt').write_text('\n'.join(lines)+'\n')
PY
python "$EP/mix.py" voice/voice.wav music-mixed.wav
ffmpeg -v error -y -f concat -safe 0 -i ordered.txt -i music-mixed.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -movflags +faststart out/AVERO-Bank-1.2-Opening-master.mp4
ffmpeg -v error -y -threads 3 -i out/AVERO-Bank-1.2-Opening-master.mp4 -map 0:v:0 -map 0:a:0 -c:v libx264 -threads 3 -preset medium -crf 19 -maxrate 2250k -bufsize 4500k -pix_fmt yuv420p -c:a copy -movflags +faststart out/AVERO-Bank-1.2-Opening.mp4
python - <<'PY'
import sys,json,subprocess,wave
from pathlib import Path
import numpy as np
p=Path('out/AVERO-Bank-1.2-Opening.mp4')
v=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',p]))
a,b=v['streams']
assert (a['width'],a['height'],a['r_frame_rate'],a['nb_frames'],b['codec_name'])==(1920,1080,'30/1','1719','aac')
assert abs(float(v['format']['duration'])-57.3)<.055 and p.stat().st_size<20*1024*1024
with wave.open('voice/voice.wav') as f:z=np.frombuffer(f.readframes(f.getnframes()),'<i2').astype('float32')
s=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',p,'-vn','-ac','1','-ar','24000','-f','s16le','-']),'<i2').astype('float32')[:len(z)]
c=float(np.corrcoef(s,z)[0,1]);assert c>.97,c
record=json.load(open('audit/audit.json')); record.update(rendered_duration=float(v['format']['duration']),voice_corr=c,delivery_bytes=p.stat().st_size)
Path('out/verification.json').write_text(json.dumps(record,indent=2))
PY
ffmpeg -v error -threads 2 -xerror -i out/AVERO-Bank-1.2-Opening.mp4 -f null -
cp "$EP/SOURCES.md" out/
