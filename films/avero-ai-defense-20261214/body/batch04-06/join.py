"""Check indexed source frames, CFR shard lengths and audio length before handoff."""
import hashlib,json,os,subprocess
from pathlib import Path
def run(*a):subprocess.run(list(map(str,a)),check=True)
def probe(p):
 return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(p)]))['streams']
schedule=json.loads((Path(os.environ['FILM'])/'schedule.json').read_text()); n=schedule['frames']; d=n/30; first=schedule['absolute_first']; stop=schedule['absolute_end_exclusive']
parts=Path('parts');out=Path('output');out.mkdir(exist_ok=True)
indices=[];lines=[]
for i in range(20):
 rows=json.loads((parts/f'index-{i}.json').read_text());movie=parts/f'part-{i}.mp4'
 assert int(probe(movie)[0]['nb_frames'])==len(rows)
 indices+=rows;lines.extend([f"file '{movie.resolve()}'",f"duration {len(rows)/30:.9f}"])
assert [r['frame'] for r in indices]==list(range(first,stop))
voice=next(Path('voice').rglob('voice.wav'))
assert hashlib.sha256(voice.read_bytes()).hexdigest()==schedule['voice_sha256']
(out/'list.txt').write_text('\n'.join(lines)+'\n')
music=out/'underscore.wav';mix=out/'body03-final-mix.wav'
graph=f'[0:a]atrim=start_sample={first*800}:end_sample={stop*800},asetpts=PTS-STARTPTS,aresample=48000,pan=stereo|c0=c0|c1=c0,asplit=2[voice][side];[1:a]atrim=end={d:.9f},afade=t=out:st={d-1.10:.9f}:d=1.10[music];[music][side]sidechaincompress=threshold=0.07:ratio=2:attack=40:release=280[bed];[voice][bed]amix=inputs=2:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=9,aresample=48000,atrim=end_sample={n*1600}[mix]'
run('ffmpeg','-v','error','-i',voice,'-i',music,'-filter_complex',graph,'-map','[mix]','-c:a','pcm_s24le',mix)
master=out/'AVERO-AI-Defense-Body04-06.mp4'
run('ffmpeg','-v','error','-f','concat','-safe',0,'-i',out/'list.txt','-i',mix,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',master)
v,a=probe(master)
assert (int(v['nb_frames']),v['width'],v['height'],v['avg_frame_rate'],a['channels'],int(a['sample_rate']))==(n,1920,1080,'30/1',2,48000)
assert abs(float(a['duration'])-n/30)<.04
run('ffmpeg','-v','error','-xerror','-i',master,'-f','null','-')
(out/'verification.json').write_text(json.dumps(dict(frames=n,ranges=20,width=1920,height=1080,audio=a['duration'],sha256=hashlib.sha256(master.read_bytes()).hexdigest(),mix_sha256=hashlib.sha256(mix.read_bytes()).hexdigest(),frames_manifest=indices)))

