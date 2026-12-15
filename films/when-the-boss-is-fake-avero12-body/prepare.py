"""Converts source graphic layers into sharp 1080 transparent plates; no original footage touched."""
import argparse, concurrent.futures, json, pathlib, subprocess
P=argparse.ArgumentParser()
P.add_argument('episode',type=pathlib.Path)
P.add_argument('media',type=pathlib.Path)
P.add_argument('--seoul-proof',action='store_true')
a=P.parse_args()
a.media.mkdir(exist_ok=True,parents=True)
subprocess.run(['python',str(a.episode/'seoul.py'),str(a.episode/'chapters/seoul'),str(a.media/'seoul-shots.json')],check=True)
work=[]
for folder in [a.episode/'plates',*sorted((a.episode/'chapters').glob('*'))]:
    for image in folder.glob('*.svg'):
        dest=a.media/folder.name/(image.stem+'.png')
        work.append((image,dest))
def render(pair):
    image,dest=pair
    dest.parent.mkdir(exist_ok=True,parents=True)
    subprocess.run(['inkscape',str(image),'--export-type=png',f'--export-filename={dest}','--export-width=1920','--export-height=1080'],check=True,capture_output=True)
with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(render,work))
if a.seoul_proof:
    shots=json.loads((a.media/'seoul-shots.json').read_text())
    plan=[dict(s,first=round(30*l),last=round(30*r)-1,intent=intent) for _,l,r,s,intent in shots]
    assert all(v['last']+1==p['first'] for v,p in zip(plan,plan[1:]))
    (a.media/'seoul-plan.json').write_text(json.dumps(plan))
