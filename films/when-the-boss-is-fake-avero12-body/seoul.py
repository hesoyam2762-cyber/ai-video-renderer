"""Authored Seoul case sequence: source, scope, result. Outputs editable SVGs and shot instructions."""
import json,sys,pathlib,html
D=pathlib.Path(sys.argv[1])
D.mkdir(parents=True,exist_ok=True)
OUT=pathlib.Path(sys.argv[2])
W,H=1920,1080
def svg(name,body):
    p=D/f'{name}.svg'
    p.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'+body+'</svg>')
    return f'seoul/{name}.png'
def t(x,y,s,size=36,fill='#F0F5FF',weight=500):
    return f'<text x="{x}" y="{y}" fill="{fill}" font-family="IBM Plex Sans" font-size="{size}" font-weight="{weight}">{html.escape(s)}</text>'
def rect(x,y,w,h,f): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}"/>'
def path(d,f,s='none',w=1):return f'<path d="{d}" fill="{f}" stroke="{s}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def reveal(at,span=9):return [[0,0],[at,0],[at+span,1,'out']] if at else [[0,0],[span,1,'out']]
def layer(source,**kw): return dict(source=source,**kw)
def label(name,title,sub,light=True,x=122,y=887):
    fg='#F0F5FF' if light else '#14342E'
    bg='#102842' if light else '#F7F1E7'
    w=max(345,len(title)*24,len(sub)*15)
    return svg(name,rect(x-15,y-44,w+31,89,bg)+t(x,y,title,36,fg,650)+t(x,y+30,sub,22,fg,500))
place=label('intro','SEOUL, SOUTH KOREA','CITY CONTEXT')
reported=label('early','7 firms in early reporting','NOT THE FINAL REGULATOR COUNT')
scope=label('review','14 OCTOBER 2026','REGULATORS’ LATER REVIEW')
server=label('server','ILLUSTRATIVE EQUIPMENT','NOT INCIDENT FOOTAGE',x=105,y=933)
historic=label('after','NO COMMON ATTACKER ESTABLISHED','FSC • 14 OCT 2026',x=100,y=928)
mint='#14342E'; paper='#F7F1E7'; teal='#007D82'; coral='#E5573F'
fsc=svg('fsc-base',rect(0,0,W,H,paper)+path('M950 746L1735 815 1843 339 1070 268Z','#E7D7C8')+path('M946 707L1718 779 1820 287 1055 214Z','#FDF9F1','#A9917D',2)+t(107,201,'FINANCIAL SERVICES COMMISSION',44,mint,600)+t(107,258,'14 October 2026  /  South Korea',34,mint)+t(115,958,'EACH TILE IS ONE AFFECTED FINANCIAL FIRM · NOT A PERSON',31,mint))
tiles=[]
for row in range(4):
    q=''
    for col in range(4):
        x=1070+165*col-19*row; y=306+104*row+13*col
        q+=path(f'M{x} {y}l131 12 -15 70 -131 -12Z','#AC8E78')
        q+=path(f'M{x} {y-6}l131 12 -15 70 -131 -12Z',teal)
        q+=path(f'M{x} {y-6}l131 12','none','#CEFFF0',3)
    tiles.append(svg(f'tiles-{row}',q))
sixteen=svg('fsc-result',t(102,552,'16',240,mint,650)+t(118,634,'financial firms',64,mint,600)+t(118,694,'with identified incidents',37,mint))
clue=svg('clue',rect(0,0,W,H,'#102842')+path('M141 425L1681 279 1809 832 286 976Z','#133556')+path('M146 382L1658 238 1798 780 287 934Z','#FAF6EF','#F0E2D9',3)+t(226,463,'CROWDSTRIKE',43,'#14342E',600)+t(226,542,'7 October 2026',33,'#14342E')+t(227,644,'Separate investigation',81,'#14342E',600)+t(227,729,'AI assistance in a campaign against financial firms.',39,'#14342E')+t(229,844,'EDITORIAL PARAPHRASE · NOT A REGULATOR COUNT',24,'#14342E'))
notebook=svg('book',rect(0,0,W,H,'#171625')+path('M110 858L979 970 1814 826 1559 290 949 348 375 258Z','#211E31')+path('M926 816L1804 766 1553 268 953 333Z','#D0B99F')+path('M112 774L926 816 953 333 361 242Z','#C7A985')+path('M113 747L926 792 953 313 361 221Z','#FAF6EF')+path('M926 792L1804 741 1553 245 953 313Z','#F7F1E7')+path('M926 792L953 313','none','#AE8870',4)+t(337,421,'THE RECORD',64,'#14342E',650)+t(1062,450,'What it can tell us',41,'#14342E',600)+t(230,944,'ILLUSTRATION · NO ACTUAL LOGS OR CUSTOMER DATA SHOWN',26))
trace=svg('trace',path('M341 474C478 461 550 495 649 527S808 585 894 574','none','#007D82',10)+path('M340 474C477 461 550 495 649 527S808 585 893 574','none','#A4E8F0',3)+t(1064,532,'AI assisted a person.',40,mint,650)+t(1065,619,'That is the observed claim.',30,mint))
limit=svg('limit',path('M1068 664H1590','none','#C24E34',4)+t(1067,725,'Not proof of autonomy.',40,'#A73A29',650))
spark=svg('contact',path('M863 561Q895 576 921 567','none','#A9E9CC',11)+path('M868 562Q895 573 919 567','none','#F0F5FF',4))
seoul=[]
def cut(a,b,cat,intent,*layers):
    seoul.append([1,a,b,dict(layers=list(layers),cost={'live':1.0,'still':1.3,'graphic':2.4}[cat],category=cat),intent])
cut(0,3.28,'live','Literal place reestablishment',layer('seoul-crosswalk.mp4',at=.30),layer(place,opacity=reveal(7)))
cut(3.28,6.68,'live','Street crosswalk match to moving aerial road geometry',layer('seoul-aerial.mp4',speed_map=[[0,2.3],[23,3.06,'linear'],[89,8.0,'in'],[103,8.47,'linear']],crop=[[0,[.48,.5,1.08]],[74,[.51,.5,1.01],'out']]))
cut(6.68,10.48,'live','Early press count labelled as a different reporting stage',layer('seoul-commute.mp4',at=3.8),layer(reported,opacity=reveal(55,7)))
cut(10.48,14.70,'still','Precise October review distinct from early footage',layer('seoul-hall.jpg',crop=[[0,[.51,.52,1.01]],[24,[.56,.52,1.18],'out']]),layer(scope,opacity=reveal(15,9)))
fs_layers=[layer(fsc),layer(sixteen,opacity=reveal(44,8))]
for i,q in enumerate(tiles):
    fs_layers.insert(i+1,layer(q,opacity=reveal(5+i*10,5),rect=[[0,[0,22,1920,1080]],[32+i*8,[0,0,1920,1080],'out']]))
cut(14.70,18.32,'graphic','4 by 4 equals 16 firms, first units then count; regulator scope',*fs_layers)
cut(18.32,23.50,'graphic','Separate leakage volume from number of firms; show qualifier and hold',layer('plates/records.png',crop=[[0,[.51,.52,1.06]],[24,[.50,.50,1.0],'out']]))
cut(23.50,27.22,'live','City context while caveat prevents conflating cases',layer('seoul-gate.mp4',at=1.3),layer(historic,opacity=reveal(10,8)))
cut(27.22,30.94,'graphic','Separate dated research source, nonprocedural paraphrase',layer(clue,crop=[[0,[.5,.51,1.0]],[17,[.5,.55,1.06],'out']]))
cut(30.94,34.48,'live','Real street angle reconnects geography without implicating buildings',layer('seoul-urban.mp4',at=6.4))
cut(34.48,39.06,'still','Documented activity vs illustrative equipment; reveal rack facing',layer('server-racks.jpg',crop=[[0,[.49,.50,1.0]],[26,[.56,.50,1.16],'out']]),layer(server,opacity=reveal(4)))
cut(39.06,42.60,'still','Equipment detail, not suspect infrastructure',layer('patch.jpg',crop=[[0,[.52,.51,1.02]],[20,[.57,.52,1.19],'out']]),layer(server))
cut(42.60,47.52,'graphic','Narrated notebook metaphor with spatial proof moving along paper',layer(notebook),layer(trace,mask=[[0,[0,0,0,1]],[83,[0,0,1,1],'linear']]))
cut(47.52,52.45,'graphic','Causal boundary: trace does not show autonomous operation',layer(notebook),layer(trace),layer(spark,opacity=[[0,0],[19,0],[29,1],[52,0]]),layer(limit,opacity=reveal(46,8)))
cut(52.45,54.60,'live','Switch back to observational city image as attribution caveat starts',layer('seoul-intersection.mp4',at=2.0))
OUT.parent.mkdir(parents=True,exist_ok=True)
OUT.write_text(json.dumps(seoul,indent=2))
