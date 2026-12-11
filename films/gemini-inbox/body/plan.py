"""Frame-accurate edit compiled against the preserved Algenib recording."""
import csv,json,hashlib,sys,re,math
from pathlib import Path
w=Path(sys.argv[1]); here=Path(__file__).parent; src=here.parent/'narration'/'narration.en.txt'
data=json.loads((w/'words.json').read_text()); audio=w/'voice.wav'
assert hashlib.file_digest(audio.open('rb'),'sha256').hexdigest()==data['voice_sha256']
assert data['match_ratio']>=.95
words=data['words']; dur=data['duration_seconds'];n=math.ceil(dur*30)
lex=lambda text: re.findall(r"[^\W_]+(?:'[^\W_]+)?",text.casefold(),re.UNICODE)
paras=[s.strip() for s in src.read_text().split('\n\n') if s.strip()]
indices=[];allwords=[]
for p in paras: indices.append(len(allwords));allwords+=lex(p)
assert allwords==[x['word'] for x in words],(len(allwords),len(words))
def frame(i):
 if i==0:return 0
 if i==len(words):return n
 v=words[i]['start']
 if v is None:
  l=next(words[j]['end'] for j in range(i-1,-1,-1) if words[j]['end'] is not None)
  r=next(words[j]['start'] for j in range(i+1,len(words)) if words[j]['start'] is not None)
  v=(l+r)/2
 return min(n-1,max(0,round(v*30)))
out=[dict(p=1,frame=0,mode='approved',motion='locked',title='Approved opening',items=[],cue='Original approved cut')]
for idx,row in enumerate(csv.reader((here/'beats.tsv').open(),delimiter='\t')):
 p,phrase,mode,motion,title,items,action,reference=row;p=int(p)
 a=lex(phrase)
 anchor=next((i for i in range(indices[p-1],indices[p] if p<len(indices) else len(words)) if allwords[i:i+len(a)]==a),None)
 assert anchor is not None,(p,phrase)
 f=882 if idx==0 else frame(anchor)
 assert out[-1]['frame']<f,(p,phrase)
 out.append(dict(p=p,frame=f,mode=mode,motion=motion,title=title,items=items.split('|'),cue=phrase,action=action,reference=reference,index=anchor))
for j,x in enumerate(out):
 end=out[j+1]['frame'] if j+1<len(out) else n
 x['frames']=end-x['frame']
 if j:
  signals={'desk':'date folder approved sign', 'schedule':'schedule monday date versions approved', 'draft':'draft estimate permission review approve recipient customer tell', 'quote':'forty estimate quote', 'tabs':'apps remember tab', 'evidence':'announce announced proof source preview says permission', 'flow':'search drive draft request gather', 'gates':'approval review sending stops customer owner', 'rack':'continue cloud inbox control', 'chip':'opus sonnet model anthropic', 'toggle':'approval manual default enable', 'scope':'access only boundary apps organization', 'vault':'vault region', 'timer':'twenty eighteen verify', 'rotor':'recurring monday week report', 'scale':'cost speed undo', 'three':'newest tentative evidence', 'beacon':'quote source uncertainty error green', 'compare':'answer search plan', 'live':'', 'callout':'button comments', 'credits':'subscribe final'}
  keys=signals[x['mode']].split()
  l=x['index'];h=out[j+1]['index'] if j+1<len(out) else len(words)
  chosen=next((k for k in range(l,h) if allwords[k] in keys and words[k]['start'] is not None and x['frame']+.9*30<frame(k)<end-.85*30),None)
  x['action_frame']=frame(chosen) if chosen is not None else x['frame']+round(x['frames']*.30)
  x['action_word']=allwords[chosen] if chosen is not None else 'staged on speech cadence'

 assert x['frames']>=50,x
 if j>1 and x['mode']!='live' and out[j-1]['mode']!='live':
  assert x['motion'] in ['locked','lateral','hard','vertical','push','pull','macro'],x
 breaks=[]
for p in [6,10,15,20]:
 breaks.append(frame(indices[p-1]))
assert len(breaks)==4
(w/'timeline.json').write_text(json.dumps({'frames':n,'duration':dur,'shots':out,'parts':[0,*breaks,n],'audio_sha256':data['voice_sha256']},ensure_ascii=False,indent=2))
with (w/'second-map.csv').open('w',newline='') as h:
 write=csv.writer(h);write.writerow(['frame','seconds','paragraph','spoken_beat','mode','motion','visible_action','action_frame','action_word','reference'])
 for x in out:
  for f in sorted(set(range(x['frame'],x['frame']+x['frames'],30))|{x['frame']}):
   write.writerow([f,round(f/30,4),x['p'],x['cue'],x['mode'],x['motion'],x.get('action','Approved edit'),x.get('action_frame',''),x.get('action_word',''),x.get('reference','Approved 29.4s')])
punct=re.findall(r"[^\W_]+(?:'[^\W_]+)?[,.!?;:]?",src.read_text(),re.UNICODE)
assert len(punct)==len(words)
def tc(t):
 ms=round(t*1000);h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);s,ms=divmod(ms,1000);return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'
srt=[];start=0
while start<len(words):
 end=start+1
 while end<len(words) and end-start<14 and len(" ".join(punct[start:end+1]))<80:
  if re.search(r'[.!?]$',punct[end-1]) and end-start>=5:break
  end+=1
 lo=frame(start)/30;hi=(words[end-1]['end'] or frame(end)/30)
 hi=max(lo+.25,min(hi,frame(end)/30))
 srt.append(f'{len(srt)+1}\n{tc(lo)} --> {tc(hi)}\n{" ".join(punct[start:end])}\n')
 start=end
(w/'AVERO-Gemini.en.srt').write_text('\n'.join(srt))
print(f'{n} frames over {len(out)} authored beats; five parts: {[round(p/30,2) for p in [0,*breaks,n]]}')
