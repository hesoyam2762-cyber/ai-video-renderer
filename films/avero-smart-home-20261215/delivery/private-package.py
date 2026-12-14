"""Private packaging only; never fetches or transfers assets; preserves Blender-rendered picture."""
import hashlib
import json
import pathlib
import subprocess as sp
import sys
import tempfile

root=pathlib.Path(__file__).parent
plan=json.loads((root/'five-part-boundaries.json').read_text())
raw_silent,locked_voice,verified_mix,captions,out=map(pathlib.Path,sys.argv[1:])
assert hashlib.file_digest(locked_voice.open('rb'),'sha256').hexdigest()=='37d54d5466303b64ba92d2b749547bb5ea5cd7378fa8d9aaa0ff709f5f77aa54'
assert captions.suffix=='.srt'
out.mkdir(parents=True,exist_ok=True)
fps=plan['frame_rate'];n=plan['frame_count'];segments=[0]+plan['boundaries']+[n]
def probe(f):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,r_frame_rate,nb_frames,width,height:format=duration','-of','json',str(f)]))
def picture(f,n_expected,has_audio=False):
    tracks=probe(f)['streams'];vs=[x for x in tracks if x['codec_type']=='video'];aa=[x for x in tracks if x['codec_type']=='audio']
    assert len(vs)==1 and len(aa)==int(has_audio),tracks
    v=vs[0]
    assert (int(v['width']),int(v['height']),v['r_frame_rate'],int(v['nb_frames']))==(1920,1080,'30/1',n_expected),v
picture(raw_silent,n)
# Confirm actual packet positions; providing a filename or GOP estimate is not enough.
key=str(sp.check_output(['ffprobe','-v','error','-select_streams','v','-skip_frame','nokey',
      '-show_frames','-show_entries','frame=best_effort_timestamp_time,key_frame','-of','json',str(raw_silent)]),'utf-8')
edges={round(float(x['best_effort_timestamp_time'])*fps) for x in json.loads(key)['frames'] if 'best_effort_timestamp_time' in x}
assert set(segments[:-1])<=edges,sorted(set(segments[:-1])-edges)
mix_duration=float(probe(verified_mix)['format']['duration'])
assert abs(mix_duration-769.810)<.03,mix_duration
tmp=out/'Smart Home Privacy - master.partial.mp4'
full=out/'Smart Home Privacy - master.mp4'
sp.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(raw_silent),'-i',str(verified_mix),
 '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','224k','-movflags','+faststart',str(tmp)],check=True)
picture(tmp,n,True)
sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(tmp),'-f','null','-'],check=True)
tmp.replace(full)
for i,(a,b) in enumerate(zip(segments,segments[1:]),1):
    destination=out/f'{i:02} Smart Home Privacy.mp4'
    temp=out/f'{i:02} Smart Home Privacy.partial.mp4'
    sp.run(['ffmpeg','-nostdin','-v','error','-y','-ss',f'{a/fps:.9f}','-i',str(full),'-ss',f'{a/fps:.9f}','-i',str(verified_mix),
       '-map','0:v:0','-map','1:a:0','-t',f'{(b-a)/fps:.9f}','-c:v','copy',
       '-c:a','aac','-b:a','224k','-movflags','+faststart',str(temp)],check=True)
    picture(temp,b-a,True)
    sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(temp),'-f','null','-'],check=True)
    temp.replace(destination)
(out/captions.name).write_bytes(captions.read_bytes())
print('Master, five contiguous parts and separate captions verified at technical decode level. Playback review remains a distinct gate.')
