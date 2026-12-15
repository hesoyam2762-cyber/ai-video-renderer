"""Converts source graphic layers into sharp 1080 transparent plates; no original footage touched."""
import argparse, concurrent.futures, json, pathlib, subprocess
P=argparse.ArgumentParser()
P.add_argument('episode',type=pathlib.Path)
P.add_argument('media',type=pathlib.Path)
P.add_argument('--seoul-proof',action='store_true')
P.add_argument('--full',action='store_true')
a=P.parse_args()
a.media.mkdir(exist_ok=True,parents=True)
subprocess.run(['python',str(a.episode/'seoul.py'),str(a.episode/'chapters/seoul'),str(a.media/'seoul-shots.json')],check=True)
if a.full:
    import os
    subprocess.run(['python',str(a.episode/'chapters/payments/build.py'),str(a.episode/'chapters/payments')],env={**os.environ,'AVERO_SVG_ONLY':'1'},check=True)
    for name in ('identity','bridge','trust'):
        subprocess.run(['python',str(a.episode/f'{name}.py'),str(a.episode/f'chapters/{name}'),str(a.media/f'{name}-shots.json')],check=True)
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

if a.full:
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i','opening/AVERO-Bank-1.2-Opening-master.mp4','-frames:v','1','-threads','1',str(a.media/'opening-motif.jpg')],check=True)
    subprocess.run(['pdftoppm','-f','1','-l','1','-r','175','-png',str(a.media/'fincen.pdf'),str(a.media/'fincen-doc')],check=True)
    from PIL import Image,ImageOps
    pdf=Image.open(a.media/'fincen-doc-1.png').convert('RGB')
    w,h=pdf.size
    crop=pdf.crop((round(w*.027),round(h*.035),round(w*.975),round(h*.32)))
    preview=Image.new('RGB',(1920,1080),(247,241,231))
    crop=ImageOps.contain(crop,(1670,730),Image.Resampling.LANCZOS)
    preview.paste(crop,((1920-crop.width)//2,90))
    preview.save(a.media/'fincen-heading.png')
    subprocess.run(['python',str(a.episode/'join.py'),str(a.episode),str(a.media)],check=True)
