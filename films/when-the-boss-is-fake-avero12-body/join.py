"""Frame-accurate authoring assembly; check every frame of the body has an intentional visual."""
import argparse,collections,copy,json,pathlib,subprocess
from balance import incorporate,INSERTS
P=argparse.ArgumentParser()
P.add_argument('episode',type=pathlib.Path)
P.add_argument('media',type=pathlib.Path)
a=P.parse_args()
ep,media=a.episode,a.media
rows=[]
for name in ['seoul','identity','payments','bridge','trust']:
 if name=='payments':path=ep/'chapters/payments/shots.json'
 else:path=media/f'{name}-shots.json'
 rows+=json.loads(path.read_text())
rows.sort(key=lambda s:(s[0],s[1]))
rows,holds,filled=incorporate(rows)
assert len(filled)==len(INSERTS),(filled,len(INSERTS))
offset={1:0,2:9289}
counts={1:9289,2:9607}
cats=collections.Counter()
sh=[]
for b,a,z,shot,intent in rows:
    a0,z0=round(a*30),round(z*30)
    first,last=offset[b]+a0,offset[b]+z0-1
    base=shot['layers'][0]['source']
    cat=shot.get('category','live' if base.endswith('.mp4') else 'still' if base.endswith(('.jpg','.jpeg')) else 'graphic')
    cost=shot.get('cost',2.4 if cat=='graphic' else 1.3 if cat=='still' else 1.0)
    if base=='shopping-tablet.mp4' and b==2 and abs(a-99.20)<.001:
        uv=[[694,178,1015,63,1053,111,719,228],[696,177,1012,60,1049,109,724,230],[696,176,1012,53,1050,101,726,224],[691,174,1009,49,1051,101,724,227],[655,188,976,54,1015,105,689,239],[661,215,979,76,1017,128,694,265],[655,236,971,99,1008,151,688,286],[659,252,976,114,1013,171,693,302]]
        shot['layers'].append(dict(source='trust/screen-note.png',quad=[[k,q,'linear'] for k,q in zip([0,18,42,66,90,114,138,162],uv)],opacity=[[0,0],[14,0],[24,.92,'out'],[137,.92],[151,0,'smooth']]))
    if first==0:assert b==1
    if sh:assert sh[-1]['last']+1==first,(sh[-1]['intent'],intent,sh[-1]['last'],first)
    assert first<=last and z0<=counts[b]
    cats[cat]+=last-first+1
    sh.append(dict(shot,first=first,last=last,intent=intent,category=cat,cost=cost))
assert sh[0]['first']==0 and sh[-1]['last']==sum(counts.values())-1
for f,src,at in holds:
    subprocess.run(['ffmpeg','-y','-loglevel','error','-threads','1','-ss',str(at),'-i',str(media/src),'-vf','scale=1920:-2','-frames:v','1','-threads','1',str(media/f)],check=True)
proof={}
for shot in sh:
 for ly in shot['layers']:
    n=ly['source']
    if not (media/n).is_file():raise ValueError(f'{n} missing for {shot["intent"]}')
    if n.endswith(('.mp4','.webm')) and n not in proof:
      p=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(media/n)],check=True,capture_output=True,text=True)
      proof[n]=float(p.stdout)
    if n not in proof:continue
    frames=shot['last']-shot['first']+1
    at=float(ly.get('at',0));time_offset=int(ly.get('time_offset',0))
    times=ly.get('speed_map')
    if times:end=max(k[1] for k in times)
    else:end=at+(frames-1+time_offset)/30
    if not end<proof[n]-.035:raise ValueError(f'{n}: {end} too late for {proof[n]}: {shot["intent"]}')
(media/'plan.json').write_text(json.dumps(sh,indent=2))
(media/'timing.json').write_text(json.dumps(dict(body_frames=sum(counts.values()), intro_frames=1719, shots=len(sh),categories=cats, cue_locks=[1719,1719+9289,1719+9289+9607]),indent=2))
print(f'Validated {len(sh)} actual shots; primary track frame counts {dict(cats)}')
