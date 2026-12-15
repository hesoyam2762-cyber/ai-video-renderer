"""Verify one assembled stream and exact keyframe placement; no audio is loaded."""
from pathlib import Path
import json,sys,subprocess as sp
p=Path(__file__).parent
plan=json.loads((p.parent/'delivery/five-part-boundaries.json').read_text())
edges=[0]+plan['boundaries']+[plan['frame_count']]
mode,mp4=sys.argv[1:3]
s=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames,pix_fmt','-of','json',mp4]))['streams']
assert len(s)==1 and s[0]['codec_type']=='video',s
v=s[0];assert (v['codec_name'],v['width'],v['height'],v['r_frame_rate'],v['pix_fmt'])==('h264',1920,1080,'30/1','yuv420p'),v
if mode=='full':n=edges[-1];forced=edges[:-1]
else:i=int(mode);assert 0<=i<5;n=edges[i+1]-edges[i];forced=[0]
assert int(v['nb_frames'])==n,v
k=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v','-skip_frame','nokey','-show_frames','-show_entries','frame=best_effort_timestamp_time,key_frame','-of','json',mp4]))
actual={round(float(x['best_effort_timestamp_time'])*30) for x in k['frames'] if 'best_effort_timestamp_time' in x}
assert set(forced)<=actual,(forced,sorted(actual))
print(json.dumps(dict(verified_frames=n,verify_idr=forced,video=v)))
