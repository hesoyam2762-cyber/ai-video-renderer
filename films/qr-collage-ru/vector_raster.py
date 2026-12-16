from ctypes import CDLL,POINTER,Structure,c_int,c_void_p,c_size_t,c_char_p,c_double,byref,string_at
from PIL import Image
from functools import lru_cache
import os
from pathlib import Path
os.environ.setdefault('FONTCONFIG_FILE',str(Path(__file__).absolute().parent/'fonts.conf'))
c=CDLL('libcairo.so.2');r=CDLL('librsvg-2.so.2');g=CDLL('libgobject-2.0.so.0')
class Rect(Structure): _fields_=[('x',c_double),('y',c_double),('width',c_double),('height',c_double)]
def sig(lib,n,restype,*args):
 z=getattr(lib,n);z.restype=restype;z.argtypes=list(args);return z
surf=sig(c,'cairo_image_surface_create',c_void_p,c_int,c_int,c_int)
new=sig(c,'cairo_create',c_void_p,c_void_p)
dest=sig(c,'cairo_destroy',None,c_void_p)
flush=sig(c,'cairo_surface_flush',None,c_void_p)
end=sig(c,'cairo_surface_destroy',None,c_void_p)
get=sig(c,'cairo_image_surface_get_data',c_void_p,c_void_p)
stride=sig(c,'cairo_image_surface_get_stride',c_int,c_void_p)
read=sig(r,'rsvg_handle_new_from_data',c_void_p,c_char_p,c_size_t,c_void_p)
render=sig(r,'rsvg_handle_render_document',c_int,c_void_p,c_void_p,POINTER(Rect),c_void_p)
unref=sig(g,'g_object_unref',None,c_void_p)
def raster(s: str, width=1920,height=1080):
 data=s.encode()
 h=read(data,len(data),None)
 if not h: raise RuntimeError('invalid SVG')
 surface=surf(0,width,height); cr=new(surface)
 try:
  if not render(h,cr,byref(Rect(0,0,width,height)),None):raise RuntimeError('SVG did not render')
  flush(surface)
  return Image.frombytes('RGBA',(width,height),string_at(get(surface),stride(surface)*height),'raw','BGRa',stride(surface),1)
 finally:
  dest(cr);end(surface);unref(h)
