from pathlib import Path
import json,subprocess,sys
from proof_frames import samples
D=Path(sys.argv[1]);lo,hi=map(int,sys.argv[2:4]);stills=len(sys.argv)>4 and sys.argv[4]=='stills'
shots=json.loads((D/'full-timeline.json').read_text())['shots']
for idx,s in enumerate(shots):
 if s['kind']!='video' or s['lo']>=hi or s['end']<=lo:continue
 if stills and not samples(s,idx):continue
 a=max(lo,s['lo'])-s['lo'];b=min(hi,s['end'])-s['lo']
 windows=[(j-s['lo'],j-s['lo']+1) for j in samples(s,idx)] if stills else [(a,b)]
 p=D/'seq'/s['id'];p.mkdir(parents=True,exist_ok=True)
 for a,b in windows:
  subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-threads','2','-ss',f'{a/30:.7f}','-i',str(D/'assets'/(s['id']+'.mp4')),'-frames:v',str(b-a),'-start_number',str(a),'-q:v','2',str(p/'%04d.jpg')],check=True)
 assert sum(1 for _ in p.glob('*.jpg'))==sum(b-a for a,b in windows),(s['id'],a,b)
