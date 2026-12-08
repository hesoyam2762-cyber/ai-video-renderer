import urllib.request,re,html,json,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
P=Path('media/expanded')
sources={
'cadre-cleanroom':'https://science.nasa.gov/photojournal/nasas-cadre-rover-takes-an-autonomous-drive/',
'axel-climb':'https://www.jpl.nasa.gov/videos/axel-rover/',
'percy-sol130':'https://science.nasa.gov/resource/perseverance-rover-camera-view-of-long-autonomous-drive/',
'athlete-climb':'https://www-robotics.jpl.nasa.gov/gallery/athlete-climbing-2006/',
'cadre-obstacle':'https://science.nasa.gov/photojournal/cadre-mini-rover-drives-over-a-rock/',
'percy-hazard-telemetry':'https://science.nasa.gov/resource/how-perseverance-thinks-while-driving/',
'prototype-field':'https://www.jpl.nasa.gov/images/pia26701-desert-field-test-with-nasa-advanced-rover-prototype/',
}
def scan(ku):
 k,u=ku
 try:
  with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=23) as r:t=html.unescape(r.read().decode(errors='replace')).replace('\\/','/')
  a=[x for x in re.findall(r'https?://[^\s"<>\\]+?\.(?:mp4|mov|webm|wmv)(?=[?\s"<>\\])',t,re.I)]
  for x in re.findall(r'["\'](/[^\s"<>]+?\.(?:mp4|mov|webm|wmv))["\']',t,re.I): a.append(urllib.parse.urljoin(u,x))
  a=list(dict.fromkeys(x for x in a if not re.search('intro|header|hero',x,re.I)))
  (P/f'{k}.json').write_text(json.dumps({'credit':'verify page','source':u,'direct_candidates':a,'counted_as_real':False},indent=2))
  if not a:return
  q=next((x for x in a if '1920' in x),a[0]);f=P/(k+Path(q).suffix)
  subprocess.run(['curl','-fsSL','--max-time','90',q,'-o',str(f)],check=True)
  subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(f),'-vf','fps=1/3,scale=256:-2,tile=4x2','-frames:v','1',str(f.with_suffix('.jpg'))],check=True)
  print(k,'ready to review',flush=True)
 except Exception as e: print(k,e,flush=True)
with ThreadPoolExecutor(max_workers=7) as e:list(e.map(scan,sources.items()))
