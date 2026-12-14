"""Render only absolute frames changed by the art QC. Order is independent of spans."""
import hashlib,json,os,subprocess,sys
from itertools import groupby
from pathlib import Path
ROOT=Path(os.environ['FILM']).resolve()
def plan():
    e=json.loads((ROOT/'shot-corrections.json').read_text())['edits']
    a=[(e1['block'],f) for e1 in e for first,stop in e1['shots'] for f in range(first,stop)]
    assert len(a)==1224 and list(dict.fromkeys(f for _,f in a))==[f for _,f in a]
    assert [f for _,f in a]==sorted(f for _,f in a)
    return a
def run(*a,**kw):
    subprocess.run([str(x) for x in a],check=True,**kw)
def range_rows(rows):
    for _,g in groupby(enumerate(rows),lambda x:(x[1][0],x[1][1]-x[0])):
        part=[p for _,p in g]
        yield part[0][0],part[0][1],part[-1][1]
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
M=plan(); n=len(M)
if sys.argv[1]=='plan':
    rows=[dict(i=i,first=i*n//20,stop=(i+1)*n//20) for i in range(20)]
    assert [f for r in rows for f in range(r['first'],r['stop'])]==list(range(n))
    with open(os.environ['GITHUB_OUTPUT'],'a') as f:print('matrix='+json.dumps(dict(include=rows)),file=f)
elif sys.argv[1]=='render':
    a,b,idx=map(int,sys.argv[2:]); subset=M[a:b]
    work=Path(os.environ['RUNNER_TEMP']); png=work/'correction-png'; png.mkdir()
    out=Path('part');out.mkdir(exist_ok=True)
    env=os.environ.copy();env['AVERO_FRAMES']=str(png);env['AVERO_MEDIA']=str(work/'media')
    for block,first,last in range_rows(subset):
        folder=ROOT.parent/block
        run(work/'avero-blender/blender','-b','-t','4','--python-exit-code','1','--python',folder/'sequence.py','--',first,last,folder/'schedule.json',env=env)
    actual=sorted(png.glob('f*.png')); assert [p.name for p in actual]==[f'f{f:06d}.png' for _,f in subset]
    manifest=[]
    for i,((block,f),p) in enumerate(zip(subset,actual)):
        manifest.append(dict(frame=f,sha256=sha(p),source=block))
        p.rename(png/f'p{i:05d}.png')
    (out/f'index-{idx}.json').write_text(json.dumps(manifest))
    run('ffmpeg','-v','error','-framerate','30','-i',png/'p%05d.png','-frames:v',len(subset),'-an','-c:v','libx264','-preset','fast','-crf','15','-threads','4','-pix_fmt','yuv420p',out/f'chunk-{idx}.mp4')
elif sys.argv[1]=='assemble':
    files=Path('parts'); out=Path('output');out.mkdir(exist_ok=True)
    rows=[]; lines=[]
    for i in range(20):
        sub=json.loads((files/f'index-{i}.json').read_text()); rows+=sub
        p=(files/f'chunk-{i}.mp4').resolve()
        probe=subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=nb_frames','-of','csv=p=0',str(p)],text=True).strip()
        assert int(probe)==len(sub)
        lines.extend([f"file '{p}'",f"duration {len(sub)/30:.9f}"])
    assert [(r["source"],r["frame"]) for r in rows]==M
    lst=out/'concat.txt';lst.write_text('\n'.join(lines)+'\n')
    p=out/'AVERO-Art-Corrections.mp4'
    run('ffmpeg','-v','error','-f','concat','-safe','0','-i',lst,'-c:v','copy','-movflags','+faststart',p)
    run('ffmpeg','-v','error','-xerror','-i',p,'-f','null','-')
    (out/'patch-map.json').write_text(json.dumps(dict(frames=n,sha256=sha(p),frames_manifest=rows)))
