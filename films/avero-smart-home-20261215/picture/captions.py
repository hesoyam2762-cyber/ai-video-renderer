"""Generate private English captions from exact locked script with measured word times."""
import json,re,runpy,sys,textwrap
from pathlib import Path
src=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
m=json.loads((src/'words.json').read_text())
assert m['match_ratio']>=.95
locked='37d54d5466303b64ba92d2b749547bb5ea5cd7378fa8d9aaa0ff709f5f77aa54'
assert m['voice_sha256']==locked
film=Path(__file__).resolve().parents[1]
sections=json.loads((film/'narration/sections.json').read_text())['sections']
words=runpy.run_path(str(film/'narration/align_checked.py'))['words']
lines=[p.strip() for s in sections for p in s.split('\n\n') if p.strip()]
aligned=m['words']
i=0
def lock_token(t):
    global i
    w=words(t)
    seg=aligned[i:i+len(w)]
    assert [z['word'] for z in seg]==w,(i,t,w)
    i+=len(w)
    return seg
def wrap(txt):
    return textwrap.wrap(txt,width=41,break_long_words=False,break_on_hyphens=False)
units=[]
for row in lines:
    tokens=row.split()
    marked=[lock_token(t) for t in tokens]
    n=len(tokens)
    best={n:(0.0,[])}
    for k in range(n-1,-1,-1):
        for j in range(k+1,min(n,k+17)+1):
            t=' '.join(tokens[k:j])
            lines_out=wrap(t)
            if len(lines_out)>2:break
            if j not in best:continue
            observed=[w for group in marked[k:j] for w in group if w.get('start') is not None and w.get('end') is not None]
            if not observed:continue
            sa,sb=float(observed[0]['start']),float(observed[-1]['end'])
            if best[j][1] and best[j][1][0]['start']<=sa:continue
            penalty=abs(64-len(t))*.019+1.00
            if tokens[j-1].endswith(('.',',','?','!',';')) or j==n:penalty-=.35
            if j<n and tokens[j-1].lower().rstrip(',') in {'the','a','an','to','which','l','g'}:penalty+=.55
            if sb-sa<.70:penalty+=1.2
            val=(penalty+best[j][0],[dict(lines=lines_out,start=sa,stop=sb)]+best[j][1])
            if k not in best or val[0]<best[k][0]:best[k]=val
    assert 0 in best,row[:120]
    units+=best[0][1]
assert i==len(aligned)
def stamp(sec):
    ms=round(sec*1000)
    h,r=divmod(ms,3600000);n,r=divmod(r,60000);s,millis=divmod(r,1000)
    return f'{h:02}:{n:02}:{s:02},{millis:03}'
def render(us):
    formatted=[]
    for j,u in enumerate(us):
        a=u['start']
        next_start=us[j+1]['start'] if j<len(us)-1 else m['duration_seconds']
        b=min(max(a+.80,u['stop']+.15),next_start-.008)
        assert b>a,(a,b,u)
        formatted.append(f"{j+1}\n{stamp(a)} --> {stamp(b)}\n"+'\n'.join(u['lines']))
    return '\n\n'.join(formatted)+'\n'
assert ' '.join(' '.join(c['lines']) for c in units)==' '.join(' '.join(lines).split())
(out/'Smart Home Privacy.en.srt').write_text(render(units),encoding='utf-8')
print(len(units),'cues',stamp(units[0]['start']),stamp(units[-1]['stop']))
