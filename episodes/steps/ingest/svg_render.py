"""Small common vector rasterizer; foreground coordinates are SVG, not sampled polylines."""
import ctypes as C
from pathlib import Path
from PIL import Image
a=C.CDLL('libcairo.so.2');r=C.CDLL('librsvg-2.so.2');g=C.CDLL('libgobject-2.0.so.0');fc=C.CDLL('libfontconfig.so.1')
P=C.c_void_p
class Rect(C.Structure):
    _fields_=[(i,C.c_double) for i in ['x','y','width','height']]
def bind(lib,name,result,*args):
    fn=getattr(lib,name);fn.restype=result;fn.argtypes=args;return fn
surf=bind(a,'cairo_image_surface_create',P,C.c_int,C.c_int,C.c_int)
cr=bind(a,'cairo_create',P,P)
cairo_destroy=bind(a,'cairo_destroy',None,P)
surface_destroy=bind(a,'cairo_surface_destroy',None,P)
flush=bind(a,'cairo_surface_flush',None,P)
data=bind(a,'cairo_image_surface_get_data',P,P)
stride=bind(a,'cairo_image_surface_get_stride',C.c_int,P)
rsvg_new=bind(r,'rsvg_handle_new_from_data',P,C.c_char_p,C.c_size_t,P)
rsvg_render=bind(r,'rsvg_handle_render_document',C.c_int,P,P,C.POINTER(Rect),P)
del_handle=bind(g,'g_object_unref',None,P)
fcadd=bind(fc,'FcConfigAppFontAddFile',C.c_int,P,C.c_char_p)
font=Path('still/refs/google-font.ttf')
FONT_READY=bool(font.exists() and fcadd(None,str(font.resolve()).encode()))
FAMILY='Google Sans Flex' if FONT_READY else 'Roboto'
def render(svg,w=1920,h=1080,alpha=False):
    b=svg.encode('utf-8')
    hnd=rsvg_new(b,len(b),None)
    if not hnd:raise ValueError(svg[:120])
    s=surf(0,w,h);ctx=cr(s)
    try:
        box=Rect(0.,0.,w,h)
        if not rsvg_render(hnd,ctx,C.byref(box),None):raise ValueError('vector rendering failed')
        flush(s)
        sc=stride(s)
        raw=C.string_at(data(s),h*sc)
        if alpha:
            prem=Image.frombytes('RGBA',(w,h),raw,'raw','BGRA',sc,1)
            return Image.frombytes('RGBa',(w,h),prem.tobytes()).convert('RGBA')
        return Image.frombytes('RGB',(w,h),raw,'raw','BGRX',sc,1)
    finally:
        cairo_destroy(ctx);surface_destroy(s);del_handle(hnd)
