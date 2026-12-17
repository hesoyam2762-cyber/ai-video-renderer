import io,pathlib,json,sys,subprocess,concurrent.futures as cf
P=pathlib.Path('.')
sources=sorted(P.rglob('part-[0-9][0-9].mp4'),key=lambda p:p.name)
assert len(sources)==20 and [p.name for p in sources]==[f'part-{i:02}.mp4' for i in range(1,21)],sources
def probe(p):
 return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,nb_frames,r_frame_rate,duration','-of','json',str(p)]))['streams']
ns=[int(probe(x)[0]['nb_frames']) for x in sources];assert sum(ns)==1800
open('concat.txt','w').write(''.join(f"file '{p.resolve()}'\n" for p in sources))
base=['ffmpeg','-hide_banner','-loglevel','error','-y']
subprocess.run(base+['-f','concat','-safe','0','-i','concat.txt','-i','voice/mix.m4a','-map','0:v:0','-map','1:a:0','-c','copy','-video_track_timescale','90000','-bsf:v','setts=pts=N*3000:dts=N*3000:duration=3000:time_base=1/90000','-movflags','+faststart','minute.mp4'],check=True)
a=probe('minute.mp4');assert a[0]['nb_frames']=='1800' and a[0]['r_frame_rate']=='30/1' and a[0]['width']==1920 and a[0]['height']==1080 and abs(float(a[1]['duration'])-60)<.05,a
def h(path,f):
 return subprocess.check_output(base+['-ss',f'{f/30:.9f}','-i',str(path),'-map','0:v:0','-frames:v','1','-f','hash','-hash','sha256','-'])
start=0
for p,n in zip(sources,ns):
 assert h(p,0)==h('minute.mp4',start) and h(p,n-1)==h('minute.mp4',start+n-1),(p,n)
 start+=n
print(a)
sp=pathlib.Path('delivery');sp.mkdir(exist_ok=True)
cuts=[0,355,709,1032,1336,1800]
def part(i):
 l,h=cuts[i-1:i+1]
 out=sp/f'steps-{i:02}-of-05.mp4'
 subprocess.run(base+['-ss',f'{l/30:.9f}','-i','minute.mp4','-t',f'{(h-l)/30:.9f}','-map','0:v:0','-map','0:a:0','-c:v','libx264','-threads','2','-preset','veryfast','-crf','19','-c:a','aac','-b:a','112k','-movflags','+faststart',str(out)],check=True)
 z=probe(out);assert z[0]['nb_frames']==str(h-l) and abs(float(z[1]['duration'])-(h-l)/30)<.05 and out.stat().st_size<20_000_000,(l,h,z)
 print(str(out),out.stat().st_size,flush=True)
with cf.ThreadPoolExecutor(max_workers=3) as w:list(w.map(part,range(1,6)))
