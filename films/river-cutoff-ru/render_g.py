"""Render SVG animation to raw Cairo ARGB32 and encode with FFmpeg."""
from ctypes import *
import subprocess as sp,sys
from river_graphics import svg
P=c_void_p; I=c_int; D=c_double
r=CDLL('librsvg-2.so.2'); c=CDLL('libcairo.so.2');g=CDLL('libgobject-2.0.so.0')
def sig(l,n,ret,*args):
 f=getattr(l,n);f.argtypes=args;f.restype=ret;return f
new=sig(r,'rsvg_handle_new_from_data',P,c_char_p,c_size_t,P)
class Rect(Structure): _fields_=[('x',D),('y',D),('width',D),('height',D)]
render=sig(r,'rsvg_handle_render_document',I,P,P,POINTER(Rect),P)
un=sig(g,'g_object_unref',None,P)
snew=sig(c,'cairo_image_surface_create',P,I,I,I)
sdata=sig(c,'cairo_image_surface_get_data',P,P)
cnew=sig(c,'cairo_create',P,P)
cflush=sig(c,'cairo_surface_flush',None,P)
cdel=sig(c,'cairo_destroy',None,P)
sdel=sig(c,'cairo_surface_destroy',None,P)
def main(shot,n,out,w=1920,h=1080):
 ff=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgra','-r','30','-s',f'{w}x{h}','-i','-','-an','-vcodec','libx264','-threads','2','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-video_track_timescale','30000','-movie_timescale','30000',out]
 p=sp.Popen(ff,stdin=sp.PIPE)
 box=Rect(0,0,w,h)
 surf=snew(0,w,h); ctx=cnew(surf)
 try:
  for i in range(n):
   d=svg(shot,i/max(1,n-1)).encode(); handle=new(d,len(d),None)
   if not handle: raise ValueError(f'Invalid SVG {shot} frame {i}')
   ok=render(handle,ctx,byref(box),None);un(handle)
   if not ok: raise ValueError(f'Failed SVG {shot} frame {i}')
   cflush(surf); p.stdin.write(string_at(sdata(surf),w*h*4))
 finally:
  p.stdin.close();cdel(ctx);sdel(surf)
  rc=p.wait()
  if rc: raise SystemExit(rc)
if __name__=='__main__': main(sys.argv[1],int(sys.argv[2]),sys.argv[3],*map(int,sys.argv[4:]))
