import concurrent.futures,hashlib,sys,json,time,urllib.request,urllib.error,shutil
from pathlib import Path
src,dst=map(Path,sys.argv[1:]);dst.mkdir(exist_ok=True,parents=True)
assets=json.loads(src.read_text())['assets']
def pull(a):
 path=dst/a['file']; temp=path.with_suffix(path.suffix+'.part')
 def h(p):
  with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
 if path.is_file() and h(path)==a['sha256']:return
 for i in range(3):
  try:
   with urllib.request.urlopen(urllib.request.Request(a['direct_url'], headers={'User-Agent':'AVERO documentary editorial asset review/1.0'}),timeout=85) as r, temp.open('wb') as f:shutil.copyfileobj(r,f)
   if h(temp)!=a['sha256']: raise ValueError(f"{path}: integrity mismatch")
   temp.replace(path);print('verified',path.name,flush=True);return
  except urllib.error.HTTPError as e:
   if e.code not in (429,500,502,503,504) or i==2:raise
   delay=e.headers.get('Retry-After','')
   time.sleep(max(30*(i+1),int(delay) if delay.isdigit() else 0))
  except OSError:
   if i==2:raise
   time.sleep(8*(i+1))
 time.sleep(1.25)
for a in assets:
 pull(a)
 time.sleep(1.3)
