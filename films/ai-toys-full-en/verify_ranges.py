#!/usr/bin/env python3
import json,os,sys
from pathlib import Path
p=json.loads(Path(sys.argv[1]).read_text())
assert p['intro_frames'] == 900
assert p['shots'][0]['start_frame']==900
assert p['shots'][-1]['end_frame_exclusive']==p['total_frames']
assert all(a['end_frame_exclusive']==b['start_frame'] for a,b in zip(p['shots'],p['shots'][1:]))
n=p['total_frames']; index=int(sys.argv[2])
assert 0<=index<20
start=n*index//20;end=n*(index+1)//20
assert start<end
assert n//20>p['intro_frames']
with open(os.environ['GITHUB_ENV'],'a') as f:
    print(f'FIRST={max(start,p["intro_frames"])+1}\nLAST={end}\nSHARD={index:02d}',file=f)
