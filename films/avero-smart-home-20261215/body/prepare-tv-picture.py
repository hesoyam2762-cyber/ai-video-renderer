"""Private-data-free staging from already verified public TV body source hashes."""
import hashlib
import json
import subprocess as sp
import sys
import os
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps

here=Path(__file__).parent
manifest=json.loads((here/'tv-picture-contract.json').read_text())
ranges=json.loads((here/'tv-ranges.json').read_text())['include']
base=Path(sys.argv[1]).resolve();original=base/'originals';dest=base/'bundles'
for k in (base,original,dest):k.mkdir(parents=True,exist_ok=True)
assert len(ranges)==20 and ranges[0]['first']==manifest['in'] and ranges[-1]['last']==manifest['out']-1
assert all(a['last']+1==b['first'] for a,b in zip(ranges,ranges[1:]))
asset=manifest['assets'];mats={}
for k,v in asset.items():
    u=v['direct']
    assert u.startswith(('https://www.pexels.com/download/video/','https://upload.wikimedia.org/wikipedia/commons/'))
    assert v['ext'] in ('mp4','jpg','png')
    f=original/(k+'.'+v['ext'])
    if not f.exists():sp.run(['curl','-fsSL','--retry','2','--max-time','90','-o',str(f),u],check=True)
    observed=hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
    assert observed==v['source_sha256'], (k,observed)
    mats[k]=f

def font(size,regular=False):
    return ImageFont.truetype(os.environ['AVERO_STUDY_FONT_REG' if regular else 'AVERO_STUDY_FONT'],size)
def put(draw,pos,data,sz,color='#F3F4F8',reg=False):
    draw.text(pos,data,font=font(sz,reg),fill=color)
def tile(src,at,window,bg):
    im=ImageOps.exif_transpose(Image.open(src)).convert('RGB')
    # No stretch, preserve actual specimen geometry on a designed photo plate.
    if im.width<window[0] and im.height<window[1]:window=(im.width,im.height)
    im.thumbnail(window,Image.Resampling.LANCZOS)
    x,y=at
    bg.paste(im,(x+(window[0]-im.width)//2,y+(window[1]-im.height)//2))

def make_still(s,where):
    k=s['asset']
    bg=Image.new('RGB',(1920,1080),'#171625')
    dd=ImageDraw.Draw(bg)
    if s['mode']=='official-summary':
        if s['plate']=='vizio-case-summary':
            dd.rounded_rectangle((176,152,1744,925),radius=34,fill='#F3F4F8')
            dd.rectangle((183,364,1737,370),fill='#3658EE')
            put(dd,(240,200),'FTC + NEW JERSEY',66,'#171625')
            put(dd,(240,442),'VIZIO',142,'#3658EE')
            put(dd,(240,680),'Federal complaint / February 2017',49,'#171625',True)
            put(dd,(240,790),'SOURCE SUMMARY / NOT A DOCUMENT IMAGE',46,'#354272')
        else:
            dd.rectangle((155,117,1765,974),fill='#14342E')
            dd.rectangle((210,196,232,840),fill='#A9E9CC')
            put(dd,(301,211),'VIZIO’S POSITION',69,'#A9E9CC')
            put(dd,(301,438),'No admission of wrongdoing',76,'#FFFFFF')
            put(dd,(301,591),'Vizio said viewing data was not joined to',54,'#F0F5FF',True)
            put(dd,(301,665),'names or contact details.',54,'#F0F5FF',True)
            put(dd,(301,828),'COMPANY STATEMENT / SUMMARY',49,'#A9E9CC')
    elif s['mode']=='illustrated':
        dd.rectangle((82,88,1838,985),fill='#260F2A')
        # Seam separates an actual animal image from the deliberate fictional wardrobe joke.
        tile(mats[s['source_key']],(146,150),(1050,760),bg)
        dd.polygon([(1278,828),(1382,469),(1464,400),(1565,443),(1635,784),(1587,897),(1347,897)],fill='#E2A35B')
        dd.polygon([(1382,469),(1474,588),(1557,458),(1519,777),(1462,848)],fill='#AD6E35')
        dd.line([(1382,469),(1467,581),(1446,732),(1482,833)],fill='#F7F1E7',width=7)
        put(dd,(1250,220),'A RACCOON',50)
        put(dd,(1250,302),'IN A TRENCH COAT?',37,'#FFBC45')
        put(dd,(128,920),'ILLUSTRATION',39)
    elif k=='air-fryer-commons':
        dd.rectangle((128,144,1792,938),fill='#F7F1E7')
        tile(mats[s['source_key']],(194,172),(734,688),bg)
        put(dd,(1035,420),'AIR FRYER',75,'#171625')
        put(dd,(1035,526),'PRODUCT EXAMPLE',40,'#007D82')
    elif k=='vizio-remote':
        dd.rectangle((131,128,1789,941),fill='#1B293F')
        tile(mats[s['source_key']],(267,164),(599,708),bg)
        put(dd,(1000,400),'VIZIO',101)
        put(dd,(1000,543),'PRODUCT EXAMPLE',42,'#BDB1F4')
    elif k=='direct-tv-example':
        dd.rectangle((148,150,1772,940),fill='#F3F4F8')
        tile(mats[s['source_key']],(220,204),(1000,700),bg)
        put(dd,(1200,453),'THE PRICE',61,'#171625')
        put(dd,(1200,543),'ON THE BOX',45,'#3658EE')
        dd.polygon([(1234,643),(1292,601),(1534,601),(1534,733),(1292,733),(1234,691)],fill='#E6DDFB')
        dd.ellipse((1264,652,1285,673),outline='#3658EE',width=3)
        dd.line((1304,664,1513,664),fill='#3658EE',width=4)
    else:
        tile(mats[s['source_key']],(190,83),(1540,866),bg)
    if s.get('attribution'):
        put(dd,(114,1002),s['attribution'],32,'#F0F5FF',True)
    bg.save(where)
# Body artwork source plates are not the video render. Final frames are rendered in Blender.
for s in manifest['scenes']:
    if s['kind']=='still':make_still(s,original/(s['id']+'-design.png'))
# Gallery of exact on-screen reconstruction/stock plates is a separate internal preflight result.
gallery=base/'review';gallery.mkdir(exist_ok=True)
for rr in ranges:
    i=rr['i'];b=dest/str(i);b.mkdir(exist_ok=True)
    rangeset=[]
    for s in manifest['scenes']:
        a=max(s['start'],rr['first']);z=min(s['stop'],rr['last']+1)
        if a>=z:continue
        row=dict(s,part_first=a,part_last=z-1,media=None)
        if s['kind']=='still':
            f=b/(s['id']+'.png')
            f.write_bytes((original/(s['id']+'-design.png')).read_bytes())
            if not (gallery/f.name).exists():(gallery/f.name).write_bytes(f.read_bytes())
            row['media']=f.name
        elif s['kind']=='live':
            f=b/(s['id']+'.mkv')
            v=mats[s['source_key']]
            wide='scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1'
            port='scale=1120:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x171625,setsar=1'
            mode=s['mode']
            assert mode in ('wide','portrait','dog-crop')
            if mode=='dog-crop':port='crop=iw:1900:0:950,scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x171625,setsar=1'
            sp.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(s['source_start']+(a-s['start'])/30),'-i',str(v),'-vf','fps=30,'+(wide if mode=='wide' else port),
             '-frames:v',str(z-a),'-an','-c:v','ffv1','-level','3','-threads','2',str(f)],check=True)
            row['media']=f.name
            shot=gallery/(s['id']+'.png')
            if not shot.exists():
                sp.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(f),'-frames:v','1',str(shot)],check=True)
        rangeset.append(row)
    if any(x['asset']=='acr-inputs' for x in rangeset):
        for k in ('exact-cable-box','real-game-console','exact-streaming-stick'):
            f=mats[k]
            (b/(k+'.jpg')).write_bytes(f.read_bytes())
    (b/'job.json').write_text(json.dumps(rangeset,ensure_ascii=False)+'\n')
