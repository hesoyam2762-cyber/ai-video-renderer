import os,json,argparse,pathlib,subprocess,concurrent.futures as cf,hashlib
from PIL import Image
P=pathlib.Path('.')
D=P/'native'/'inputs'
data=json.load(open(D/'shot-plan.json'));ss=data['shots'];a=argparse.ArgumentParser()
a.add_argument('A',type=int);a.add_argument('B',type=int);a.add_argument('--verify',action='store_true');args=a.parse_args()
sel=[s for s in ss if s['start']<args.B+16 and s['end']>args.A-16]
url='https://raw.githubusercontent.com/google/fonts/main/ofl/googlesansflex/GoogleSansFlex%5BROND%2Copsz%2Cslnt%2Cwdth%2Cwght%5D.ttf'
def report(p):
 return json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height:format=duration','-of','json',str(p)]))
def get(path,url):
 path.parent.mkdir(parents=True,exist_ok=True)
 if not path.exists():subprocess.run(['curl','-fLsS','--retry','2','--max-time','35',url,'-o',str(path)],check=True)
 assert path.stat().st_size>10000,(path,url)
 return path
def j(s):
 k=s['kind'];x=s['asset']
 if k=='motion':return
 if k=='live':
  p=get(P/'input'/'video'/(s['tag']+'.mp4'),f'https://www.pexels.com/download/video/{x}/')
  y=report(p); assert y['streams'][0]['width']>=720,y
 else:
  p=get(P/'input'/'still'/(s['tag']+'.jpg'),f'https://images.pexels.com/photos/{x}/pexels-photo-{x}.jpeg?auto=compress&cs=tinysrgb&w=1920')
  Image.open(p).verify()
 print(s['scene'],p,hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)
get(P/'input'/'google-font.ttf',url)
with cf.ThreadPoolExecutor(max_workers=5) as pool:list(pool.map(j,sel))
if args.verify:
 print('Open source files and font successfully inspected in native preflight.')
