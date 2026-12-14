import json,sys,math
from pathlib import Path
src=Path(sys.argv[1]); w=json.loads(src.read_text()); q=w['words']
hash_expected='16d6a61afab5de74704ea4acf6c95e92b2780d67490ca11f4c83707363be281a'
assert w['voice_sha256']==hash_expected and w['match_ratio']>=.95
def fw(n,token,lead=.08):
    item=q[n]; assert item['word']==token and item['start'] is not None, item
    return round(max(0,item['start']-lead)*30)
def row(id,start,**kwargs): return dict(id=id,start=start,**kwargs)
rows=[
row('record',0),
row('burrito',fw(26,'warm',.11),hot=fw(39,'lava'),cold=fw(44,'frozen')),
row('source',fw(52,'one',.12)),
row('change',fw(73,'attacks',.10),reveal=fw(81,'eighty')),
row('average',fw(90,'average',.09),reveal=fw(102,'twenty')),
row('live',fw(110,'but',.08),reveal=fw(118,'alert'),ticket=fw(123,'ticket'),morning=fw(132,'morning')),
row('resolve',fw(133,'the',.11))
]
assert q[167]['word']=='them' and q[167]['end'] is not None and q[168]['word']=='start' and q[168]['start'] is not None
n=math.ceil((q[167]['end']+.47)*30)
assert n/30 < q[168]['start']-.05 and 55 <= n/30 <= 65
for i,r in enumerate(rows):r['stop']=rows[i+1]['start'] if i<len(rows)-1 else n
assert all(r['stop']>r['start'] for r in rows)
print(json.dumps(dict(frame_rate=30,frames=n,voice_sha256=hash_expected,script_sha256=w['script_sha256'],sound_marks=[rows[1]['hot'],rows[2]['start'],rows[3]['reveal'],rows[5]['reveal']],scenes=rows),indent=2))
