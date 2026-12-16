"""One exact editorial timeline split only for weighted, resumable native rendering."""
import bisect,json,os,tarfile,sys
from pathlib import Path
from verify_media import readj,writj
CHECKPOINT=480
def derive():
 j=readj('timeline-plan.json')
 S=j['shots']; assert S[0]['start_frame']==0 and S[-1]['end_frame']==j['frame_count']==28089
 assert all(a['end_frame']==b['start_frame'] for a,b in zip(S,S[1:]))
 styles={s['id'] for s in readj('overlays/overlay-edl.json')['slots']};effect={e['incoming']:e['length_frames'] for e in readj('edit_fx/fx-edl.json')['effected_cuts']}
 edge=[0]
 for s in S:
  cost={'V':1.72,'P':1.00,'G':3.88}[s['kind']]+(.80 if s['id'] in styles else 0)
  if s['id'] in {'b030','b080','b042','b072'}:cost+=.46
  for i in range(s['end_frame']-s['start_frame']):edge.append(edge[-1]+cost+(.35 if i<effect.get(s['id'],0) else 0))
 bounds=[0]+[bisect.bisect_left(edge,edge[-1]*x/20) for x in range(1,20)]+[j['frame_count']]
 assert len(set(bounds))==21 and sum(b-a for a,b in zip(bounds,bounds[1:]))==j['frame_count']
 ranges=[{'index':i+1,'start':a,'end':b,'frames':b-a,'load':round(edge[b]-edge[a],2),'parts':(b-a+CHECKPOINT-1)//CHECKPOINT} for i,(a,b) in enumerate(zip(bounds,bounds[1:]))]
 assert max(x['parts'] for x in ranges)<=5,ranges
 return j,ranges
def selected(j,r):
 ss=j['shots']; use={s['id'] for s in ss if r['start']<s['end_frame'] and s['start_frame']<r['end']}
 for e in readj('edit_fx/fx-edl.json')['effected_cuts']:
  if e['incoming'] in use and e['frame']+e['length_frames']>r['start']:use.add(e['outgoing'])
 return use
def bundle():
 j,rs=derive()
 base=Path('native-state');out=base/'bundles';out.mkdir(exist_ok=True,parents=True)
 vid=readj(base/'asset-index.json')['video']
 st={x['id']:x['media_path'] for x in readj('edit/still-edl.json')['placement']}
 for r in rs:
  idx=r['index'];use=selected(j,r);vv={k:v for k,v in vid.items() if k in use};m={'video':vv,'ids':sorted(use),'range':r,'frames':j['frame_count']}
  index=out/f'{idx:02d}-manifest.json';writj(index,m)
  with tarfile.open(out/f'input-{idx:02d}.tar','w') as t:
   t.add(index,arcname='subset-index.json')
   t.add('audio/words.json',arcname='audio/words.json')
   for p in sorted({v['file'] for v in vv.values()}):t.add(base/p,arcname=p)
   for k in sorted(use & set(st)):t.add(base/'stills'/st[k],arcname='stills/'+st[k])
 writj(base/'ranges.json',{'ranges':rs,'frames':j['frame_count'],'fps':30,'checkpoint_max_frames':CHECKPOINT})
 print('Prepared 20 weighed input subsets; no additional lossy source transcoding.')
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='bundle':bundle()
 else:print(json.dumps({'include':derive()[1]},separators=(',',':')))
