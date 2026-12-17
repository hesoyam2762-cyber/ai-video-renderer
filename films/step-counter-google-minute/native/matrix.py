import json,os,math
ss=json.load(open('native/inputs/shot-plan.json'))['shots'];weights=[None]*1800
for s in ss:
 v={'live':1.32,'motion':1.05,'still':.71}[s['kind']]
 for j in range(s['start'],s['end']):weights[j]=v
for s in open('native/inputs/edit-effects.tsv'):
 t,a,b,m,u,v,*_=s.split('\t')
 for f in range(int(m)-int(u),int(m)+int(v)):weights[f]+=.40
cum=[0.]
for w in weights:cum.append(cum[-1]+w)
e=[0]
for k in range(1,20):
 n=min(range(e[-1]+1,1800-(20-k)),key=lambda i:abs(cum[i]-cum[-1]*k/20))
 e.append(n)
e.append(1800)
r=[dict(i=f'{j+1:02}',a=a,b=b) for j,(a,b) in enumerate(zip(e,e[1:]))]
assert len(r)==20 and len(set(z['a'] for z in r))==20
with open(os.environ['GITHUB_OUTPUT'],'a') as f:f.write('matrix='+json.dumps(r)+'\n')
