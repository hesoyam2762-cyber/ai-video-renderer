import os,subprocess,re,json, concurrent.futures, sys, time
from pathlib import Path
tim=json.loads(Path('timing.json').read_text())
man=json.loads(Path('media.json').read_text())
idx=int(sys.argv[1]); first=tim['frames']*(idx-1)//20; end=tim['frames']*idx//20
if os.getenv('AVERO_SAMPLE')=='1': first=int(tim['samples'][idx-1]);end=first+1
def run(*a,**kw):return subprocess.check_output(a,**kw)
def clip(shot):
 i=shot['asset']; aid=int(i); sid=shot['id']
 low=max(first,shot['start']); high=min(end,shot['end'])
 if not aid or high<=low: return
 out=Path(f'media/shot-{sid:02d}');out.mkdir(parents=True,exist_ok=True)
 source=Path('media')/f'{i}.mp4'
 item=man.get(i,{})
 url=item.get('url',f'https://www.pexels.com/download/video/{i}/')
 run('curl','-LsSf','--retry','2','--retry-all-errors','--max-time','140',url,'-o',str(source))
 data=json.loads(run('ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=duration,width,height','-of','json',str(source)))['streams'][0]
 total=float(data['duration']); stop=shot['end']-shot['start']
 # Use a contiguous excerpt. If the stock shot is shorter, end its movement once, then hold.
 pad=.5; speed=max(.8,min(1,(total-.65)/(stop/30)))
 head=max(.05,(total-stop*speed/30)/2)
 offset=head+(low-shot['start'])*speed/30
 needed=high-low
 available=max(.08,(total-offset)/speed)
 if offset>=total-.08: offset=total-.12
 run('ffmpeg','-nostdin','-v','error','-y','-threads','2','-ss',str(offset),'-i',str(source),'-an','-sn',
     '-vf',f'setpts=(PTS-STARTPTS)/{speed},fps=30,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1,tpad=stop_mode=clone:stop_duration={needed/30+1}',
     '-q:v','3','-threads','2','-frames:v',str(needed),str(out/'f%05d.jpg'))
 got=len(list(out.glob("f*.jpg")))
 if needed!=got: raise RuntimeError(f'{sid} wanted {needed} images, found {got}')
 print(f'Clip {sid} {i}: {data["width"]}x{data["height"]}; src {offset:.2f} {needed} frames',flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
 list(pool.map(clip,tim['scene_plan']))
