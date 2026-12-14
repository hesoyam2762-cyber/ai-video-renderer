"""Check indexed source frames, CFR shard lengths and audio length before handoff."""
import hashlib,json,os,subprocess
from pathlib import Path
def run(*a):subprocess.run(list(map(str,a)),check=True)
def probe(p):
 return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(p)]))['streams']
parts=Path('parts');out=Path('output');out.mkdir(exist_ok=True)
indices=[];lines=[]
for i in range(20):
 rows=json.loads((parts/f'index-{i}.json').read_text());movie=parts/f'part-{i}.mp4'
 assert int(probe(movie)[0]['nb_frames'])==len(rows)
 indices+=rows;lines.extend([f"file '{movie.resolve()}'",f"duration {len(rows)/30:.9f}"])
assert [r['frame'] for r in indices]==list(range(1532))
voice=next(Path('voice').rglob('voice.wav'))
assert hashlib.sha256(voice.read_bytes()).hexdigest()=='b60f2494f6da319e202c7835ca5558b9467db6370d1450f1500d9c2d5f731686'
(out/'list.txt').write_text('\n'.join(lines)+'\n')
music=Path(os.environ['FILM'])/'pjm-underscore.wav';mix=out/'opening-final-mix.wav'
graph='[0:a]atrim=end=51.066667,aresample=48000,pan=stereo|c0=c0|c1=c0,asplit=2[voice][side];[1:a]atrim=end=51.066667,afade=t=out:st=49.85:d=1.216667[music];[music][side]sidechaincompress=threshold=0.09:ratio=1.5:attack=65:release=350[bed];[voice][bed]amix=inputs=2:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=9,aresample=48000,atrim=end_sample=2451200[mix]'
run('ffmpeg','-v','error','-i',voice,'-i',music,'-filter_complex',graph,'-map','[mix]','-c:a','pcm_s24le',mix)
master=out/'AVERO-PJM-Opening.mp4'
run('ffmpeg','-v','error','-f','concat','-safe',0,'-i',out/'list.txt','-i',mix,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',master)
v,a=probe(master)
assert (int(v['nb_frames']),v['width'],v['height'],v['avg_frame_rate'],a['channels'],int(a['sample_rate']))==(1532,1920,1080,'30/1',2,48000)
assert abs(float(a['duration'])-1532/30)<.04
run('ffmpeg','-v','error','-xerror','-i',master,'-f','null','-')
(out/'verification.json').write_text(json.dumps(dict(frames=1532,ranges=20,width=1920,height=1080,audio=a['duration'],sha256=hashlib.sha256(master.read_bytes()).hexdigest(),mix_sha256=hashlib.sha256(mix.read_bytes()).hexdigest(),frames_manifest=indices)))
