import concurrent.futures,hashlib,sys,json,shutil,time
from pathlib import Path
from urllib.request import urlopen,Request
spec=json.loads(Path(sys.argv[1]).read_text()); out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
assets={x['file']:x for x in spec['assets']}
def get(z):
 f=z['file'];assert '/' not in f and '..' not in f
 p=out/f; tmp=out/(f+'.part')
 for i in range(3):
  try:
   with urlopen(Request(z['direct_url'],headers={'User-Agent':'AVERO documentary editorial asset review/1.0'}),timeout=90) as r,tmp.open('wb') as w:shutil.copyfileobj(r,w)
   with tmp.open('rb') as t:actual=hashlib.file_digest(t,'sha256').hexdigest()
   assert actual==z['sha256'], (f,actual,z['sha256'])
   tmp.replace(p);print('verified',f,flush=True);return
  except Exception as e:
   if i==2:raise
   time.sleep(2**i)
with concurrent.futures.ThreadPoolExecutor(5) as pool:list(pool.map(get,assets.values()))
