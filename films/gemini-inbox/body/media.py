import csv,json,sys,subprocess
from pathlib import Path
w=Path(sys.argv[1]);here=Path(__file__).parent
call=lambda *a:subprocess.run(list(a),check=True)
if len(sys.argv)==2:
 (w/'media').mkdir(exist_ok=True)
 for id,url,credit in csv.reader((here/'media.tsv').open(),delimiter='\t'):
  loc=w/'media'/f'{id}.mp4';tmp=w/'raw.mp4'
  call('curl','-fsSL','--retry','4','--max-time','105',url,'-o',str(tmp))
  call('ffmpeg','-v','error','-y','-threads','2','-filter_threads','2','-i',str(tmp),'-an','-vf','fps=25,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080','-c:v','libx264','-threads','4','-preset','veryfast','-crf','19',str(loc))
  tmp.unlink()
else:
 lo,hi=map(int,sys.argv[2:4]);data=json.loads((w/'timeline.json').read_text())
 offsets={}
 for s in data['shots']:
  if s['frame']<hi and s['frame']+s['frames']>lo and s['mode']=='live':
   k,st,_=s['items'];offsets[k]=max(offsets.get(k,0),round(float(st)*25))
 idx={}
 for id,offset in offsets.items():
  o=w/'plates'/id;o.mkdir(parents=True,exist_ok=True)
  call('ffmpeg','-v','error','-threads','2','-filter_threads','2','-i',str(w/'media'/f'{id}.mp4'),'-threads','2','-q:v','3','-start_number','0',str(o/'p%05d.jpg'))
  idx[id]=len(list(o.glob('*.jpg')))
  if idx[id]<offset+28:
   offset=max(0,idx[id]-130)
   for s in data['shots']:
    if s['mode']=='live' and s['items'][0]==id and float(s['items'][1])*25>offset:s['items'][1]=str(offset/25)
 (w/'plate-index.json').write_text(json.dumps(idx));(w/'timeline.json').write_text(json.dumps(data))
