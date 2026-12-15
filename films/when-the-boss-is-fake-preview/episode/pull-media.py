"""Polite, integrity-checked fetch, honoring Retry-After and preserving verified files."""
import hashlib,sys,json,shutil,time,urllib.error,email.utils,datetime,urllib.parse
from pathlib import Path
from urllib.request import urlopen,Request
spec=json.loads(Path(sys.argv[1]).read_text()); out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
assets={x['file']:x for x in spec['assets']}
last={}
def sha(p):
 with p.open('rb') as t:return hashlib.file_digest(t,'sha256').hexdigest()
def get(z):
 f=z['file'];assert '/' not in f and '..' not in f
 p=out/f; tmp=out/(f+'.part')
 if p.exists() and sha(p)==z['sha256']:
  print('retained verified original',f,flush=True);return
 host=urllib.parse.urlparse(z['direct_url']).netloc
 for i in range(4):
  try:
   time.sleep(max(0,last.get(host,0)-time.monotonic()))
   last[host]=time.monotonic()+1.30
   with urlopen(Request(z['direct_url'],headers={'User-Agent':'AVERO documentary editorial asset review/1.0'}),timeout=90) as r,tmp.open('wb') as w:shutil.copyfileobj(r,w)
   actual=sha(tmp);assert actual==z['sha256'], (f,actual,z['sha256'])
   tmp.replace(p);print('verified',f,flush=True);return
  except urllib.error.HTTPError as e:
   print(f'{f} HTTP {e.code} from {host}',flush=True)
   if e.code not in (429,500,502,503,504) or i==3:raise
   retry=e.headers.get('Retry-After')
   pause=30*(i+1) if e.code==429 else 4*(i+1)
   if retry:
    if retry.isdigit():pause=max(pause,float(retry))
    else:
     stamp=email.utils.parsedate_to_datetime(retry)
     pause=max(pause,(stamp-datetime.datetime.now(datetime.timezone.utc)).total_seconds())
   if pause>400:raise RuntimeError('Source asks for a future retry; keeping the verified originals') from e
   last[host]=time.monotonic()+pause
  except OSError as e:
   print(f'{f}: {type(e).__name__}',flush=True)
   if i==3:raise
   time.sleep(5*(i+1))
for z in assets.values():get(z)
