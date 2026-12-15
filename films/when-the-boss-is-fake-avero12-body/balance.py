"""Specific evidence and reaction cutaways; each replacement changes what viewers learn."""
from pathlib import Path
import copy
# (block, containing shot start, start, end, stored clip or still, source time, explanation)
# Source time for extracted stills is in seconds from the licensed live original.
INSERTS=[
 (1,18.32,21.92,23.5,'server-racks.jpg',None,'Move from estimated items to tangible storage context; no incident association'),
 (1,47.52,49.94,52.45,'seoul-commute.mp4',6.3,'Location again as narration separates evidence from inference'),
 (1,61.64,64.12,66.,'seoul-ddp.jpg',None,'No national identity inferred from language; return to observed place'),
 (1,74.4,76.8,78.,'seoul-hall.jpg',None,'Return to institution associated with the later regulatory count'),
 (1,78.,81.48,83.1,'server-racks.jpg',None,'Observed data outcome, not a financial transaction'),
 (1,154.32,155.55,158.1,'identity.jpg',None,'Estimate scope gives way to independently visible verification device'),
 (1,169.,171.64,173.7,'video-check.jpg',None,'Real interaction as positive contextual example after abstract comparison'),
 (1,192.46,195.88,198.46,'shopping-top.mp4',9.4,'Contrast AI usage estimate with commerce, not bank breach cost'),
 (1,211.95,211.95,213.72,'shopping-card.mp4',1.8,'Actual card-holding hand before clean access state'),
 (1,226.60,228.18,231.50,'shopping-desk.mp4',12.46,'Hold ordinary legitimate commerce context after comparison'),
 (1,278.25,278.25,279.52,'video-check.jpg',None,'Human context, then real call movement'),
 (1,283.32,286.66,288.46,'notification.mp4',3.3,'Actual phone receiving ordinary notification supports the scale explanation'),
 (1,296.92,296.92,299.6,'shopping-tablet.mp4',3.4,'Quiet pause in explanation without asserting any contact automated'),
 (1,303.62,307.70,309.62,'callback.mp4',5.9,'Actual action independently contacting someone'),
 (2,23.55,29.28,31.80,'ordinary-watch-payment.mp4',1.9,'Credential denominator followed by actual payment operation'),
 (2,94.42,94.42,96.0,'shopping-desk.mp4',4.05,'Still object orientation before live action',True),
 (2,108.8,111.04,115.06,'shopping-card.mp4',3.3,'Relevant action physically waits before approval'),
 (2,115.06,118.40,120.26,'shopping-tablet.mp4',11.1,'Distinct visual of products behind the comparison',True),
 (2,122.44,124.97,126.1,'merchant.mp4',4.03,'Legitimate actual seller between terms and review',True),
 (2,138.24,143.40,145.60,'merchant.mp4',5.55,'Physical seller context after reading the two trust checks',True),
 (2,151.18,155.07,157.5,'shopping-desk.mp4',5.06,'Look at ordinary purchase decision rather than imply a universal authorization tool',True),
 (2,170.58,174.78,177.36,'shopping-top.mp4',9.2,'An actual shopper pauses decision, after limit rules',True),
 (2,182.96,186.25,189.90,'shopping-tablet.mp4',3.85,'Real shopping remains unconfirmed at the end of the example'),
 (2,213.67,215.28,217.70,'server-racks.jpg',None,'Physical context, no assertion of core access'),
 (2,230.45,232.42,234.74,'merchant.mp4',2.4,'Ordinary seller grounded alongside statistical scope',True),
 (2,245.66,249.36,252.68,'callback.mp4',6.0,'Focused stop before end-call and callback advice',True),
 (2,257.98,261.20,263.42,'branch.mp4',3.15,'Brief independent document-review gesture after two-person rule',True),
 (2,307.50,309.67,312.70,'parcel.mp4',14.25,'Hold transaction consequence after final comparison',True),
]
def incorporate(rows):
    import math
    holds=[];filled=set()
    out=[]
    for block,start,end,shot,note in rows:
        applicable=[(i,x) for i,x in enumerate(INSERTS) if x[0]==block and start-1e-4<=x[2] and x[3]<=end+1e-4]
        if not applicable:
            out.append((block,start,end,shot,note));continue
        point=start
        for ix,(_,anchor,b,c,media,at,intent,*freeze) in sorted(applicable,key=lambda item:item[1][2]):
            if b<point-1e-4:raise ValueError(('overlap',note,b,point))
            if b>point+1e-4:
                temp=copy.deepcopy(shot)
                for ly in temp['layers']: ly['time_offset']=ly.get('time_offset',0)+int(round((point-start)*30))
                out.append((block,point,b,temp,note))
            if freeze:
                name=f'insert-{ix:02}.jpg';holds.append((name,media,at));ly={'source':name};cat='still'
            else:
                ly={'source':media};cat='still' if at is None else 'live'
                if at is not None:ly['at']=at
            if cat=='still':ly['crop']=[[0,[.5,.5,1.0]],[23,[.53,.52,1.10],'out']]
            out.append((block,b,c,dict(layers=[ly],category=cat,cost=1.2 if cat=='still' else 1.0),intent))
            filled.add(ix);point=c
        if point<end-1e-4:
            temp=copy.deepcopy(shot)
            for ly in temp['layers']:ly['time_offset']=ly.get('time_offset',0)+int(round((point-start)*30))
            out.append((block,point,end,temp,note))
    return out,holds,filled
