"""Public-source-only Texas/Ring timeline staging; no public export of narration."""
import sys,json,hashlib,subprocess as sp,os
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter

here=Path(__file__).parent
tag=os.environ['AVERO_DEVICES_BATCH']
assert tag in ('devices','finale')
manifest=json.loads((here/(tag+'-batch-contract.json')).read_text())
ranges=json.loads((here/(tag+'-batch-ranges.json')).read_text())['include']
base=Path(sys.argv[1]).resolve();original=base/'originals';dest=base/'bundles';gallery=base/'review'
for k in (base,original,dest,gallery):k.mkdir(parents=True,exist_ok=True)
assert len(ranges)==20 and ranges[0]['first']==manifest['in'] and ranges[-1]['last']==manifest['out']-1
assert all(a['last']+1==b['first'] for a,b in zip(ranges,ranges[1:]))
asset=manifest['assets'];mats={}
for k,v in asset.items():
    u=v['direct']
    assert u.startswith(('https://www.pexels.com/download/video/','https://upload.wikimedia.org/wikipedia/commons/'))
    assert v['ext'] in ('mp4','jpg','png')
    f=original/(k+'.'+v['ext'])
    sp.run(['curl','-fsSL','--retry','2','--max-time','90','-o',str(f),u],check=True)
    observed=hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
    assert observed==v['source_sha256'], (k,observed)
    mats[k]=f
def font(size,regular=False):
    return ImageFont.truetype(os.environ['AVERO_STUDY_FONT_REG' if regular else 'AVERO_STUDY_FONT'],size)
def put(draw,x,y,value,sz,color='#F3F4F8',reg=False,max_width=1670):
    # Wrap evidence instead of clipping it; minimum font size is independent of the line count.
    words=value.split()
    lineno=0;ss=''
    for w in words:
        line=(ss+' '+w).strip()
        n=draw.textbbox((0,0),line,font=font(sz,reg))[2]
        if ss and n>max_width:
            draw.text((x,y+lineno*(sz+14)),ss,font=font(sz,reg),fill=color);lineno+=1;ss=w
        else:ss=line
    draw.text((x,y+lineno*(sz+14)),ss,font=font(sz,reg),fill=color)
    return lineno+1
def photo(src,at,window,bg):
    im=ImageOps.exif_transpose(Image.open(src)).convert('RGB');im.thumbnail(window,Image.Resampling.LANCZOS)
    x,y=at
    bg.paste(im,(x+(window[0]-im.width)//2,y+(window[1]-im.height)//2))
def soften_example_screen(im):
    # This stock phone is in the left half, never presented as a settings UI.
    w,h=im.size
    mask=Image.new('L',(w,1))
    mask.putdata([max(0,min(255,round(255*(.67-x/w)/.22))) for x in range(w)])
    return Image.composite(im.filter(ImageFilter.GaussianBlur(radius=w*.027)),im,mask.resize((w,h)))
def still(row,path):
    card=row.get('card');k=row.get('transfer')
    colors=[
      ('#2A132A','#FFBC45','#F0F5FF'),
      ('#F3F4F8','#3658EE','#171625'),
      ('#14342E','#A9E9CC','#F0F5FF'),
      ('#244FE5','#E1F05B','#F0F5FF'),
    ]
    n=int(row['id'].split('-')[-1])
    bg,accent,fg=colors[n%len(colors)]
    img=Image.new('RGB',(1920,1080),bg)
    g=ImageDraw.Draw(img)
    if card:
        a,b,c,e=card
        if k:
            photo(mats[k],(1010,95),(806,810),img)
            g.rectangle((100,183,120,670),fill=accent)
            put(g,163,200,a,65,fg,max_width=775)
            put(g,163,397,b,52,accent,max_width=770)
            put(g,163,611,e,39,fg,True,max_width=750)
            put(g,1110,948,'Photo / '+asset[k]['artist']+' / '+asset[k]['license'],28,fg,True,max_width=700)
        else:
            g.rounded_rectangle((151,104,1769,250),radius=15,fill=accent)
            put(g,208,139,a,57,'#171625' if n%4!=1 else '#F0F5FF',max_width=1490)
            put(g,198,386,b,77,fg,max_width=1520)
            g.line((205,600,1702,600),fill=accent,width=3)
            put(g,202,675,e,48,fg,True,max_width=1480)
        put(g,167,955,c,34,fg,True,max_width=1436 if not k else 865)
        if not k and not row['design'].startswith('case_search_party'):
            put(g,167,1003,'SOURCE SUMMARY / NOT A DOCUMENT IMAGE',25,fg)
    elif k:
        stillpath=mats[k]
        if 'freeze_s' in row:
            stillpath=original/(row['id']+'-frozen.png')
            sp.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(row['freeze_s']),'-i',str(mats[k]),'-frames:v','1',str(stillpath)],check=True)
        if row.get('soft_screen'):
            masked=original/(row['id']+'-masked.png')
            soften_example_screen(Image.open(stillpath).convert('RGB')).save(masked)
            stillpath=masked
        photo(stillpath,(145,76),(1627,860),img)
        put(g,144,948,row.get('display','PRODUCT EXAMPLE'),51,fg)
        put(g,145,1016,asset[k]['artist']+' / '+asset[k]['license'],25,fg,True)
    else: raise ValueError(f'No still plate for {row["id"]}')
    img.save(path)
for row in manifest['scenes']:
    if row['kind']=='still':still(row,original/(row['id']+'-design.png'))
    if row['kind']=='hybrid_still':
        host=Image.new('RGB',(1920,1080),'#171625')
        k=row['transfer']
        img=ImageOps.exif_transpose(Image.open(mats[k])).convert('RGB')
        # Position the licensed product image opposite the small moving annotation.
        img.thumbnail((1460,1040),Image.Resampling.LANCZOS)
        x=55 if row['anchor']=='right' else 1920-img.width-55
        host.paste(img,(x,(1080-img.height)//2))
        g=ImageDraw.Draw(host)
        put(g,63,1015,asset[k]['artist']+' / '+asset[k]['license'],25,'#F0F5FF',True)
        host.save(original/(row['id']+'-design.png'))

for rr in ranges:
    i=rr['i'];b=dest/str(i);b.mkdir(exist_ok=True)
    rangeset=[]
    for s in manifest['scenes']:
        a=max(s['start'],rr['first']);z=min(s['stop'],rr['last']+1)
        if a>=z:continue
        row=dict(s,part_first=a,part_last=z-1,media=None)
        if s['kind'] in ('still','hybrid_still'):
            f=b/(s['id']+'.png')
            f.write_bytes((original/(s['id']+'-design.png')).read_bytes())
            if not (gallery/f.name).exists():(gallery/f.name).write_bytes(f.read_bytes())
            row['media']=f.name
        elif s['kind'] in ('live','hybrid_live'):
            f=b/(s['id']+'.mkv')
            v=mats[s['transfer']]
            native=asset[s['transfer']]['geometry']['streams'][0]
            is_portrait=int(native['width'])<int(native['height'])
            filt=('scale=1120:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x171625,setsar=1' if is_portrait else 'scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1')
            if is_portrait and s['kind']=='hybrid_live':
                filt='crop=iw:trunc(ih*0.68/2)*2:0:trunc(ih*0.16/2)*2,scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x171625,setsar=1'
            if s.get('soft_screen'):
                filt+=(",split[clean][dim];[dim]gblur=sigma=42[soft];[clean][soft]"
                       "blend=all_expr='A*(1-clip((0.67-X/W)/0.22,0,1))+B*clip((0.67-X/W)/0.22,0,1)'")
            sp.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(s['source_start']+(a-s['start'])/30),'-i',str(v),'-vf','fps=30,'+filt,
             '-frames:v',str(z-a),'-an','-c:v','ffv1','-level','3','-threads','2',str(f)],check=True)
            row['media']=f.name
            shot=gallery/(s['id']+'.png')
            if not shot.exists():sp.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(f),'-frames:v','1',str(shot)],check=True)
        for k in s.get('remotes',[]):
            f=mats[k];(b/(k+'.jpg')).write_bytes(f.read_bytes())
        rangeset.append(row)
    (b/'job.json').write_text(json.dumps(rangeset,ensure_ascii=False)+'\n')
