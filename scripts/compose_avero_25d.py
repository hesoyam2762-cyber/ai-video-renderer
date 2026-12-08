#!/usr/bin/env python3
"""Compose a scene from authored depth layers; no per-frame 3D lighting pass."""
import argparse, json, math, subprocess
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1920,1080,30
def lerp(a,b,p):return a+(b-a)*p
def ease(t):return t*t*t*(10+t*(-15+6*t))
def state(keys,i):
    a=keys[0]
    for b in keys[1:]:
        if i<=b[0]:
            p=ease(max(0,min(1,(i-a[0])/(b[0]-a[0]))))
            return [lerp(a[k],b[k],p) for k in range(1,len(a))]
        a=b
    return a[1:]
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("scene",type=Path);a.add_argument("out",type=Path)
    opt=a.parse_args();cfg=json.loads(opt.scene.read_text())
    layers=cfg["layers"];n=cfg["frames"]
    if not 1<=n<=3000 or len(layers)<3:raise ValueError("Provide 3 or more independent native layers and a bounded frame count")
    base=opt.scene.resolve().parent
    art=[]
    for layer in layers:
        p=(base/layer["image"]).resolve()
        if not p.is_relative_to(base):raise ValueError("Use assets under the scene directory")
        pic=Image.open(p).convert("RGBA")
        if not layer["keys"] or layer["keys"][0][0]!=0 or any(a[0]>=b[0] for a,b in zip(layer["keys"],layer["keys"][1:])):raise ValueError("Keyframes start at 0 and increase")
        if any(len(x)!=6 or not 0<=x[0]<n or not 0<x[3]<=1 or not 0<=x[5]<=1 for x in layer["keys"]):raise ValueError("Each key is [frame,x,y,scale,rotation,opacity]; no enlargement of soft input")
        art.append((pic,layer["keys"]))
    opt.out.parent.mkdir(parents=True,exist_ok=True)
    args=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1920x1080","-framerate","30","-i","-","-an","-c:v","libx264","-preset","fast","-crf","17","-pix_fmt","yuv420p","-movflags","+faststart",str(opt.out)]
    p=subprocess.Popen(args,stdin=subprocess.PIPE)
    labels=cfg.get("callouts",[])
    text_font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",25) if labels else None
    for i in range(n):
        canvas=Image.new("RGBA",(W,H),tuple(cfg.get("backdrop",[15,26,34]))+(255,))
        states=[]
        for j,(asset,keys) in enumerate(art):
            x,y,z,angle,alpha=state(keys,i);states.append((x,y,z,angle,asset.width,asset.height))
            size=(max(1,round(z*asset.width)),max(1,round(z*asset.height)))
            tile=asset if size==asset.size else asset.resize(size,Image.Resampling.LANCZOS)
            if angle:tile=tile.rotate(angle,resample=Image.Resampling.BICUBIC,expand=True)
            if alpha<.999:
                tile=tile.copy();tile.putalpha(tile.getchannel("A").point(lambda a:round(a*alpha)))
            canvas.alpha_composite(tile,(round(x-tile.width/2),round(y-tile.height/2)))
        if labels:
            over=Image.new("RGBA",canvas.size);draw=ImageDraw.Draw(over)
            for tag in labels:
                lo,hi=tag["start"],tag["end"]
                if not lo<=i<hi:continue
                k=int(230*min(1,(i-lo)/7,(hi-i)/7))
                x,y,z,angle,w,h=states[tag["layer"]]
                u,v=tag["local_anchor"];xx=(u-.5)*w*z;yy=(v-.5)*h*z
                theta=math.radians(angle)
                px=x+xx*math.cos(theta)+yy*math.sin(theta);py=y-xx*math.sin(theta)+yy*math.cos(theta)
                lx,ly=px+tag["offset"][0],py+tag["offset"][1]
                width=round(text_font.getlength(tag["label"]))+28
                lx=max(12,min(W-width-12,lx));ly=max(12,min(H-60,ly))
                draw.line([(px,py),(lx,ly+24)],fill=(175,215,223,k),width=2)
                draw.rounded_rectangle((lx,ly,lx+width,ly+50),12,fill=(10,24,32,k))
                draw.text((lx+14,ly+10),tag["label"],font=text_font,fill=(244,248,249,k))
            canvas=Image.alpha_composite(canvas,over)
        p.stdin.write(canvas.convert("RGB").tobytes())
    p.stdin.close()
    if p.wait():raise SystemExit("Scene encoding failed")
if __name__=="__main__":main()
