"""Acquire original media; verify identities before staging any assets."""
import concurrent.futures
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import urllib.request

ROOT=Path(__file__).resolve().parent
MEDIA=Path(sys.argv[1]).resolve()
MEDIA.mkdir(parents=True,exist_ok=True)
ORIGINALS={
 'flyer.mp4':('https://d34w7g4gy10iej.cloudfront.net/video/2606/DOD_111785876/DOD_111785876.mp4','95b071fcafa30d20c1cf33e2e91d95b347fc90e72d8eec96734a49cb65344cc0'),
 'rack.jpg':('https://d1ldvf68ux039x.cloudfront.net/thumbs/photos/2409/8665132/2000w_q95.jpg','a1bab921eeb3e16a81e74161da700efe87ef0d9d4880c403997d1e64f95a46dc'),
 'fire.mp4':('https://d34w7g4gy10iej.cloudfront.net/video/2006/DOD_107872592/DOD_107872592.mp4','6809cbce15762d9e2aded7f89c2508eadda9ee99a46b3cddefe53839886ae4de'),
 'power.mp4':('https://d34w7g4gy10iej.cloudfront.net/video/2305/DOD_109627288/DOD_109627288.mp4','5f32be396e874d9b07eb9ce267355dd5d7826f7b26641370cbad5d97e489298c'),
 'hydro.mp4':('https://d34w7g4gy10iej.cloudfront.net/video/2601/DOD_111494162/DOD_111494162.mp4','3e881216644f5144d4934bd1bbe901dd44c2e2805b50e75e0f0978bddcc2ffe5')
}
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for piece in iter(lambda:f.read(1048576),b''):h.update(piece)
 return h.hexdigest()
def obtain(item):
 name,(url,digest)=item;dest=MEDIA/name
 if not dest.exists() or sha(dest)!=digest:
  subprocess.run(['curl','--fail','-L','--retry','3',url,'-o',str(dest)],check=True)
 if sha(dest)!=digest:raise ValueError(name+' verification failed')
with concurrent.futures.ThreadPoolExecutor(4) as workers:list(workers.map(obtain,ORIGINALS.items()))
for name in ('Regular','Medium','SemiBold'):
 url=f'https://raw.githubusercontent.com/IBM/plex/master/packages/plex-sans/fonts/complete/ttf/IBMPlexSans-{name}.ttf'
 if not (MEDIA/(name+'.ttf')).exists():urllib.request.urlretrieve(url,MEDIA/(name+'.ttf'))
from PIL import Image,ImageOps
with Image.open(ROOT/'media/meter-nj.jpg') as im:
 ImageOps.exif_transpose(im).save(MEDIA/'meter.png')

shutil.copyfile(ROOT/"media/nj-street.jpg",MEDIA/"street.jpg")
