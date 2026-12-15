"""Frame-exact AVERO layered compositor. Author visuals as real plates and flat-lit vector layers."""
import bisect, json, os, pathlib, subprocess, sys
from functools import lru_cache
import cv2
import numpy as np
W,H,FPS=1920,1080,30
cv2.setNumThreads(1)
def mix(a,b,x): return (1-x)*a+x*b
def ease(x,mode):
    x=max(0.,min(1.,x))
    if mode=='linear': return x
    if mode=='out': return 1-(1-x)**3
    if mode=='in': return x*x*x
    return x*x*(3-2*x)
def curve(track,frame,default):
    if track is None:return default
    if not isinstance(track,(list,tuple)):return track
    if not track:return default
    if not isinstance(track[0],list):return track
    if frame<=track[0][0]:return track[0][1]
    if frame>=track[-1][0]:return track[-1][1]
    for pair in zip(track,track[1:]):
        a,b=pair
        if a[0]<=frame<=b[0]:
            p=ease((frame-a[0])/(b[0]-a[0]),b[2] if len(b)>2 else 'smooth')
            if isinstance(a[1],list):return [mix(u,v,p) for u,v in zip(a[1],b[1])]
            return mix(a[1],b[1],p)
    return default
@lru_cache(maxsize=32)
def load_still(path):
    im=cv2.imread(path,cv2.IMREAD_UNCHANGED)
    if im is None:raise ValueError(f'Cannot decode {path}')
    if im.ndim==2:return cv2.cvtColor(im,cv2.COLOR_GRAY2BGR)
    return im
class Source:
    def __init__(self,path,media):
        self.path=str(pathlib.Path(media)/path)
        self.live=self.path.lower().endswith(('.mp4','.webm','.mov'))
        self.idx=-1
        self.last=None
        if self.live:
            self.cap=cv2.VideoCapture(self.path)
            self.fps=self.cap.get(cv2.CAP_PROP_FPS)
            self.total=int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
            assert self.fps>0 and self.total>0,self.path
        else:self.still=load_still(self.path)
    def frame(self,sec):
        if not self.live:return self.still
        target=round(self.fps*sec)
        if target<0 or target>=self.total:raise ValueError(f'Shot outside source: {self.path} {sec} (frame {target}/{self.total})')
        if target==self.idx:return self.last
        if target<self.idx or target>self.idx+10:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES,target)
            self.idx=target-1
        while self.idx<target-1:
            if not self.cap.grab():raise ValueError(f'Cannot advance {self.path} to {target}')
            self.idx+=1
        ok,self.last=self.cap.read()
        if not ok:raise ValueError(f'Cannot decode {self.path} # {target}')
        self.idx=target
        return self.last
    def close(self):
        if self.live:self.cap.release()
def draw(canvas,source,layer,n):
    x,y,w,h=curve(layer.get('rect'),n,[0,0,W,H])
    zx,zy,z=curve(layer.get('crop'),n,[.5,.5,1.])
    opacity=float(curve(layer.get('opacity'),n,1.))
    if opacity<=0 or w<1 or h<1:return
    sec=float(curve(layer.get('speed_map'),n,layer.get('at',0)+n/FPS))
    im=source.frame(sec)
    sh,sw=im.shape[:2]
    base=max(w/sw,h/sh)
    scale=base*z
    mat=np.array([[scale,0,w/2-sw*zx*scale+x],[0,scale,h/2-sh*zy*scale+y]],dtype=np.float32)
    ix,iy,ex,ey=max(0,int(np.floor(x))),max(0,int(np.floor(y))),min(W,int(np.ceil(x+w))),min(H,int(np.ceil(y+h)))
    if ex<=ix or ey<=iy:return
    mat[:,2]-=np.array([ix,iy],dtype=np.float32)
    quad=curve(layer.get('quad'),n,None)
    if quad is not None:
        corners=np.array([[0,0],[sw-1,0],[sw-1,sh-1],[0,sh-1]],dtype=np.float32)
        dest=np.array(quad,dtype=np.float32).reshape(4,2)-np.array([ix,iy],dtype=np.float32)
        warp=cv2.warpPerspective(im,cv2.getPerspectiveTransform(corners,dest),(ex-ix,ey-iy),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
    else:
        warp=cv2.warpAffine(im,mat,(ex-ix,ey-iy),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    dst=canvas[iy:ey,ix:ex]
    left,top,right,bottom=curve(layer.get('mask'),n,[0,0,1,1])
    mx,my,rx,by=map(int,[left*warp.shape[1],top*warp.shape[0],right*warp.shape[1],bottom*warp.shape[0]])
    if rx<=mx or by<=my:return
    warp,dst=warp[my:by,mx:rx],dst[my:by,mx:rx]
    if warp.shape[2]==4:
        alpha=warp[:,:,3:4].astype(np.float32)/255*opacity
        dst[:]=np.uint8(warp[:,:,:3]*alpha+dst*(1-alpha)+0.5)
    elif opacity<1:
        cv2.addWeighted(warp,opacity,dst,1-opacity,0,dst=dst)
    else:dst[:]=warp
def render(plan,media,a,b,out):
    starts=[s['first'] for s in plan]
    assert len(set(starts))==len(starts) and starts[0]==0
    assert all(s['last']+1==t['first'] for s,t in zip(plan,plan[1:]))
    assert 0<=a<=b<=plan[-1]['last']
    pathlib.Path(out).parent.mkdir(parents=True,exist_ok=True)
    proc=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-bf','0','-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',out],stdin=subprocess.PIPE)
    jlast=-1;sources=[]
    try:
        for i in range(a,b+1):
            j=bisect.bisect_right(starts,i)-1
            s=plan[j]
            if j!=jlast:
                for x in sources:x.close()
                sources=[Source(l['source'],media) for l in s['layers']]
                jlast=j
            canvas=np.empty((H,W,3),dtype=np.uint8)
            canvas[:]=s.get('background_bgr',[37,22,23])
            for source,layer in zip(sources,s['layers']):
                draw(canvas,source,layer,i-s['first']+layer.get('time_offset',0))
            proc.stdin.write(canvas.tobytes())
    finally:
        for x in sources:x.close()
        proc.stdin.close()
        if proc.wait():raise OSError(f'ffmpeg failed on {a}–{b}')
if __name__=='__main__':
    _,plan,media,a,b,out=sys.argv
    render(json.loads(pathlib.Path(plan).read_text()),media,int(a),int(b),out)
