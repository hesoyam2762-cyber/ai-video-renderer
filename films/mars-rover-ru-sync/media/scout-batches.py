from pathlib import Path
import urllib.request,urllib.parse,json,subprocess,re,sys
from concurrent.futures import ThreadPoolExecutor
q=json.loads(Path(sys.argv[1]).read_text())
batch=int(sys.argv[2]); out=Path('scout');out.mkdir(exist_ok=True)
enc=lambda u:urllib.parse.quote(u,safe='/:~%?&=#')
def prep(i):
    x=q[i];audit=dict(x)
    src=out/f'{i:03}.input'
    try:
        req=urllib.request.Request(enc(x['collection']),headers={'User-Agent':'AVERO archival editorial review'})
        with urllib.request.urlopen(req,timeout=35) as f: urls=json.load(f)
        media=[u for u in urls if u.endswith(('.mp4','.mov'))]
        u=next((x for x in media if '~medium' in x),None) or next((x for x in media if '~small' in x),None) or media[0]
        audit.update(preview=u,natives=[v for v in media if re.search('~(orig|large)',v)] or media[:1])
        subprocess.run(['curl','-fLsS','--retry','2','--max-time','90',enc(u),'-o',str(src)],check=True)
        for start,end,tag in [(0,80,'start'),(80,160,'next')]:
            jpg=out/f'{i:03}-{tag}.jpg'
            subprocess.run(['ffmpeg','-nostdin','-v','error','-threads','2','-ss',str(start),'-i',str(src),'-t',str(end-start),'-vf','fps=1/10,scale=256:-2,tile=4x2','-frames:v','1','-y',str(jpg)],check=True)
        audit['review']='not yet approved; footage must be visually checked'
    except Exception as e: audit['issue']=str(e)
    finally: src.unlink(missing_ok=True)
    (out/f'{i:03}.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2))
    print(i,audit.get('issue','frames extracted'),flush=True)
with ThreadPoolExecutor(max_workers=2) as ex:list(ex.map(prep,range(batch,len(q),8)))
