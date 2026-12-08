import os,re,json, urllib.request, urllib.parse,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
out=Path(__file__).parent
qs=["Perseverance rover twin OPTIMISM Mars Yard","Perseverance rover wheels test Mars","Mars rover JPL cleanroom first drive","NASA Mars rover rock climbing Mars Yard","NASA rover mobility test Curiosity","NASA Perseverance first drive Sol","Perseverance autonomous drive Mars","Mars rover Curiosity drive wheels video","Deep Space Network antenna dish rotation","NASA Mars operations rover team","NASA Mars spacecraft communications Deep Space Network new antenna","NASA Mars desert rover test robot autonomy navigation","Mars rover LIDAR stereo terrain navigation test","Perseverance rover NASA wheel close up first Martian drive",
"NASA rover mission operations Jet Propulsion Laboratory","Perseverance","Mars rover","Mars Yard","Curiosity rover","Deep Space Network","Goldstone","DSS-43","Mars Exploration Rover","rover test","DSN","Mars 2020 rover","Sojourner","Jezero","rover wheel","Opportunity rover","rover mobility"
]
def api(q):
 u='https://images-api.nasa.gov/search?'+urllib.parse.urlencode(dict(q=q,media_type='video',page_size=100))
 try:
  with urllib.request.urlopen(u,timeout=22) as r: v=json.load(r)
  return [dict(x["data"][0],collection=x["href"]) for x in v['collection']['items'] if x.get('data') and x.get('href')]
 except Exception as e: print(q,e,flush=True);return []
with ThreadPoolExecutor(max_workers=8) as w: hits=list(w.map(api,qs))
all={x['nasa_id']:x for group in hits for x in group}
(out/'indexed-footage-broad.json').write_text(json.dumps(list(all.values()),ensure_ascii=False,indent=2))
print('Found',len(all),'candidates (unverified)',flush=True)
direct={
'first-autonav':('https://assets.science.nasa.gov/content/dam/science/psd/mars/downloadable_items/4/6/46263_1-PIA24722-Perseverances_First_Autonav_Drive.mp4','https://science.nasa.gov/resource/perseverances-first-autonav-drive/'),
'autonav-terrain':('https://assets.science.nasa.gov/content/dam/science/psd/mars/downloadable_items/4/7/47165_PIA25215.mp4','https://science.nasa.gov/resource/autonav-drives-perseverance-forward/'),
'sol-200':('https://assets.science.nasa.gov/content/dam/science/psd/mars/videos/2024/6085_sol_200_autonav.mp4','https://science.nasa.gov/resource/perseverances-sol-200-auto-nav-drive/'),
'boulder':('https://assets.science.nasa.gov/content/dam/science/psd/photojournal/pia/pia26/pia26073/PIA26073.mov','https://science.nasa.gov/photojournal/perseverance-autonav-avoids-a-boulder/'),
'pinpoint':('https://assets.science.nasa.gov/content/dam/science/psd/photojournal/pia/pia26/pia26705/PIA26705.mp4','https://science.nasa.gov/photojournal/mars-global-localization-pinpoints-perseverances-location/'),
}
(out/'primary-motion.json').write_text(json.dumps(direct,indent=2))
def download(item):
 k,(u,s)=item; path=out/'samples'/f'{k}{Path(u).suffix}'
 try:
  if not path.exists():
   subprocess.run(['curl','-fsSL','--max-time','90',u,'-o',str(path)],check=True)
  subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(path),'-vf','fps=1/3,scale=256:-2,tile=4x2','-frames:v','1',str(out/'samples'/f'{k}.jpg')],check=True)
  print(k,path.stat().st_size,flush=True)
 except Exception as e: print(k,e,flush=True)
with ThreadPoolExecutor(max_workers=5) as w:list(w.map(download,direct.items()))
