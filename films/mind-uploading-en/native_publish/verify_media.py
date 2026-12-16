import json,subprocess as sp
from pathlib import Path
def run(*a):return sp.run([str(x) for x in a],check=True)
def cmd(*a):return sp.check_output([str(x) for x in a])
def ff(*a):return run('ffmpeg','-hide_banner','-v','error','-nostdin','-y',*a)
def readj(p):return json.loads(Path(p).read_bytes())
def writj(p,x):Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def video_frames(p):
 j=json.loads(cmd('ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','json',p))
 return int(j['streams'][0]['nb_frames'])
