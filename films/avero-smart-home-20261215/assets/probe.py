import json, subprocess, hashlib, sys, concurrent.futures
from pathlib import Path
src=json.loads(Path(sys.argv[1]).read_text())
out=Path('candidate-review');out.mkdir(exist_ok=True)
def get(item):
 name,(url,extension)=item
 p=out/(name+'.'+extension); row={'id':name,'source_url':url}
 try:
  subprocess.run(['curl','-fsSL','--retry','1','--connect-timeout','9','--max-time','65','--max-filesize','180000000',url,'-o',str(p)],check=True)
  d=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,duration,r_frame_rate:format=duration','-of','json',str(p)]))
  v=d['streams'][0];st=float(d['format']['duration']);assert 2<=st<=210
  with p.open('rb') as f:row.update(sha256=hashlib.file_digest(f,'sha256').hexdigest(),bytes=p.stat().st_size)
  row.update(video=v,duration=st,state='downloaded-needs-visual-license-review')
  subprocess.run(['ffmpeg','-hide_banner','-v','error','-threads','2','-i',str(p),'-vf','fps=1/2,scale=360:-2,tile=4x3','-frames:v','1',str(out/(name+'.jpg'))],check=True)
 except Exception as e:row.update(state='not-ready',reason=type(e).__name__)
 finally:p.unlink(missing_ok=True)
 return row
with concurrent.futures.ThreadPoolExecutor(4) as q: rows=list(q.map(get,src.items()))
(out/'metadata.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
for row in rows:print(json.dumps(row,separators=(',',':')))
