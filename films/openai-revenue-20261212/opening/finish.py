from pathlib import Path
import subprocess as sp, json, os, hashlib
assert os.environ['GITHUB_ACTIONS']=='true'
def run(*a):return sp.check_output(a,text=True)
voice=next(Path('audio').rglob('voice.wav'))
assert hashlib.sha256(voice.read_bytes()).hexdigest()=='b7f0a1e0084cc5376b7d581b6cb9396f9a050fb9df0a445def30f1d388ae77d6'
words=json.loads(next(Path('audio').rglob('words.json')).read_text())['words']
assert words[86]['word']=='account' and words[86]['end']<31<words[87]['start']
pieces=sorted(Path('pieces').glob('r*.mp4'))
assert len(pieces)==20
digests=[];lines=[]
for i,p in enumerate(pieces):
 a=930*i//20;b=930*(i+1)//20
 data=[l.split() for l in p.with_suffix('.sha').read_text().splitlines()]
 assert [z for h,z in data]==['/tmp/shot%04d.jpg'%x for x in range(a,b)]
 digests.extend(h for h,z in data)
 n=int(run('ffprobe','-v','error','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',str(p)))
 assert n==b-a
 lines.append(f"file '{p}'\nduration {n/30:.9f}\n")
assert len(set(digests))==930,'Duplicated render'
Path('order').write_text(''.join(lines))
target='AVERO-OpenAI-Opening.mp4'
mix="[1:a]atrim=end=31,asetpts=PTS-STARTPTS,aresample=48000,pan=stereo|c0=0.707*c0|c1=0.707*c0,highpass=f=58,volume=6dB[v];[2:a]volume=1.2dB[m];[v][m]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.85:attack=4:release=65:level=false:latency=true[a]"
credit='Times Square, the Dronalist and RTX 5090, ZMASLO (CC BY 3.0). Nasdaq Tower May 2026, Nielsoncaetanosalmeron (CC BY 4.0). Cropped and composited. Sources and licenses at https://github.com/hesoyam2762-cyber/ai-video-renderer/blob/'+os.environ['GITHUB_SHA']+'/films/openai-revenue-20261212/opening/SOURCES.md'
sp.check_call(['ffmpeg','-loglevel','warning','-f','concat','-safe','0','-i','order','-i',str(voice),'-i','score.flac','-filter_complex',mix,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','224k','-movflags','+faststart','-metadata','comment='+credit,'-metadata:s:a:0','language=eng','-video_track_timescale','3000',target])
pts=[float(l.split(',')[0]) for l in run('ffprobe','-v','error','-select_streams','v','-show_packets','-show_entries','packet=pts_time','-of','csv=p=0',target).splitlines()]
assert len(pts)==930 and all(abs(t-i/30)<.000001 for i,t in enumerate(pts))
frames=[l.rsplit(',',1)[1] for l in run('ffmpeg','-v','error','-i',target,'-map','0:v','-f','framemd5','-').splitlines() if not l.startswith('#')]
assert len(set(frames))==930
print('930 distinct frames, 20 contiguous ranges. Locked English narration.')
sp.check_call(['ffmpeg','-nostats','-hide_banner','-i',target,'-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-'])
