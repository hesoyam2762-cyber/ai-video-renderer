"""Rebase the selected source video PTS before 30fps conversion; never pad a missing frame."""
import hashlib,json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
w=Path(sys.argv[1]); cfg=json.loads(Path(sys.argv[2]).read_text())
rows={s['id']:s for s in json.loads((w/'full-timeline.json').read_text())['shots']}
credits={s['id']:s for s in json.loads((w/'credits.json').read_text())}
def repair(id):
 s=rows[id]; assert s['kind']=='video'
 frames=s['end']-s['lo']; c=credits[id]; uri=s['image_or_clip']
 assert c['direct']==uri
 raw=w/f'{id}-source.mp4'; p=w/'assets'/f'{id}.mp4'; fixed=w/f'{id}-fixed.mp4'
 subprocess.run(['curl','-fLsS','--connect-timeout','12','--max-time','90','--retry','2',uri,'-o',str(raw)],check=True)
 with raw.open('rb') as f: assert hashlib.file_digest(f,'sha256').hexdigest()==c['downloaded_sha256'],id
 offset=float(s.get('offset',s.get('source_start',s.get('in_point',s.get('source_in_seconds',0)))) or 0)
 subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-threads','2','-ss',str(offset),'-i',str(raw),'-an','-vf','setpts=PTS-STARTPTS,fps=30,scale=1600:900:force_original_aspect_ratio=decrease:force_divisible_by=2,setsar=1','-frames:v',str(frames),'-c:v','libx264','-threads','2','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',str(fixed)],check=True)
 m=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames,avg_frame_rate,start_time','-of','json',str(fixed)]))['streams'][0]
 assert int(m['nb_frames'])==frames and m['avg_frame_rate']=='30/1' and float(m['start_time'])==0,(id,frames,m)
 fixed.replace(p);raw.unlink()
 print(id,frames,'matching original source hash and normalized timestamp',flush=True)
with ThreadPoolExecutor(2) as ex: list(ex.map(repair,cfg['repair_sources']))
