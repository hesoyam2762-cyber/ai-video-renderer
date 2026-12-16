from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
src=Path('/tmp/mind-p/raw');src.mkdir(exist_ok=True,parents=True)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(n,b=False):return ImageFont.truetype(bold if b else font,n)
def tx(d,at,s,n,fill,b=False):d.text(at,s,font=F(n,b),fill=fill)
def gen(id,paper,bg,ink,author,date,lines,style):
 im=Image.new('RGB',(1920,1080),bg);d=ImageDraw.Draw(im)
 if style=='fraction':
  d.rounded_rectangle((130,176,1783,894),25,fill=paper)
  tx(d,(210,251),author,30,ink,True);tx(d,(1330,251),date,27,ink)
  d.rectangle((210,325,1710,329),fill='#745dd9')
  tx(d,(208,408),lines[0],95,ink,True);tx(d,(208,528),lines[1],95,ink,True)
  tx(d,(213,755),'Exact headline from the company announcement',32,'#445069')
 elif style=='ink':
  d.polygon([(0,720),(1920,650),(1920,1080),(0,1080)],fill='#dcd1fa')
  tx(d,(145,137),author,34,'#9578f7',True);tx(d,(145,195),date,30,'#d7dcff')
  tx(d,(145,342),lines[0],72,'#fff8ef',True);tx(d,(145,436),lines[1],72,'#fff8ef',True)
  tx(d,(155,837),'Contemporaneous company claim, not the finding of a study.',30,'#152c49')
 elif style=='long':
  d.rectangle((0,0,490,1080),fill='#e8ccaa')
  tx(d,(82,157),author,30,ink,True);tx(d,(82,207),date,28,ink)
  tx(d,(82,296),'TECHNICAL',26,ink,True);tx(d,(82,343),'FOLLOW-UP',26,ink,True)
  d.line((580,222,1740,222),fill='#9a6d55',width=4)
  for i,s in enumerate(lines):tx(d,(580,305+101*i),s,51,ink,i==1)
  tx(d,(583,711),'Excerpt, with context in narration',28,'#576070')
 else:
  d.polygon([(110,97),(1820,198),(1773,944),(78,881)],fill='#bb9d78')
  d.rectangle((140,155,1776,909),fill=paper)
  tx(d,(228,233),author,42,ink,True);tx(d,(231,304),date,29,ink)
  d.line((228,360,1670,360),fill='#e27260',width=5)
  for i,s in enumerate(lines):tx(d,(227,423+85*i),s,58,ink,True)
  tx(d,(232,741),'Deposit described as “fully refundable if you change your mind.”',30,'#364151')
 im.save(src/f'{id}.png',compress_level=8)
gen('quote-eon-a','#faf6ef','#1b2b48','#142437','Eon Systems','MARCH 8, 2026',['We’ve Uploaded','a Fruit Fly'],'fraction')
gen('quote-eon-b','#f7f3ff','#102842','#142437','Eon Systems','MARCH 7, 2026',['The First Multi-Behavior','Brain Upload'],'ink')
gen('quote-eon-technical','#fff6eb','#fcf5e9','#162c41','Eon Systems','MARCH 10, 2026',['“many of the mappings between brain','and body were chosen by hand','rather than derived from the connectome”'],'long')
gen('quote-mit2018','#faf6ef','#14283b','#102842','MIT Technology Review','MARCH 13, 2018',['A startup is pitching a mind-uploading','service that is “100 percent fatal”'],'archive')
