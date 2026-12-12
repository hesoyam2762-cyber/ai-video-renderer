from pathlib import Path
import math,json,re,sys
D=Path(sys.argv[1]); w=json.loads((D/'words.json').read_text())['words']; out=[]
# Use the locked narration spelling and punctuation rather than opaque ASR capitalization.
tx=Path('films/waymo/narration/narration.en.txt').read_text().strip()
tokens=list(re.finditer(r"[\w]+(?:'[\w]+)*",tx))
assert len(tokens)==len(w)
def emit(a,b,start,end):
 text=tx[tokens[a].start():tokens[b].start() if b<len(tokens) else len(tx)].strip()
 if not text:return
 out.append((start,end,re.sub(r'\s+',' ',text)))
begin=0;start=0.;last=0.
for i,x in enumerate(w):
 if x['start'] is None or x['end'] is None:continue
 if i>begin and (x['start']-last>.49 or x['end']-start>4.70 or len(tx[tokens[begin].start():tokens[i].start()])>80):
  emit(begin,i,start,min(x['start'],last+.14));begin=i;start=x['start']
 last=x['end']
emit(begin,len(w),start,last+.10)
def tm(a):
 x=max(0,round(a*1000));h,x=divmod(x,3600000);m,x=divmod(x,60000);s,x=divmod(x,1000);return f'{h:02}:{m:02}:{s:02},{x:03}'
(D/'AVERO-Waymo.en.srt').write_text(''.join(f'{i}\n{tm(a)} --> {tm(b)}\n{s}\n\n' for i,(a,b,s) in enumerate(out,1)))
