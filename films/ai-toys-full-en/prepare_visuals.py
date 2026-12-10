#!/usr/bin/env python3
"""Stage public licensed or government source media at frame-accurate CFR."""
import base64, json, os, subprocess as sp, tempfile
from pathlib import Path
from urllib.parse import urlparse
root=Path(os.environ['AVERO_ROOT'])
d=json.loads((root/'timeline.json').read_text())
lo=int(os.environ['FIRST']);hi=int(os.environ['LAST'])
needs={}
for shot in d['shots']:
    if shot.get('asset') and lo<=shot['end_frame_exclusive'] and hi>shot['start_frame']:
        key=shot['asset']; needs[key]=max(needs.get(key,0),shot['end_frame_exclusive']-shot['start_frame']+shot.get('asset_offset_frames',0))
dest=root/'assets'; dest.mkdir(exist_ok=True)
def run(*a): sp.run(a,check=True)
with tempfile.TemporaryDirectory() as td:
    for name,nframes in needs.items():
        url,duration,label,kind=d['assets'][name]
        assert urlparse(url).hostname in {'assets.mixkit.co','vod.senate.ca.gov','www.blackburn.senate.gov','www.ftc.gov'}, url
        outfile=dest/name
        if kind=='pdf':
            cached=root/'source-documents.json'
            if cached.exists():
                entry=json.loads(cached.read_text()).get(name)
                if entry:
                    jpeg=Path(td)/f'{outfile.stem}.jpg'; jpeg.write_bytes(base64.b64decode(entry['jpeg_base64'],validate=True))
                    run('ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(jpeg),'-frames:v','1',str(outfile))
                    continue
            temp=str(Path(td)/'source.pdf')
            run('curl','-fLsS','--retry','3','--max-time','90',url,'-o',temp)
            run('pdftoppm','-png','-scale-to','1400','-f','1','-l','1','-singlefile',temp,str(outfile.with_suffix('')))
        else:
            ss=['-ss','02:01:31.0'] if kind=='senate' else []
            run('ffmpeg','-hide_banner','-loglevel','error','-y','-rw_timeout','50000000',*ss,'-i',url,'-frames:v',str(nframes),'-an','-vf','fps=30,tpad=stop_mode=clone:stop_duration=0.15','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',str(outfile))
            count=int(sp.check_output(('ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',str(outfile))))
            if count!=nframes:raise ValueError((name,count,nframes))
