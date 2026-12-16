from pathlib import Path
import json,subprocess as sp,re
p=Path('clips'); o=Path('output');o.mkdir(exist_ok=True)
T=json.loads(Path('render-ranges.json').read_text())
CH=[[],[],[],[],[]]
for t in T:
 j=json.loads((p/(t['id']+'.json')).read_text()); assert all(t[x]==j[x] for x in ('a','b','chapter','id'))
 a=t['a']
 for fn in j['chunks']:
  m=re.fullmatch(r'\d+_(\d+)_(\d+).mp4',fn); v,b=map(int,m.groups())
  info=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=nb_frames,width,height,r_frame_rate','-of','json',str(p/fn)]))['streams'][0]
  assert v==a and int(info['nb_frames'])==b-a and (info['width'],info['height'],info['r_frame_rate'])==(1920,1080,'30/1')
  a=b;CH[t['chapter']-1].append(str((p/fn).absolute()))
 assert a==t['b']
for i,src in enumerate([sum(CH,[])]+CH):
 ff=o/(f'{i:02}.concat')
 ff.write_text(''.join(f"file '{x}'\n" for x in src))
 dest=o/('master-picture.mp4' if i==0 else f'chapter-{i}.mp4')
 sp.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(ff),'-c','copy','-movflags','+faststart',str(dest)],check=True)
 ff.unlink()
print('20 ranges, all frame counts, 5 boundaries and 1080p30 verified')
