"""Plan exactly 20 ranges using the declared expected render cost of each final shot.

The approved intro is append-only and never enters the body render ranges.
"""
import json,sys,math,pathlib
def main(plan):
    data=json.loads(pathlib.Path(plan).read_text())
    cost=0.; cumulative=[0.]
    for shot in data:
        a,b=shot['first'],shot['last']
        assert a==len(cumulative)-1 and isinstance(b,int) and b>=a
        weight=float(shot['cost'])
        assert math.isfinite(weight) and weight>0
        for _ in range(b-a+1):
            cost+=weight
            cumulative.append(cost)
    n=len(cumulative)-1
    assert n>=20
    cuts=[0]
    for i in range(1,20):
        target=i*cost/20
        cuts.append(min(range(cuts[-1]+1,n-(20-i)+1),key=lambda j:abs(cumulative[j]-target)))
    cuts.append(n)
    out=[dict(index=j,first=a,last=b-1) for j,(a,b) in enumerate(zip(cuts,cuts[1:]))]
    assert len(out)==20 and sum(z['last']-z['first']+1 for z in out)==n
    print(json.dumps({'include':out},separators=(',',':')))
if __name__=='__main__':main(sys.argv[1])
