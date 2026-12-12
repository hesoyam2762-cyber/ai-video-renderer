"""GitHub asset preparation, no finished-video encoding or assumed frame counts."""
from pathlib import Path
import hashlib,json,subprocess,sys
index=Path(sys.argv[1]); work=Path(sys.argv[2]); output=Path(sys.argv[3])
cfg=json.loads(index.read_text());work.mkdir(parents=True,exist_ok=True)
counts={}
for row in cfg['sources']:
    inp=work/row['raw_file']; out=work/row['cfr_file']
    if not inp.exists():
        subprocess.run(['curl','-fsSL','--retry','2','--max-time','90',row['url'],'-o',str(inp)],check=True)
    with inp.open('rb') as f: assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
    filt=','.join(x for x in [row.get('crop_filter'),'fps=30','setsar=1'] if x)
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(inp),'-map','0:v:0','-an','-vf',filt,'-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p',str(out)],check=True)
    payload=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames,avg_frame_rate','-of','json',str(out)])
    stream=json.loads(payload)['streams'][0];assert stream['avg_frame_rate']=='30/1'
    counts[row['id']]=int(stream['nb_frames'])
for row in cfg['placements']:row['source_frames']=counts[row['source']]
cfg['counts']=counts
output.write_text(json.dumps(cfg,indent=2,ensure_ascii=False)+'\n')
