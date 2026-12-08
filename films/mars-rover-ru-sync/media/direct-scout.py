from pathlib import Path
import json,subprocess,sys
P=Path('scout')
P.mkdir(exist_ok=True)
q=json.loads(Path(sys.argv[1]).read_text())
for name,page,url in q[int(sys.argv[2])::6]:
 f=P/(name+Path(url).suffix)
 jpg=P/(name+'.jpg')
 note=dict(name=name,publisher_page=page,file=url,review='unverified')
 try:
  subprocess.run(['curl','-fsSL','--retry','1','--max-time','55',url,'-o',str(f)],check=True)
  subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-threads','2','-i',str(f),'-vf','fps=1/3,scale=256:-2,tile=4x2','-frames:v','1',str(jpg)],check=True)
  note['decoded']=True
 except Exception as e: note['issue']=str(e)
 finally: f.unlink(missing_ok=True)
 (P/(name+'.json')).write_text(json.dumps(note,ensure_ascii=False))
 print(json.dumps(note),flush=True)
