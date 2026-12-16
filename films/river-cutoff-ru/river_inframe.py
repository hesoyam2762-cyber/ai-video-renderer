"""Frame-bound annotations on the stills and compact labels on live footage."""
from PIL import Image,ImageOps,ImageDraw,ImageFont
import json
from pathlib import Path
from functools import lru_cache

FILES=Path(__file__).parent
INK='#102842';PAPER='#faf6ef';MINT='#d7fff1';GOLD='#ffda91'
fontpaths=[Path('/usr/share/fonts/truetype/artifacts/manrope'),Path.home()/'.local/share/fonts/manrope',FILES/'fonts']
@lru_cache(maxsize=32)
def fnt(size,bold=False):
 name='Manrope_700Bold.ttf' if bold else 'Manrope_400Regular.ttf'
 for d in fontpaths:
  if (d/name).exists():return ImageFont.truetype(str(d/name),size)
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
items={
 'r05':('Старица','Изгиб остался\nотдельным озером.',None,(350,215),'петля'),
 'r09':('Песчаная отмель','Наносы остаются\nна внутреннем берегу.',None,(1170,2443),'песок'),
 'r14':('Две стороны','Размыв и накопление\nменяют один поворот.',None,(436,351),'отмель'),
 'r16':('1984','То же место,\nберег до смещения.',(101,234),(454,249),'край русла'),
 'r17':('1995','Ориентир тот же.\nОчертание берегов\nизменилось.',(101,234),(467,352),'край русла'),
 'r19':('Высокая вода','В Пьюаллапе наводнение\nподмыло бережную\nкромку.',None,(1060,895),'размыв'),
 'r26':('После среза','Старая дуга ещё\nвидна у нового русла.',None,(362,458),'старая дуга'),
 'r29':('1994','Вода ещё проходит\nпо средней петле.',(57,114),(366,203),'часть русла'),
 'r30':('1995','По короткому пути\nидёт река. Дуга рядом\nуже отделилась.',(57,114),(365,203),'отделившаяся дуга'),
 'r32':('2015','Старая петля\nпо-прежнему видна.',(57,114),(363,207),'старица'),
 'r35':('Остаточная вода','Снимок показывает\nпойменные дуги,\nно не их глубину.',None,(415,431),'пойменная дуга'),
 'r37':('Следы русла','Изгибы на суше\nповторяют прошлый\nпуть воды.',None,(2010,1480),'пойменный след')
}
items['r19']=('Высокая вода','Наводнение в Пьюаллапе\nподмыло берег.',None,(1060,895),'размыв')
def annotate_still(a,file,size=(1280,720),previous=None,wipe=1.):
 shot=a['shot'];title,sub,fixed,target,tag=items[shot]
 dst=Image.new('RGB',(1280,720),INK)
 im=Image.open(file).convert('RGB')
 iw,ih=im.size
 close=shot in ('r09','r19','r37')
 # Two compared years retain exactly the same geometry; scale changes only on unrelated photos.
 scale=min(962/iw,720/ih) if not close else max(952/iw,720/ih)
 sw,sh=round(iw*scale),round(ih*scale)
 ox=(952-sw)//2;oy=(720-sh)//2
 photo=im.resize((sw,sh),Image.Resampling.LANCZOS)
 dst.paste(photo,(ox,oy))
 if previous and wipe<.999:
  old=Image.open(previous).convert('RGB')
  if old.size!=im.size:raise ValueError('Unmatched comparison frame dimensions')
  old=old.resize((sw,sh),Image.Resampling.LANCZOS)
  q=max(0,min(sw,round(sw*wipe)))
  dst.paste(old.crop((q,0,sw,sh)),(ox+q,oy))
  ImageDraw.Draw(dst).line((ox+q,max(0,oy),ox+q,min(720,oy+sh)),fill=GOLD,width=2)
 if previous and wipe<.999:
  title='1984 → 1995' if shot=='r17' else '1994 → 1995'
 d=ImageDraw.Draw(dst)
 d.rectangle((952,0,1279,719),fill=PAPER)
 d.text((980,66),'AVERO • НАБЛЮДЕНИЕ',font=fnt(17,True),fill=INK)
 ts=39 if len(title)>5 else 67
 while d.textlength(title,font=fnt(ts,True))>271: ts-=1
 d.text((979,131),title,font=fnt(ts,True),fill=INK)
 d.multiline_text((981,221),sub,font=fnt(23),fill=INK,spacing=8)
 d.line((981,361,1240,361),fill='#baab9e',width=1)
 source=a['caption'].split(' • ')
 d.text((982,393),source[0],font=fnt(19,True),fill=INK)
 if len(source)>1:
  line=source[1].replace(' / ','\n').replace(', ','\n')
  d.multiline_text((982,429),line,font=fnt(17),fill=INK,spacing=7)
 if a['source_id'].startswith(('eros-','bar-')):
  d.text((980,650),'Цвета условные',font=fnt(16),fill=INK)
 def point(v): return ox+round(v[0]*scale),oy+round(v[1]*scale)
 def tick(v,col,r):
  x,y=point(v)
  d.ellipse((x-r-1,y-r-1,x+r+1,y+r+1),outline=INK,width=4)
  d.ellipse((x-r,y-r,x+r,y+r),outline=col,width=2)
  return x,y
 if fixed: tick(fixed,'#b5ffdf',8)
 if target and (not previous or wipe>=max(.62,target[0]/iw+.07)):
  x,y=tick(target,GOLD,14); right=x<640
  ax=x+95 if right else x-95; ly=y-65 if y>160 else y+71
  ex=ax+23 if right else ax-23
  ww=d.textlength(tag,font=fnt(17,True))
  # Draw dark outlined lettering directly over the evidence, not a blocking pill.
  d.line((x,y-12 if ly<y else y+12,ax,ly,ex,ly),fill=INK,width=4)
  d.line((x,y-12 if ly<y else y+12,ax,ly,ex,ly),fill=GOLD,width=2)
  d.text((ex+8 if right else ex-ww-8,ly-24),tag,font=fnt(17,True),fill=PAPER,stroke_width=2,stroke_fill=INK)
 return dst.resize(size,Image.Resampling.LANCZOS) if size!=(1280,720) else dst

def video_title(shot, caption=''):
 # First image remains unbranded. Named examples are framed as illustrations, never labeled as Mamoré.
 if shot=='r01':
  return [('КАК РЕКА',60,395,102,0.65,'#faf6ef'),('ОТРЕЗАЕТ СВОЮ ПЕТЛЮ',44,395,190,1.08,'#faf6ef')]
 if caption:
  return [(caption,15,51,659,.37,'#faf6ef')]
 return []
if __name__=='__main__':
 d=json.load(open('stills-placement.json'))
 out=Path('stills/annotated');out.mkdir(exist_ok=True)
 for a in d['placements']:annotate_still(a,a['local']).save(out/(a['shot']+'.jpg'),quality=92)
