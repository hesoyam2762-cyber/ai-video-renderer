from pathlib import Path
import hashlib,json,math,sys
from PIL import Image,ImageDraw
src=Path(sys.argv[1]);out=Path(sys.argv[2])
assert hashlib.sha256(src.read_bytes()).hexdigest()=='6866c877d39cba9c357620878839b336d569f8c662d3cfab4cb1dbe2d39c977f', 'Natural Earth snapshot differs'
d=json.loads(src.read_text());w,h=2304,1192
im=Image.new('RGB',(w,h),(12,23,37));g=ImageDraw.Draw(im)
start=79;bottom=-62
def xy(v):
 lon,lat=v[:2]
 return (66+(w-132)*(lon+180)/360,45+(h-90)*(start-lat)/(start-bottom))
colors={'USA':'#A9BED0','CHN':'#FFB16A'}
assert {f['properties']['ISO_A3'] for f in d['features']}>=colors.keys()
for f in d['features']:
 p=f['properties']; c=colors.get(p['ISO_A3'],'#344B61')
 if p['ADMIN']=='Antarctica':continue
 coords=f['geometry']['coordinates']; kind=f['geometry']['type']
 for poly in coords if kind=='MultiPolygon' else [coords]:
  ext=poly[0]
  if max(v[1] for v in ext)<bottom:continue
  g.polygon([xy(v) for v in ext],fill=c,outline='#142536',width=2)
  for interior in poly[1:]:g.polygon([xy(v) for v in interior],fill='#0C1725')
# No implied connection or direction of flow, no invented locations.
for v,c in [((-99,39),'#F1F4F6'),((103,35),'#FFB16A')]:
 x,y=xy(v);g.ellipse((x-8,y-8,x+8,y+8),fill=c,outline='#07101B',width=2)
out.parent.mkdir(parents=True,exist_ok=True);im.save(out)
print('Mapped geometry shown as represented in the Natural Earth dataset.')
