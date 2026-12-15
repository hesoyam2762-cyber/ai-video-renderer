import json,re,sys,math,bisect
from pathlib import Path
FPS=30
TOKEN = re.compile(r"[^\W_]+(?:'[^\W_]+)*", re.UNICODE)
def tokens(s):
    return TOKEN.findall(s.lower().replace("’","'"))
def read(path):return json.loads(Path(path).read_text())
EP=Path(sys.argv[1]); AUD=[read(x) for x in sys.argv[2:4]]; out=Path(sys.argv[4])
roles=read(EP/'media-roles.json'); catalog=read(EP/'media-catalog.json'); plan=read(EP/'beat-plan.json')
# A still is selected only when it supports this exact story cue: no random photo allotments.
stills={
'seoul_finance':'yeouido.jpg','scope_final':'yeouido.jpg','archive':'message-desk.jpg','identity_glass':'identity-desk.jpg',
'fraud_case':'message-desk.jpg','estimated_cost':'merchant-parcel.jpg','repeat_cost':'packing-detail.jpg',
'authorized_difference':'card-laptop.jpg','uk_losses':'canary-wharf.jpg','conversation':'callback-inset.jpg',
'credentials':'retail-still.jpg','attempted':'contactless-inset.jpg','forum_caveat':'message-desk.jpg',
'blocked':'delivery-still.jpg','recommendation':'online-shopping.jpg','receipt':'merchant-parcel.jpg',
'allowed_scope':'packing-detail.jpg','phone_table':'signoff-notebook.jpg','old_new':'callback-notes.jpg',
'two_signatures':'signoff-notebook.jpg','account_alert':'ubikey.jpg',
'boundary':'yeouido-bridge.jpg','data_impact':'yeouido-sunset.jpg','fincen':'identity-workspace.jpg',
'scope_fin':'privacy-blank-phone.jpg','uk_half':'city-finance.jpg','third_parties':'ordinary-payment.jpg',
'receipt':'laptop-shopping.jpg','limits':'account-control.jpg','vault_close':'phone-callback.jpg',

}
# Secondary real plates strengthen a new idea where a cue would otherwise remain on one graphic.
more={
'boundary':['px-31727147.mp4',.5], 'scope_fin':['ordinary-atm.mp4',.35,'hands'], 
'repeat_cost':['conveyor-routing.mp4',.5], 'the_payment_side':['delivery-network-card-payment.mp4',.65],
'third_parties':['delivery-network-card-payment.mp4',.55], 'attempted':['cafe-phone-tap.mp4',.55],
'forum_caveat':['shop-open.mp4',.25], 'receipt':['merchant.mp4',.38],
'conversation':['neutral-monitoring-control-room.mp4',.7,'hands'], 'credentials':['network-patch-cables.mp4',1.3], 'uk_half':['london-architecture.mp4',.7], 'closing_comparison':['packing.mp4',.35], 'vault_close':['store-sign.mp4',.35], 'question':['px-10347794.mp4',11.0,'hands'],
}
tails={'boundary':['newsroom-holding-report.mp4',.25,7,'hands'],
 'identity_office':['identity-review-documents.mp4',.6,7.6,'hands'],
 'shopping_browse':['tablet-payment.mp4',.5,8.5,'hands'],
 'studio_notes':['newsroom-annotating-report.mp4',1.0,7,'hands']}
words=[]; offset_frames=0
for block in AUD:
    assert block['match_ratio']>=.95
    for w in block['words']:
        r=dict(w)
        for k in ('start','end'):
            if r[k] is not None:r[k]=round(r[k]*FPS)+offset_frames
        words.append(r)
    offset_frames+=math.ceil(block['duration_seconds']*FPS)
N=offset_frames
phrases=[w['word'] for w in words]
def hit(t,position):
    q=tokens(t)
    for i in range(position,len(words)-len(q)+1):
        if phrases[i:i+len(q)]==q:
            candidates=[w for w in words[i:i+len(q)] if w['start'] is not None]
            assert candidates,(t,'missing Whisper timestamps')
            return i,candidates[0]['start']
    raise ValueError(f'No spoken cue in order: {t}')
def action_times(a,b):
    # Use measured starts after pauses, not a regular timer.
    prev=None; ps=[]
    for w in words:
        s,e=w['start'],w['end']
        if s is None or s<a or s>=b:continue
        if prev is None: prev=e;continue
        if s-prev>=10 and s-a>=56 and b-s>=22 and (not ps or s-ps[-1]>=42):ps.append(s)
        prev=e
    if not ps and b-a>=100:
        S=[w['start'] for w in words if w['start'] is not None and a+30<=w['start']<=b-27]
        if S:ps=[min(S,key=lambda s:abs(s-(a+b)//2))]
    return ps
marks=[]; i=0
for j,row in enumerate(plan):
    i,k=hit(row[0],i);marks.append((0 if j==0 else k,row));i+=1
assert all(x[0]<y[0] for x,y in zip(marks,marks[1:]))
out.mkdir(parents=True,exist_ok=True)
scenes=[]; used=set(); usedphotos=set()
def available(x):return x is not None and x[0] in catalog and x[0] not in used
def part(a,b,row,kind,asset=None,offset=0,mode=None):
    if b<=a:return
    q,k,key,title,datum,note=row
    scene=dict(start=a,stop=b,tag=key,kind=kind,label=title,detail=datum,meaning=note,cue=q,asset=asset,offset=offset,mode=mode,reveals=action_times(a,b),variation=len(scenes)%7)
    if kind=='video':used.add(asset)
    if kind=='still':usedphotos.add(asset)
    scenes.append(scene)
for (a,row),(b,_) in zip(marks,marks[1:]+[(N,None)]):
    _,k,key,*_=row
    v=roles.get(key) if k=='live' else more.get(key);aa=a
    photo=stills.get(key)
    if photo and (photo not in catalog or photo in usedphotos):photo=None
    # A primary real clip is never stretched or looped. Shorter than the beat: cut to an actual still or separate explanation.
    if available(v):
        src,off=v[:2];mode=v[2] if len(v)>2 else None
        mx=min(b-a,math.floor((catalog[src]['duration_seconds']-off-.28)*FPS))
        if k!='live':mx=min(mx,max(round((b-a)*.49),150))
        if mx>=49:
            if b-a-mx<35 and b-a<=mx+8:mx=min(mx,b-a)
            part(a,a+mx,row,'video',src,off,mode);aa=a+mx
    tail=tails.get(key)
    if available(tail) and b-aa>=63:
        src,off,long,mode=tail
        extra=min(b-aa,round(long*FPS),math.floor((catalog[src]['duration_seconds']-off-.28)*FPS))
        if extra>=63:part(aa,aa+extra,row,'video',src,off,mode);aa+=extra
    left=b-aa
    if photo and left>=70:
        hold=min(left,222 if k in ('number','compare','proportion') else 303)
        if left-hold<37:hold=left
        part(aa,aa+hold,row,'still',photo,mode='inset' if catalog[photo]['width']<1600 or catalog[photo]['height']>catalog[photo]['width'] else 'look')
        aa+=hold
    if aa<b:
        if b-aa<26 and scenes and scenes[-1]['kind']!='video':
            scenes[-1]['stop']=b
        else:part(aa,b,row,'motion',mode=k)
assert scenes[0]['start']==0 and scenes[-1]['stop']==N and all(a['stop']==b['start'] for a,b in zip(scenes,scenes[1:]))
assert len({s['asset'] for s in scenes if s['kind']=='video'})==sum(s['kind']=='video' for s in scenes)
bins={k:sum(s['stop']-s['start'] for s in scenes if s['kind']==k) for k in ('video','still','motion')}
# 20 ranges of unequal cost; long native live shots are cheaper than layered technical sequences.
acc=[0]
for s in scenes:
    w={'video':1,'still':1.26,'motion':1.62}[s['kind']]
    for _ in range(s['start'],s['stop']):acc.append(acc[-1]+w)
stops=[0]+[bisect.bisect_left(acc,acc[-1]*i/20) for i in range(1,20)]+[N]
ranges=[dict(index=i,first=a,last=b-1) for i,(a,b) in enumerate(zip(stops,stops[1:]))]
chapternames=['start in seoul','now put the data breach','picture the bank app','now look at how','there is one more','so did ai crack']
chapter_rows=[{'cue':t,'start':hit(t,0)[1]} for t in chapternames]
chapter_rows[0]['start']=0
p=dict(fps=FPS,frames=N,block_frames=[math.ceil(z['duration_seconds']*FPS) for z in AUD],scenes=scenes,chapters=chapter_rows,include=ranges,ratios={k:(n+(936 if k=='video' else (1719-936 if k=='motion' else 0)))/(N+1719) for k,n in bins.items()},assets=[catalog[s['asset']] for s in scenes if s['asset']])
(out/'timeline.json').write_text(json.dumps(p,indent=2))
(out/'words-joined.json').write_text(json.dumps(words,indent=2))
print(json.dumps({'body_frames':N,'scenes':len(scenes),'live_seconds':bins['video']/FPS,'ratios_full_with_intro':p['ratios'],'video_source_count':len(used),'photo_source_count':len(usedphotos),'include':ranges},separators=(',',':')))
