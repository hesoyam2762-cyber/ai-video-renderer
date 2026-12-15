import json,re,sys,math
from pathlib import Path
p=json.loads(Path(sys.argv[1]).read_text());words=[r['word'] for r in p['words']]
def cue(s):
 tokens=re.findall(r"[a-z0-9]+",s.lower())
 hits=[i for i in range(len(words)) if words[i:i+len(tokens)]==tokens]
 assert len(hits)==1,(s,hits)
 t=p['words'][hits[0]]['start'];assert t is not None,s
 return round(t*30)
M=[
 (0,'harbor','hk.mp4',.7),
 (cue('the finance director'),'call','laptop.mp4',.4),
 (cue('the faces look right'),'phone','clean-phone.mp4',.4),
 (cue('so the money goes out'),'gesture','hands.mp4',1.0),
 (cue('fifteen transfers'),'count',None,0),
 (cue('but the faces on the screen'),'not-real','phone-hands.mp4',.8),
 (cue('in twenty twenty four'),'record',None,0),
 (cue('helped design the sydney opera house'),'sydney','syd.webm',6.0),
 (cue('confirmed that fake voices'),'fake-media',None,0),
 (cue('in hong kong'),'hk-return','hk-alt.webm',3.3),
 (cue('hong kong police said'),'evidence',None,0),
 (cue('now swap a fake face'),'server','server-macro.mp4',.8),
 (cue('or assist with a break in'),'focus',None,0),
 (cue('does that mean artificial'),'vault',None,0),
 (cue('the evidence points'),'bridge',None,0),
 (cue('stories data stolen in south korea'),'korea','seoul.mp4',1.2),
 (cue('money sent by people'),'conclusion','callback.mp4',1.0),
]; end=math.ceil(p['duration_seconds']*30)
events={key:cue(phrase) for key,phrase in {
 'colleagues':'so are colleagues','confidential':'confidential payment','sounds':'the voices sound right',
 'hkd':'about two hundred','usd':'roughly twenty five','unreal':'were not who',
 'arup':'arup the engineering','sydney':'sydney opera house','data':'data stolen in south korea','voices':'fake voices','images':'and images were',
 'believed':'they believed','recorded':'footage now swap','software':'for software',
 'vault':'bank vault','seoul':'south korea','money':'money sent by people'
}.items()}
assert all(M[i][0]>M[i-1][0] for i in range(1,len(M)))
scenes=[{'start':a,'stop':b,'tag':k,'media':m,'offset':o} for (a,k,m,o),(b,*_) in zip(M,M[1:]+[(end,)])]
cost={'call':2.4,'phone':2.4,'server':1.4,'count':1.4,'vault':1.2}
acc=[0]
for s in scenes:
 for _ in range(s['start'],s['stop']):acc.append(acc[-1]+cost.get(s['tag'],1))
from bisect import bisect_left
stops=[0]+[bisect_left(acc,acc[-1]*i/20) for i in range(1,20)]+[end];assert len(set(stops))==21
rows=[dict(index=i,first=a,last=b-1) for i,(a,b) in enumerate(zip(stops,stops[1:]))]
live=sum(s['stop']-s['start'] for s in scenes if s['media'])
assert .48<=live/end<=.56,(live,end)
doc=dict(frames=end,scenes=scenes,events=events,live_frames=live,include=rows)
Path(sys.argv[2]).write_text(json.dumps(doc,indent=2));print(json.dumps({'include':rows},separators=(',',':')))
