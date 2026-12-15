import json, re, sys, math
from pathlib import Path
FPS=30
def layout(p):
    data=json.loads(Path(p).read_text())
    rows=data['words']; words=[r['word'].lower() for r in rows]
    def hit(phrase):
        q=re.findall(r"[a-z0-9]+", phrase.lower())
        for i in range(len(words)-len(q)+1):
            if words[i:i+len(q)]==q:
                return rows[i]
        raise ValueError(f'No spoken cue: {phrase}. Words: {words}')
    def cue(phrase):
        r=hit(phrase)
        if r['start'] is None: raise ValueError(f'Unaligned important cue: {phrase}')
        return max(0,round(r['start']*FPS))
    end=math.ceil(data['duration_seconds']*FPS)
    marks=[(0,'harbor'),(cue('the finance director'),'call'),(cue('the faces look right'),'desk'),(cue('fifteen transfers'),'transfers'),(cue('but the faces'),'reveal'),(cue('in twenty twenty four'),'sydney'),(cue('hong kong police'),'evidence'),(cue('now swap'),'scale'),(cue('the evidence points'),'split')]
    assert all(v[0]>u[0] for u,v in zip(marks,marks[1:]))
    scenes=[dict(start=a,stop=b,tag=k) for (a,k),(b,_) in zip(marks,marks[1:]+[(end,'end')])]
    events={'hkd':cue('about two hundred'),'usd':cue('roughly twenty five'),'unreal':cue('on the screen'), 'crack':cue('does that mean'),'korea':cue('data stolen'),'money':cue('and money sent')}
    weights={'harbor':1,'call':2,'desk':1,'transfers':2,'reveal':2,'sydney':1,'evidence':1,'scale':2,'split':2}
    acc=[0]
    for s in scenes:
        for i in range(s['start'],s['stop']): acc.append(acc[-1]+weights[s['tag']])
    from bisect import bisect_left
    stops=[0]+[bisect_left(acc,acc[-1]*i/20) for i in range(1,20)]+[end]
    assert len(set(stops))==21
    return dict(frames=end,scenes=scenes,events=events,include=[dict(index=i,first=a,last=b-1) for i,(a,b) in enumerate(zip(stops,stops[1:]))])
if __name__=='__main__':
    spec=layout(sys.argv[1])
    Path(sys.argv[2]).write_text(json.dumps(spec,indent=2))
    print(json.dumps({'include':spec['include']},separators=(',',':')))
