from pathlib import Path
import json,math
from vector_engine import *
O=json.loads((ROOT/'overlay-6A.json').read_text())
S=json.loads((ROOT/'stills-placement.json').read_text())
V=json.loads((ROOT/'live-placement.json').read_text())
SIDES={5,13,23,28,30,31,35,37,43,45,48,50}
SIDEV={13,23,30,37,45,50}
TESTPAIR={1,2,38,46}
TESTSINGLE={10,15}
cream='#FFF1D1'; ink='#19212F'; pale='#F1D9AA'
def local(f,st,amt=15):return ease((f-st)/amt)
def title(s,x,y,size,c=cream,weight=600):
 return tx(s,x,y,size,c,weight)
def mid(s,x,y,size,c=cream,weight=600):
 return tx(s,x,y,size,c,weight,'middle')
def sq(x,y,w,h,r,c):
 return rect(x,y,w,h,c,rx=r)
def textbar(s,x,y,w,h,bg=cream,fg=ink,size=56):
 return tear(x,y,w,h,bg,1)+title(s,x+25,y+h*.68,size,fg)
def svg_inner(i,f):
 s=O.get(str(i));g=[]
 if not s:return ''
 if f<s['in_frame'] or f>s['out_frame']:
  if i in (1,2) and f<s['in_frame']:
   return mid('Цифровой тест · ZXing-C++',960,966,55)
  if i==5 and f<s['in_frame']:
   return title('Портрет, 2023',1100,760,57)
  return ''
 a=s['accent'];p=local(f,s['in_frame'],s['motion_frames'])
 def fade(z,fac=p):return group(z,opacity=ff(fac))
 if i==0:
  g +=[fade(group(tear(112,81,765,211,a,4)+title('Почему QR читается',144,158,73,ink)+title('даже с пятном?',144,240,73,ink),transform=f'translate({-48*(1-p):.2f} 0)'))]
 elif i in TESTPAIR:
  label={1:['Открытый код','Центр закрыт'],2:['Центр: читается','Угол: не прочитан'],38:['Центр: читается','Угол: не прочитан'],46:['Имитация блика','Без блика']}[i]
  c=local(f,470,10) if i==2 else p
  for j,x in enumerate((290,1090)):
   g +=[fade(textbar(label[j],x,756,540,95,cream,ink,52),c)]
  caption={1:'ZXing-C++',2:'Один декодер · маска 7 × 7 клеток',38:'Один декодер · результат зависит от места',46:'Меняется только имитация света'}[i]
  g +=[mid('Цифровой тест · '+caption,960,958,51)]
  if i==1 and f>=216:g +=[fade(mid('Один и тот же текст',960,882,47),local(f,216,10))]
  if i==2:
   w=540/37
   g +=[fade(bracket(1090+4*w,182+4*w,7*w,7*w,a))]
 elif i==5:
  g +=[fade(title('1994',1080,455,225,a)),fade(title('DENSO WAVE',1090,585,75)),fade(title('Масахиро Хара',1093,690,59)),title('Портрет, 2023',1093,774,52),
       fade(title('Фото: Японская академия · 2023 · кадрировано · CC BY 4.0',103,1033,40))]
 elif i==7:
  g +=[fade(arrow(380,525,lerp(410,1505,p),525,a,11)),fade(textbar('Данные поперёк полос',957,763,750,92,cream,ink,54))]
 elif i==10:
  for j,(x,y) in enumerate([(695,239),(1088,239),(695,632)]):
   g.append(fade(bracket(x,y,127,127,a),cl(p*1.7-j*.25)))
  g +=[fade(title('Три',1330,466,83)),fade(title('ориентира',1330,553,83))]
 elif i==13:
  q=local(f,2383,17)
  x=1232;y=313; w=482
  g +=[fade(paper(1175,235,630,642,'#F1E3C0',0,True)),fade(mid('Выровненная сетка',1490,823,57,ink),q)]
  g +=[fade(group(grid(x,y,w,12,ink,.65)+bracket(x,y,w,w,a),transform=f'translate({86*(1-q):.2f} {100*(1-q):.2f}) skewX({-14*(1-q):.2f}) scale(1 {(.70+.30*q):.2f})'))]
  g +=[fade(textbar('Наклон',131,850,338,96,cream,ink,61))]
 elif i==14:
  g +=[fade(textbar('Служебные элементы',1080,818,703,108,cream,ink,55))]
 elif i==15:
  q=local(f,2713,14)
  g +=[fade(bracket(814,347,297,56,a),p*(1-q)),fade(title('Шаг',1404,439,77),p*(1-q)),fade(title('сетки',1404,522,77),p*(1-q))]
  g +=[fade(bracket(635,179,650,650,a),q),fade(title('Свободное',1335,448,69),q),fade(title('поле',1335,520,69),q)]
 elif i==17:
  g +=[fade(textbar('Сначала — границы',1085,817,720,108,cream,ink,64))]
 elif i==20:
  g +=[fade(textbar('Кодовое слово = группа битов',128,844,1090,113,cream,ink,61))]
 elif i==22:
  g +=[fade(textbar('Сообщение',294,692,486,120,cream,ink,65)),fade(textbar('Проверка',1123,694,438,120,'#D6E4CE',ink,65))]
 elif i==23:
  sheet=paper(1160,251,620,513,pale,0,True)
  sheet+=rect(1208,326,500,108,'#EFDCCA')+title('Данные',1224,398,58,ink)
  sheet+=group(rect(1232,462,475,193,'#D3E5CF')+title('Проверочные группы',1260,546,49,ink)+line(1262,578,1658,578,a,10)+arrow(1284,560,1512,560,a,6),opacity=ff(p))
  sheet+=group(rect(1210,457-106*p,498,97,'#C68F71')+rect(1210,457-106*p,498,97,'url(#hatch)'),opacity=ff(1-p*.45))
  g +=[fade(sheet),fade(mid('Условная реконструкция',1477,850,43)),fade(path('M1001 590 C1048 579 1103 532 1184 518',a,7)+circle(1001,590,7,a))]
 elif i==26:
  g +=[fade(group(tear(425,503,1035,247,cream,5)+mid('4 + 7 = 11',946,681,135,ink)+line(1055,718,1325,718,a,11)))]
 elif i==28:
  g +=[fade(textbar('Ошибка слева?',1092,364,697,139,cream,ink,72)),fade(textbar('Ошибка справа?',1052,560,734,142,'#DCE7DE',ink,72))]
 elif i==30:
  q=local(f,5015,13)
  g +=[fade(paper(1180,299,618,514,pale,2,True))]
  for j in range(9):
   col=ink if j!=4 else ('#80D6BC' if q>.65 else a)
   g +=[fade(rect(1270+(j%3)*129,359+(j//3)*123,107,96,col))]
  g +=[fade(mid('Обнаружить',1480,889,58),p*(1-q)),fade(mid('Исправить',1480,889,64),q),fade(mid('Схема',1484,952,42))]
 elif i==31:
  for j in range(3):
   g +=[fade(group(rect(1250+j*154,346+18*j,127,204,cream)+grid(1262+j*154,379+18*j,100,7,ink,.42),transform=f'rotate({-9+10*j} {1314+j*154} {448+18*j})'))]
  g +=[fade(line(1234,643,1750,280,a,21)),fade(mid('Не три копии',1493,773,69))]
 elif i==35:
  g +=[paper(1024,211,796,631,cream,2,True),title('Доля кодовых слов',1085,307,60,ink)]
  for j,(num,start) in enumerate([(7,5703),(15,5722),(25,5743),(30,5771)]):
   y=361+109*j;x=1082
   q=local(f,start-19,13)
   g +=[rect(x,y,583,55,'#CCBB9B'),rect(x,y,max(.01,5.83*num*q),55,a),fade(title(str(num)+'%',1676,y+49,48,ink),local(f,start,7))]
  g +=[title('Не площадь рисунка',1088,801,43,ink,400)]
 elif i==37:
  q=local(f,6056,13)
  g +=[fade(qr(1195,299,478,'','#FFF0D6',ink)),fade(path('M1210 732 L1652 315',a,9),p*(1-q)),fade(bracket(1244,348,106,106,a),q)]
  g +=[fade(mid('Царапина: задевает группы',1483,852,49),p*max(0,1-2*q)),fade(mid('Угол: мешает найти код',1483,852,49),max(0,2*q-1)),fade(mid('Условная схема',1483,915,42))]
 elif i==43:
  q=local(f,7111,24)
  w=lerp(620,435,p);w=lerp(w,325,q)
  g +=[fade(qr(round(859-w/2,1),round(485-w/2,1),round(w,1))),fade(qr(1140,255,460),q)]
  g +=[fade(textbar('Деталь → символ → лист',554,838,990,100,cream,ink,62)),fade(title('Условная схема',605,985,43))]
 elif i==45:
  for j,(k,st) in enumerate([('Убери блик',7637),('Выровняй телефон',7669),('Оставь белое поле',7763)]):
   q=local(f,st,14);y=329+157*j
   g +=[fade(line(1150,y+29,1775,y+29,a,4),q),fade(title(f'{j+1:02}',1150,y,48,a),q),fade(title(k,1238,y,57),q)]
 elif i==48:
  g +=[fade(title('Две линии',1096,456,111)),fade(title('защиты',1096,583,122)),fade(line(1096,619,1655,619,a,10))]
 elif i==50:
  g +=[fade(group(paper(1100,449,688,214,cream,3,True)+title('Пиксели не',1156,542,71,ink)+title('дорисовываются',1156,623,71,ink),transform=f'rotate({-5*(1-p):.2f} 1444 556)'))]
 return ''.join(g)
def svg_overlay(i,f,tag=''):
 body=svg_inner(i,f)
 if tag:body+=textbar(tag,102,930,350,68,cream,ink,40)
 if not body:return ''
 return '<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">'+defs()+body+'</svg>'
