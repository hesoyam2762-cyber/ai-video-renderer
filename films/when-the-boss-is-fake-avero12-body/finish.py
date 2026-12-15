"""Assemble accepted opening plus exact numbered body ranges and export five consecutive parts."""
import hashlib,json,pathlib,subprocess,sys
D=pathlib.Path('.')
O=D/'opening/AVERO-Bank-1.2-Opening-master.mp4'
OUT=D/'out'
OUT.mkdir(exist_ok=True)
PARTS=D/'pieces'
def ff(*x):subprocess.run(['ffmpeg','-hide_banner','-v','error','-y',*map(str,x)],check=True)
def probe(p):
 r=subprocess.run(['ffprobe','-v','error','-show_entries','stream=nb_frames,codec_type,width,height,r_frame_rate,duration:format=duration','-of','json',str(p)],check=True,capture_output=True,text=True)
 return json.loads(r.stdout)
matrix=json.load(open('production-ranges.json'))['include']
assert len(matrix)==20
def stamp(n):return f'{n/30:.9f}'
clips=[]
for r in matrix:
 p=PARTS/f'part-{r["index"]:02}.mp4'
 assert p.exists()
 s=probe(p)['streams'][0]
 assert int(s['nb_frames'])==r['last']-r['first']+1 and s['width']==1920 and s['height']==1080 and s['r_frame_rate']=='30/1'
 clips.append(p)
assert int(probe(O)['streams'][0]['nb_frames'])==1719
ff('-i',O,'-map','0:v:0','-c','copy','opening-video.mp4')
ff('-i',O,'-vn','-ar',24000,'-ac',2,'-af','atrim=end_sample=1375200','opening-audio.wav')
base=pathlib.Path('mux-frames.txt')
base.write_text('\n'.join(f"file '{p}'" for p in [pathlib.Path('opening-video.mp4'),*clips])+'\n')
ff('-f','concat','-safe','0','-i',base,'-i','opening-audio.wav','-i','body-audio.wav','-filter_complex','[1:a][2:a]concat=n=2:v=0:a=1[a]','-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',OUT/'AVERO-Bank-1.2-Master.mp4')
M=OUT/'AVERO-Bank-1.2-Master.mp4'
s=probe(M)
assert int(s['streams'][0]['nb_frames'])==20615,s
assert abs(float(s['format']['duration'])-20615/30)<.04,s
ff('-xerror','-threads','2','-i',M,'-f','null','-')
breaks=[0,4043,7941,12327,15932,20615]
summary=[]
for i,(a,b) in enumerate(zip(breaks,breaks[1:]),1):
 p=OUT/f'AVERO-Bank-1.2-{i}-of-5.mp4'
 ff('-ss',stamp(a),'-i',M,'-t',stamp(b-a),'-map','0:v','-map','0:a','-c:v','libx264','-threads','3','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',p)
 stream=probe(p)['streams'][0];assert int(stream['nb_frames'])==b-a,(i,b-a,stream)
 summary.append(dict(name=p.name,first=a,last=b-1,bytes=p.stat().st_size))
# Matched narration words; individual substitutions from the recognizer do not become captions.
groups=[]
for folder,offset in [('intro-voice',0),('voice1',57.3),('voice2',(1719+9289)/30)]:
 d=json.loads((D/folder/'words.json').read_text())
 run=[]
 for w in d['words']:
    if w['start'] is None or w['end'] is None:continue
    if run and (w['start']-run[-1]['end']>.63 or len(run)>=9 or w['end']-run[0]['start']>4.5):
      groups.append((run[0]['start']+offset,run[-1]['end']+offset,[x['word'] for x in run]))
      run=[]
    run.append(w)
 if run:groups.append((run[0]['start']+offset,run[-1]['end']+offset,[x['word'] for x in run]))
def stamp_srt(t):
 ms=round(t*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
lines=[]
for n,(a,b,words) in enumerate(groups,1):
 if n<len(groups):b=min(max(b,a+.55),groups[n][0])
 line=' '.join(words)
 lines.append(f'{n}\n{stamp_srt(a)} --> {stamp_srt(b)}\n{line.capitalize()}\n')
(OUT/'AVERO-Bank-1.2-English.srt').write_text('\n'.join(lines))
(OUT/'verification.json').write_text(json.dumps(dict(full=s,parts=summary,mix=json.load(open('mix-audit.json')),timing=json.load(open('timing.json'))),indent=2))
