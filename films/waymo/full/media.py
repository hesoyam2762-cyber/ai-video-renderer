from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,sys,subprocess,re,hashlib,traceback,threading,urllib.parse,time,email.utils,datetime
work=Path(sys.argv[1]); dest=work/'assets';dest.mkdir(exist_ok=True)
shots=json.loads((work/'full-timeline.json').read_text())['shots']
def run(*a):return subprocess.check_output(a,stderr=subprocess.STDOUT)
def ff(*a):return run('ffmpeg','-nostdin','-v','error','-threads','2','-y',*a)
raw=work/'source-cache';raw.mkdir(exist_ok=True)
commons_gate=threading.Lock()
next_commons=0.
commons_blocked=False
lock_index={}; lock_write=threading.Lock()
def retry_after(s):
 try:return max(0.,float(s))
 except (ValueError,TypeError):
  try:return max(0.,(email.utils.parsedate_to_datetime(s)-datetime.datetime.now(datetime.timezone.utc)).total_seconds())
  except (ValueError,TypeError,OverflowError,AttributeError):return 0.
def cooldown(headers):
 matches=re.findall(r'^retry-after:\s*(.*?)\s*$',headers,flags=re.I|re.M)
 return max((retry_after(s) for s in matches),default=0.)
def fetch_commons(url,t):
 # One serial queue for this host. Back off globally on 429; honor server timing.
 global next_commons,commons_blocked
 headers=t.with_suffix('.headers')
 for attempt in range(6):
  with commons_gate:
   if commons_blocked:raise RuntimeError('Commons rate window still closed; preserve completed assets')
   time.sleep(max(0.,next_commons-time.monotonic()))
   p=subprocess.run(['curl','-LsS','--connect-timeout','12','--max-time','105','-A','AVERO evidence production; credited source media','-D',str(headers),'-w','%{http_code}',url,'-o',str(t)],capture_output=True,text=True)
   h=headers.read_text(errors='replace') if headers.exists() else ''
   next_commons=time.monotonic()+3.
   code=p.stdout.strip()
   if p.returncode==0 and code in ('200','206'):return
   if code=='429':
    delay=max(cooldown(h),min(600,60*2**attempt))
    next_commons=time.monotonic()+delay
    if attempt==5 or delay>900:commons_blocked=True
    print(f'Commons limited requests; next permitted attempt in {delay:.0f}s ({attempt+1}/6)',flush=True)
    if commons_blocked:break
   elif code in ('000','408','500','502','503','504') or p.returncode:
    delay=max(cooldown(h),min(120,12*2**attempt))
    next_commons=time.monotonic()+delay
   else:raise RuntimeError(f'Commons HTTP {code}')
 raise RuntimeError(f'Commons did not complete after paced retries (HTTP {code})')
def download(query):
 h=hashlib.sha256(query.encode()).hexdigest()
 p=raw/(h+'.source')
 # Fetch the same credited source once, even if a different excerpt/crop needs it.
 with lock_write:lock=lock_index.setdefault(h,threading.Lock())
 with lock:
  if p.is_file():return p
  t=p.with_suffix('.partial')
  if 'wikimedia.org' in urllib.parse.urlsplit(query).netloc:fetch_commons(query,t)
  else:run('curl','-fLsS','--connect-timeout','9','--retry','2','--retry-max-time','145','--max-time','65','-A','AVERO evidence production; credited source media',query,'-o',str(t))
  t.rename(p)
 return p
def item(s):
 if s['kind']=='motion':return None
 ident=s['id']; query,page=(s['image_or_clip']+'#').split('#')[:2]; page=int(page.split('=')[1]) if page.startswith('page=') else 1
 print(ident,'fetch',query,flush=True)
 a=download(query)
 with a.open('rb') as binary:sha=hashlib.file_digest(binary,'sha256').hexdigest()
 video=s['kind']=='video'; out=dest/(ident+('.mp4' if video else '.jpg'))
 if video:
  dt=(s['end']-s['lo'])/30
  offset=float(s.get('offset',s.get('source_start',s.get('in_point',s.get('source_in_seconds',0)))) or 0)
  meta=json.loads(run('ffprobe','-v','error','-show_entries','format=duration','-of','json',str(a)))
  length=float(meta['format']['duration'])
  if length+.025<dt:raise ValueError((ident,'live duration shorter than window',length,dt))
  offset=min(offset,max(0,length-dt-.05))
  ff('-ss',f'{offset:.4f}','-i',str(a),'-t',str(dt),'-an','-vf','fps=30,scale=1600:900:force_original_aspect_ratio=decrease:force_divisible_by=2,setsar=1','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',str(out))
 else:
  b=a
  if a.open('rb').read(5)==b'%PDF-':
   base=dest/(ident+'-paper');run('pdftoppm','-f',str(page),'-l',str(page),'-singlefile','-scale-to','2110','-jpeg',str(a),str(base));b=base.with_suffix('.jpg')
  crop=s.get('crop')
  filters=[]
  if crop and isinstance(crop,list) and len(crop)==4 and all(0<=float(z)<=1 for z in crop):
   l,t,r,bt=crop;assert r>l and bt>t,crop
   filters.append(f'crop=iw*{r-l}:ih*{bt-t}:iw*{l}:ih*{t}')
  filters.append("scale='min(1920,iw)':-2")
  ff('-i',str(b),'-vf',','.join(filters),'-frames:v','1','-q:v','2',str(out))
  if b!=a:b.unlink()
 print(ident,sha,query,flush=True)
 return {'id':ident,'downloaded_sha256':sha,'source':s['source'],'direct':s['image_or_clip']}
def wrapped(s):
 try:return item(s)
 except Exception as e:
  detail=(getattr(e,'output',b'') or b'').decode('utf-8','replace')[-650:]
  msg={'id':s['id'],'url':s.get('image_or_clip'),'error':str(e),'detail':detail}
  print('::warning::Media audit failed for '+json.dumps(msg,ensure_ascii=False),flush=True)
  return msg
with ThreadPoolExecutor(max_workers=8) as pool: entries=[x for x in pool.map(wrapped,shots) if x]
good=[x for x in entries if 'downloaded_sha256' in x]; bad=[x for x in entries if 'error' in x]
(work/'credits.json').write_text(json.dumps(good,ensure_ascii=False,indent=2))
(work/'media-audit.json').write_text(json.dumps({'passed':len(good),'failed':bad},ensure_ascii=False,indent=2))
if bad: raise SystemExit(f'{len(bad)} source failures; see audit artifact, no substituted media')

