"""Create a body preflight input manifest; never accepts private voice or files."""
import json,re,sys
from pathlib import Path
here=Path(__file__).parent
review=json.loads((here/'vetted-motion-candidates.json').read_text())
photos=json.loads((here/'tv-picture-sources.json').read_text())
visual_inputs={}
for aid,key,start,mode in [
    ('dog-threshold','curious-dog-frame',0.55,'portrait-ui-safe'),
    ('toaster-inside','toaster_inside',0.88,'fit-raster'),
    ('real-vacuum-wide','vacuum_alt',1.14,'fit-raster'),
    ('remote-room','viewer_tv_sofa',0.70,'fit-raster'),
    ('screen-remote','screen_remote',0.32,'portrait-mask-media'),
    ('price-receipt','receipt_shopping_pair',3.31,'crop-blank-receipt'),
    ('data-routes','viewer_tv_dim',5.64,'anchor-screen-pending'),
    ('screen-sampling','remote_detail',2.45,'anchor-screen-pending')
]:
    s=review[key]
    assert s['license']=='Pexels License' and s['sha256']
    visual_inputs[aid]=dict(id=aid,source_kind='Pexels video',ext='mp4',direct=s['source_url'],
       photo_page='https://www.pexels.com/video/'+re.search(r'/([0-9]+)/?$',s['source_url']).group(1)+'/',
       source_sha256=s['sha256'],license=s['license'],credit=s['credit'],in_s=start,duration=s['duration'],safe_crop=mode)
for key,x in photos['stills'].items():
    if key=='vizio-product-second-angle':continue
    assert x['sha256'] and x['licenses']
    visual_inputs[key]=dict(id=key,source_kind='Wikimedia still',ext=Path(x['title']).suffix[1:],direct=x['url'],
       photo_page=x['page'],source_sha256=x['sha256'],license=x['licenses'][0],credit=x['artist'])
for item in photos['documents']:
    key=item['id']
    visual_inputs[key]=dict(id=key,source_kind='Official public document',ext='pdf',direct=item['source'],
      source_sha256=item['sha256'],license='Citation / narrow identified evidence excerpt',credit='FTC' if key=='ftc-vizio' else 'Texas AG',
      page=1 if key=='ftc-vizio' else 14)
(here/'tv-vetted-media.json').write_text(json.dumps({'status':'public picture preflight only; no private content or audio','assets':visual_inputs},ensure_ascii=False,indent=2)+'\n')
