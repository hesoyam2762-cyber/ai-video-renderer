from pathlib import Path
import json,sys,subprocess,hashlib,wave,zipfile
P=Path(__file__).resolve().parent
work=Path(sys.argv[1]).resolve(); d=work/'final'; d.mkdir(exist_ok=True)
def ff(*a):subprocess.run(['ffmpeg','-nostdin','-v','error','-y',*a],check=True)
def probe(f):return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',f]))['streams']
ranges=list(sorted((work/'parts').glob('**/part-*.mp4')))
assert len(ranges)==20,len(ranges)
plan=json.loads((P/'visual-plan.json').read_text())
w=json.loads((P/'narration/words-locked.json').read_text())
assert hashlib.sha256((work/'audio/voice-locked.wav').read_bytes()).hexdigest()==w['voice_sha256']
assert hashlib.sha256((P/'narration/sections-locked.json').read_bytes()).hexdigest()==w['script_sha256']
e=(work/'list.txt')
counts=[int(probe(x)[0]['nb_frames']) for x in ranges]
assert sum(counts)==1528
e.write_text('ffconcat version 1.0\n'+''.join(f"file '{f}'\nduration {n/30:.9f}\n" for f,n in zip(ranges,counts)))
visual=work/'whole-picture.mp4'
ff('-f','concat','-safe','0','-i',str(e),'-an','-c:v','copy','-bsf:v','setts=pts=N*3000:dts=N*3000:duration=3000:time_base=1/90000','-video_track_timescale','90000','-movflags','+faststart',str(visual))
assert int(probe(visual)[0]['nb_frames'])==1528
subprocess.run([sys.executable,str(P/'gate_wheel.py'),str(visual),str(work)],check=True)
meta=json.loads((P/'video-sources.json').read_text())|json.loads((P/'still-sources.json').read_text())
credit='Исходники (фрагменты изменены при монтаже): '+'; '.join(x['credit']+' '+x['source_url'] for x in meta.values())+'. Лицензия https://www.pexels.com/license/ . Объяснение: https://people.csail.mit.edu/fredo/comp-photo-book/12-video-01-motion-blur-and-temporal-sampling.html'
def write(i,a,b):
 silent=visual; n=b-a
 if i:
  silent=work/f'picture-{i}.mp4'
  # The chapter starts may fall inside a GOP. Decode only for frame-accurate packaging;
  # encode the decoded frames losslessly, without any further picture degradation.
  ff('-threads','3','-i',str(visual),'-vf',f'trim=start_frame={a}:end_frame={b},setpts=N/(30*TB)','-an','-threads','3','-c:v','libx264','-preset','ultrafast','-crf','0','-pix_fmt','yuv420p','-bf','0','-video_track_timescale','90000',str(silent))
  assert int(probe(silent)[0]['nb_frames'])==n,(i,probe(silent)[0]['nb_frames'],n)
 out=d/(f'AVERO — Почему колёса на видео крутятся назад — {i} из 5.mp4' if i else 'AVERO — Почему колёса на видео крутятся назад — мастер.mp4')
 ff('-i',str(silent),'-i',str(work/'audio/mix.flac'),'-filter_complex',f'[1:a]atrim=start_sample={a*1600}:end_sample={b*1600},asetpts=N/SR/TB[mix]','-map','0:v:0','-map','[mix]','-c:v','copy','-video_track_timescale','90000','-c:a','aac','-b:a','192k','-movflags','+faststart','-metadata','title=Почему колёса на видео крутятся назад','-metadata',f'comment={credit}',str(out))
 v,j=probe(out); assert int(v['nb_frames'])==n and (v['width'],v['height'],v['avg_frame_rate'])==(1920,1080,'30/1'),(i,n,v['nb_frames'],v['avg_frame_rate'],v['time_base'])
 assert abs(float(j['duration'])-n/30)<.04 and abs(float(j['start_time'])-float(v['start_time']))<.001
 subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-threads','3','-i',str(out),'-f','null','-'],check=True)
 print(out.name,n,j['duration'],flush=True)
write(0,0,1528)
for i,(a,b) in enumerate(zip(plan['chapter_boundaries'],plan['chapter_boundaries'][1:]),1):write(i,a,b)
with zipfile.ZipFile(d/'AVERO-wheel-native.zip','w',zipfile.ZIP_STORED) as z:
 for p in sorted(d.glob('*.mp4')):z.write(p,p.name)
