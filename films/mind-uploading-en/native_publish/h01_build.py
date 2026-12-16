"""Reproducible, precisely cited static images of the public H01 semantic dataset."""
import csv,json
from pathlib import Path
import tensorstore as ts,numpy as np
from PIL import Image,ImageOps
from concurrent.futures import ThreadPoolExecutor
P=Path('/tmp/mind-p/raw');P.mkdir(parents=True,exist_ok=True)
URL='https://h01-release.storage.googleapis.com/data/20210601/4nm_raw'
jobs=[('h01raw-overview','2048.0x2048.0x2112.0_hp_q60',0,0,40,2016,1393),('h01raw-mid','512.0x512.0x528.0_hp_q60',3150,1900,165,1100,680),('h01raw-detail','32.0x32.0x33.0',64600,44500,2600,960,640),('h01raw-field-073','64.0x64.0x66.0',20410,20300,1430,1130,770),('h01raw-field-083','256.0x256.0x264.0_hp_q60',6100,4220,371,1700,1180),('h01raw-field-156','32.0x32.0x33.0',71000,50880,3280,1180,780)]
ctx=ts.Context({'http_request_concurrency':{'limit':14},'cache_pool':{'total_bytes_limit':100000000}})
def one(q):
 k,scale,x,y,z,w,h=q
 s=ts.open({'driver':'neuroglancer_precomputed','kvstore':URL,'scale_metadata':{'key':scale}},open=True,context=ctx).result(timeout=75)
 p=s[x:x+w,y:y+h,z,0].read().result(timeout=180).T
 out=P/f'{k}.png';Image.fromarray(p).save(out);return str(out)
with ThreadPoolExecutor(max_workers=4) as ex:print(list(ex.map(one,jobs)))
u='https://h01-release.storage.googleapis.com/data/20210601/blood_vessels_segmented'
s=ts.open({'driver':'neuroglancer_precomputed','kvstore':u,'scale_metadata':{'key':'4096x4096x4224'}},open=True,context=ctx).result(timeout=75)
futures=[s[0:1008,0:697,z,0].read() for z in [11,13,15,17,19,21,23,25,27]]
m=np.sum([f.result(timeout=100).T>0 for f in futures],axis=0,dtype=np.uint8)
assert int(m.max())>0
val=np.minimum(m.astype(np.int16)*65,255).astype(np.uint8)
ImageOps.colorize(Image.fromarray(val),'#102842','#7ff6db').save(P/'h01raw-vessels.png')
