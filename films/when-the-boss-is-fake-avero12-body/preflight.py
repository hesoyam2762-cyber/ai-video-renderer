import concurrent.futures as cf
import hashlib,json,pathlib,subprocess,sys
root=pathlib.Path(sys.argv[1])
media=pathlib.Path('media')
media.mkdir(exist_ok=True)
report=pathlib.Path('proof')
report.mkdir(exist_ok=True)
def digest(p):
    with open(p,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
for folder,value in [('voice1','3adffe25f877a455b4b9a9c01ba60662ffa6f1c19b3acd2021aa736be06408a3'),('voice2','267bbf17025d86f7af867416ea2b550cdc15a38df06b99fe0a49581ce74f291d')]:
    p=pathlib.Path(folder)
    assert digest(p/'voice.wav')==value
    assert json.loads((p/'words.json').read_text())['voice_sha256']==value
opening=pathlib.Path('opening')/'AVERO-Bank-1.2-Opening-master.mp4'
v=json.loads(pathlib.Path('opening/verification.json').read_text())
assert v['frames']==1719 and v['rendered_duration']==57.30
assert v['voice_sha256']=='e63248127775b4ed700d47044412e8113133cc370582b95a160fd459e0d46f43'
def call(*args): return subprocess.run(args,capture_output=True,check=True)
def check(line):
    name,kind,url,credit,canonical=line.split('|')
    out=media/name
    try:
        if not out.exists() or out.stat().st_size==0:
            tmp=out.with_suffix(out.suffix+'.tmp')
            call('curl','-fLsS','--connect-timeout','8','--max-time','60','--retry','2','--retry-max-time','90','-A','AVERO documentary media validation','-o',str(tmp),url)
            tmp.replace(out)
        target=report/(out.stem+'.jpg')
        if kind!='source':
            probe=json.loads(call('ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height:format=duration','-of','json',str(out)).stdout)
            call('ffmpeg','-y','-loglevel','error','-threads','1','-filter_threads','1','-i',str(out),'-vf','scale=640:-2','-frames:v','1','-threads','1',str(target))
        else:
            call('pdftoppm','-f','1','-l','1','-r','110','-jpeg',str(out),str(report/out.stem))
            probe={}
        return dict(name=name,kind=kind,credit=credit,source=canonical,probe=probe,sha256=digest(out))
    except (subprocess.CalledProcessError,OSError) as exc:
        return dict(name=name,kind=kind,source=url,error=str(exc),stderr=getattr(exc,'stderr',b'').decode()[:1200])
with cf.ThreadPoolExecutor(4) as pool:
    entries=list(pool.map(check,(root/'media.tsv').read_text().splitlines()))
(report/'assets.json').write_text(json.dumps(entries,indent=2))
for x in entries:
    if 'error' in x: print(x['name'],x.get('stderr',''),flush=True)
assert sum(x['kind']=='live' and 'sha256' in x for x in entries)>=8 and sum(x['kind']=='still' and 'sha256' in x for x in entries)>=5
