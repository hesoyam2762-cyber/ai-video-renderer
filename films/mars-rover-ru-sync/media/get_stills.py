from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
import subprocess,json
P=Path('media/selected-stills')
ids={26379:'реальные следы на склоне',24429:'колесо, макро Hazcam',25658:'камень перед навигационной камерой',25171:'отдельные реальные следы',26071:'вычисленная полоса габарита',26373:'вид вверх по склону',26378:'участок на середине подъёма',25963:'поле валунов',26726:'марсоход на орбитальном снимке',26754:'аннотированный маршрут Broom Point',22071:'другой аппарат, тени',24746:'анаглиф из стереопары',26704:'склейка стереопар',26645:'реальный план и факт'}
def get(item):
 i,tag=item
 ext='png' if i in (26754,26704) else 'jpg'
 url=f'https://assets.science.nasa.gov/content/dam/science/psd/photojournal/pia/pia{str(i)[:2]}/pia{i}/PIA{i}.{ext}'
 f=P/f'{i}.{ext}'
 try:
  subprocess.run(['curl','-fsSL','--max-time','35',url,'-o',str(f)],check=True)
  im=Image.open(f); size=im.size
  im.thumbnail((300,182));im.convert('RGB').save(P/f'p{i}.jpg')
  (P/f'{i}.json').write_text(json.dumps({'id':i,'description':tag,'native':size,'source_url':url,'type':'still or annotated still','needs_editorial_check':True},ensure_ascii=False))
  print(i,size,flush=True)
 except Exception as e: print(i,e,flush=True)
with ThreadPoolExecutor(max_workers=8) as w:list(w.map(get,ids.items()))
