#!/usr/bin/env python3
"""Split a verified contiguous timeline into twenty load-balanced frame ranges."""
import bisect
import json
import math
import sys
from pathlib import Path

def balanced(rows, count=20):
    assert isinstance(rows,list) and rows, 'Schedule must have scenes'
    start=rows[0]['start']; end=rows[-1]['stop']
    assert isinstance(start,int) and isinstance(end,int) and end-start>=count
    prefix=[0.0]
    cursor=start
    for s in rows:
        stop=s['stop']
        assert isinstance(stop,int) and s['start']==cursor and stop>cursor, s
        w=float(s['cost_per_frame'])
        assert math.isfinite(w) and w>0, s
        for _ in range(stop-cursor):
            prefix.append(prefix[-1]+w)
        cursor=stop
    bounds=[0]
    for i in range(1,count):
        lo=bounds[-1]+1; hi=end-start-(count-i)
        target=prefix[-1]*i/count
        b=bisect.bisect_left(prefix,target,lo,hi+1)
        options={max(lo,min(hi,b)),max(lo,min(hi,b-1))}
        bounds.append(min(options,key=lambda k:(abs(prefix[k]-target),k)))
    bounds.append(end-start)
    output=[dict(i=i,first=start+a,last=start+b-1,estimated_load=round(prefix[b]-prefix[a],4))
            for i,(a,b) in enumerate(zip(bounds,bounds[1:]))]
    assert len(output)==count and all(x['last']>=x['first'] for x in output)
    assert output[0]['first']==start and output[-1]['last']==end-1
    assert all(x['last']+1==y['first'] for x,y in zip(output,output[1:]))
    return dict(include=output)

if __name__=='__main__':
    data=json.loads(Path(sys.argv[1]).read_text())
    assert data.get('frame_rate')==30
    print(json.dumps(balanced(data['scenes']),separators=(',',':')))
