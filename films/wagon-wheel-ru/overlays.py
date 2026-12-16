from collage import *
from PIL import ImageEnhance
@lru_cache(maxsize=12)
def picture(id):return Image.open(P/'assets/still'/f'{id}.jpg').convert('RGB')
LAY={
 's01':('#d9b469',(64,53,1787,960),(.5,.53),0),
 's02':('#f5dfc7',(1040,52,748,943),(.52,.61),0),
 's03':('#272a31',(68,66,1569,858),(.51,.52),1),
 's04':('#dde7b0',(78,62,997,943),(.48,.44),2),
 's07':('#e2dce8',(81,72,1774,923),(.53,.65),0),
 's09':('#f9c2a8',(814,68,1038,928),(.46,.51),2),
 's11':('#e5d6ec',(540,71,827,928),(.50,.57),1),
 's12':('#dedfc3',(871,63,763,946),(.49,.52),0),
 's13':('#c7d9de',(83,60,1482,935),(.53,.42),2),
 's14':('#f4dcc4',(1136,62,691,937),(.49,.46),1),
 's16':('#f3dbe0',(1159,65,652,938),(.53,.50),2),
 's17':('#e4e6a8',(66,63,1790,942),(.52,.50),0),
}
def base(id,f,src=None):
 if id not in LAY:return sketch(id,f)
 color,box,focus,variant=LAY[id]; im=sheet(color)
 cut(im,src if src is not None else picture(id),box,focus,variant,True)
 return im
def circ(im,x,y,r,c,width=7):ImageDraw.Draw(im).ellipse([x-r,y-r,x+r,y+r],outline=c,width=width)
def shadow_card(im,b,c,alpha=219):
 top=Image.new('RGBA',(im.width,im.height)); d=ImageDraw.Draw(top)
 from PIL import ImageColor
 d.polygon(b,fill=(*ImageColor.getrgb(c),alpha)); im.paste(top,(0,0),top)
def ov(im,id,f,shot_start):
 t=f-shot_start
 if id=='s01':
  if f>=13: 
   strip(im,96,819,'МАШИНА ЕДЕТ ВПЕРЁД',YELLOW,INK,48)
   if f>=18:path_arrow(im,(111,959),(111+max(2,550*between(f,18,38)),959),RED,10)
 elif id=='s02':
  txt(im,(112,170),'КОЛЁСА',135)
  txt(im,(112,351),'НАЗАД?',149,RED)
  strip(im,117,598,'НЕ ЗАДНЯЯ ПЕРЕДАЧА',INK,'white',36)
  if t>14:path_arrow(im,(803,822),(803-max(1,667*between(t,14,34)),822),RED,17)
 elif id=='s03':
  strip(im,94,105,'КАМЕРА ВЫБИРАЕТ КАДРЫ',YELLOW,INK,43)
  if f>=213:
   shadow_card(im,[(1100,604),(1857,620),(1850,969),(1091,941)],'#fcdf9c',238)
   txt(im,(1121,637),'УСЛОВНЫЙ РАЗРЕЗ',36,INK)
   for i in range(3):
    if f<220+11*i:continue
    x=1143+221*i
    ImageDraw.Draw(im).rectangle((x,741,x+188,900),fill='#fff5dc',outline=INK,width=4)
    disc(im,x+94,815,59,12*i,BLUE)
   if f>=235:path_arrow(im,(836,721),(1118,766),YELLOW,11)
 elif id=='s04':
  txt(im,(1135,239),'ОДИНАКОВЫЕ',67)
  txt(im,(1135,332),'СПИЦЫ',106,BLUE)
  for j in range(8):
   if f>=303+j*3:
    x=1130+(j%4)*157; y=571+j//4*85
    ImageDraw.Draw(im).polygon([(x,y+3),(x+135,y),(x+130,y+59),(x+4,y+60)],fill=(BLUE if j==0 else '#fff8dc'))
  if f>=332:strip(im,1131,820,'1 ИЗ 8  /  МОДЕЛЬ',INK,'white',42)
 elif id=='s07':
  strip(im,105,107,'ДВА КАДРА',INK,'white',55)
  for j,x in enumerate([538,1368]):
   if f<593+j*16:continue
   shadow_card(im,[(x-248,299),(x+250,322),(x+238,813),(x-258,787)],'#eee0f1',224)
   disc(im,x,545,176,45*j)
   strip(im,x-101,764,['КАДР А','КАДР Б'][j],'#fff4d7',INK,36)
  if f>=624:strip(im,705,894,'ОДИН УЗОР',BLUE,'white',48)
 elif id=='s09':
  txt(im,(107,216),'БЛИЖАЙШАЯ',84)
  txt(im,(107,349),'СПИЦА',110,RUST)
  strip(im,109,631,'ЧУТЬ ПОЗАДИ',RUST,'white',45)
  if f>=741:
   d=ImageDraw.Draw(im); d.line((1312,628,1441,335),fill='#fff7e2',width=9)
   d.line((1312,628,1401,323),fill=RED,width=9); arc(im,1312,628,254,16,24,RED,13)
   path_arrow(im,(1000,722),(1290,667),RED,9)
 elif id=='s11':
  txt(im,(110,254),'НА',89)
  txt(im,(110,405),'ДОРОГЕ',104,BLUE)
  strip(im,1379,345,'ВПЕРЁД',YELLOW,INK,50);strip(im,1395,785,'ИЛЛЮСТРАЦИЯ',INK,'white',29)
  if f>=956:path_arrow(im,(1314,497),(1314+550*between(f,956,981),497),BLUE,15)
 elif id=='s12':
  txt(im,(110,224),'ОДНА',118)
  txt(im,(110,405),'ЯРКАЯ',132,RUST)
  txt(im,(110,588),'МЕТКА',131)
  if f>=1034:
   e=between(f,1034,1064)
   x=round(740+(1300-740)*e);y=round(497+(320-497)*e)
   path_arrow(im,(603,569),(x-15,y+9),RUST,9)
   ImageDraw.Draw(im).ellipse((x-20,y-20,x+20,y+20),fill='#ea6336',outline='#fffce7',width=7)
   if f>=1064:circ(im,x,y,31+round(20*between(f,1064,1081)),'#fbfff0',7)
 elif id=='s13':
  if f>=1090:
   R=round(45+66*between(f,1109,1139)+108*between(f,1142,1171))
   circ(im,815,493,R,'#fdf2d5',9)
   x=815+R*math.cos(-.60);y=493+R*math.sin(-.60)
   path_arrow(im,(1576,420),(x,y),'#fdf2d5',8)
  a=['ДЕТАЛЬ','ВТУЛКА','КОЛЕСО'][0 if f<1115 else (1 if f<1142 else 2)]
  strip(im,1216,805,a,YELLOW,INK,51)
 elif id=='s14':
  txt(im,(124,239),'СНИМАЕМ',112);txt(im,(124,425),'ЧАЩЕ',145,BLUE)
  d=ImageDraw.Draw(im)
  for j in range(4):
   if f>=1194+j*12:
    x=134+j*237; y=743; d.rectangle((x,y,x+182,y+148),fill='#fff6e3',outline=BLUE,width=7)
    disc(im,x+91,y+73,48,j*14,BLUE)
 elif id=='s16':
  txt(im,(114,250),'НЕ КОЛЕСО.',131)
  if f>=1375:txt(im,(114,495),'КАДРЫ.',183,RUST)
  strip(im,122,832,'СЪЁМКА ВЫБИРАЕТ МОМЕНТ',INK,'white',37)
 elif id=='s17':
  if f>=1450:
   y=823+round(170*between(f,1513,1528))
   strip(im,100,y,'МЕНЯЕТСЯ СКОРОСТЬ',YELLOW,INK,42)
   if f>=1475:strip(im,155,y+79,'МЕНЯЕТСЯ ЭФФЕКТ',BLUE,'white',40)
 return im
