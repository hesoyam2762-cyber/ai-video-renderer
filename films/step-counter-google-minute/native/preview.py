from composite import *
from PIL import ImageDraw
import sys
n=[0,24,64,106,155,205,252,322,391,455,502,567,624,728,766,787,891,973,1057,1114,1185,1260,1411,1514,1579,1685,1750]
cut=Cut();o=Image.new('RGB',(960,((len(n)+2)//3)*194),'#e9f3fc');d=ImageDraw.Draw(o)
try:
 for i,f in enumerate(n):
  a=cut.get(f);a.thumbnail((316,177));x=i%3*320;y=i//3*194;o.paste(a,(x+2,y));d.text((x+10,y+178),f'{f/30:.2f} s',fill=K)
finally:cut.close()
if '--write' in sys.argv:o.save('edit/visual-look.jpg',quality=91)
else:o.save('/tmp/minute-preview.jpg',quality=91)
