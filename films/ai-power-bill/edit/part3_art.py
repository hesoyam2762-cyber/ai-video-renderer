"""Last-section original 2.5D electrical hardware scenes (no footage is authored here)."""
from math import sin, cos, pi

MODES={'chip','demand','prompt','shared','forces','pjm','auction','questions','clamp','two_reads','check','closing'}

def build(g,mode,start=None,end=None):
    B,C,L,T,A,M=g.box,g.cyl,g.line,g.label,g.move,g.scale
    clear=(.014,.026,.053)
    def base(title,sub='',color='ice'):
        T(title,-7.10,3.54,.56,'white')
        if sub:T(sub,-7.08,2.77,.23,color)
    def appeared(name,time,xyz,dims,col='mint',bev=.035):
        v=B(name,xyz,dims,col,bev)
        M(v,[(0,(.001,.001,.001)),(max(0,time-.025),(.001,.001,.001)),(time+.025,(1,1,1)),(1,(1,1,1))])
        return v
    def track(name,xyz,col='ice',r=.047):
        return L(name,xyz,r,col)
    def reserve(x,y,z=0,color='orange'):
        a=B('Anchored transformer',(x,y,z+.59),(2.20,1.48,1.12),'cobalt',.16)
        B('Transformer lid',(x,y,z+1.16),(2.26,1.54,.13),color,.053)
        for k in range(7):
            B('Radiator fin',(x-.87+k*.29,y-.76,z+.58),(.12,.25,.85),'steel',.035)
        for dx in (-.88,.88):
            for dy in (-.57,.57):
                C('Anchor bolt',(x+dx,y+dy,z+.10),.075,.15,'steel')
        return a
    def server(x,y,z=0,height=2.2,shell='blue',active=0):
        B('Rack housing',(x,y,z+height/2),(1.05,.74,height),shell,.09)
        for i in range(6):
            zz=z+.20+(height-.34)*i/6
            B('Blade slot',(x,y-.38,zz),(.75,.10,.135),'navy',.028)
            q=B('Activity LED',(x+.28,y-.452,zz),(.10,.033,.059),'mint' if active else 'steel',.018)
            if isinstance(active,float):
                M(q,[(0,(.01,.01,.01)),(active, (.01,.01,.01)),(active+.10,(1,1,1)),(1,(1,1,1))])
    def frame(name,x,y,w,d,z=.01,col='navy'):
        return B(name,(x,y,z),(w,d,.21),col,.13)
    def office(x,y,r=1.05):
        h=.95
        B('Community load',(x,y,h/2),(r,.80,h),'ice',.07)
        for q in (-.25,0,.25):
            B('Lit window',(x+q,y-.408,.57),(.13,.027,.29),'mint',.018)
    def pole(x,y,z=0,col='steel',h=2.5):
        C('Pole shaft',(x,y,z+h/2),.08,h,col)
        B('Crossarm',(x,y,z+h),(.89,.11,.14),col,.025)
        for k in (-.31,0,.31):C('Insulator',(x+k,y,z+h+.11),.075,.20,'ice')
    def plate(x,y,z=0):
        C('Glazed ceramic plate',(x,y,z+.13),1.32,.16,'ice')
        C('Empty recessed center',(x,y,z+.225),.96,.032,'paper')
        track('Reserved rim',[(x+1.19*cos(k*2*pi/96),y+1.19*sin(k*2*pi/96),z+.24) for k in range(97)],'orange',.031)

    if mode=='chip':
        g.bg('navy');g.cam((9,-13,11),(0,0,.5),16.6)
        base('More efficient chips','LESS COMPUTATION OR COOLING PER JOB')
        frame('Circuit-board edge',.55,.30,8.75,4.3,.02,'cobalt')
        B('Chip package',(1.0,0,.26),(2.55,2.10,.35),'steel',.14)
        B('Heat spreader',(1.0,0,.53),(1.75,1.48,.24),'copper',.125)
        B('Cold plate',(1.0,0,1.00),(2.31,1.73,.27),'ice',.09)
        for j in range(10):
            x=.03+j*.215
            fin=B('Cooling fin',(x,.11,1.42),(.10,1.55,.55),'cobalt',.034)
            M(fin,[(0,(1,1,.05)),(.15,(1,1,.05)),(.37,(1,1,1)),(1,(1,1,1))])
        for i in range(4):
            y=-.65+i*.42
            track('Copper substrate',( (1.25,y,.253),(-1.3,y,.253),(-2.2,y+.32,.253),(-3.1,y+.32,.253) ),'steel',.025)
            z=B('Thermal path marker',(1.02,y,.65),(.13,.13,.13),'mint',.035)
            A(z,[(0,(1.02,y,.65)),(.27+i*.05,(1.02,y,.65)),(.62+i*.036,(1.02,y,1.64)),(.83+i*.037,(3.27,y,1.64)),(1,(3.27,y,1.64))])
        T('Illustrative cutaway',-7.06,-3.69,.22,'ice')

    elif mode=='demand':
        g.bg('navy');g.cam((7,-14,10),(0,0,.5),16.3)
        base('Cheaper per job is not fewer jobs','TASK ENERGY AND TASK COUNT CAN MOVE IN OPPOSITE DIRECTIONS')
        frame('Throughput bench',0,.52,10.6,3.7)
        for i in range(5):server(3.2+(i%3)*1.20,.12+(i//3)*1.04,active=.24+i*.085)
        track('Input bus',[(-4.75,-.08,.22),(2.3,-.08,.22),(3.1,-.08,.22)],'steel',.034)
        v=B('First task',(-4.4,-.08,.38),(1.65,.23,.20),'ice',.07)
        M(v,[(0,(1,1,1)),(.21,(1,1,1)),(.38,(.22,1,1)),(1,(.22,1,1))])
        A(v,[(0,(-4.4,-.08,.38)),(.39,(-2.25,-.08,.38)),(.60,(2.30,-.08,.38)),(1,(3.03,-.08,.38))])
        for i in range(13):
            y= -.78+(i%4)*.43
            x=-4.5+(i//4)*.67
            when=.28+i*.035
            p=appeared('Additional task',when,(x,y,.45),(.28,.18,.17),'mint')
            A(p,[(0,(x,y,.45)),(when,(x,y,.45)),(min(.94,when+.27),(3.0+(i%3)*.59,y,.45)),(1,(3.0+(i%3)*.59,y,.45))])
        T('Illustration • not a forecast',-7.07,-3.70,.22,'ice')

    elif mode=='prompt':
        g.bg('navy');g.cam((8,-15,11),(0,0,1.0),15.1)
        base('One prompt has no universal energy cost','MODEL  /  ANSWER LENGTH  /  HARDWARE  /  EXISTING LOAD')
        for side in (-1,1):
            x=side*2.7
            frame('Work queue tray',x,.26,4.45,3.20,.02,'cobalt')
            B('Request token',(x,-.88,.23),(3.24,.33,.13),'ice',.05)
            for i in range(4 if side<0 else 8):
                sz=(.68,.78,.08); y=.14+(i%2)*.90; u=x-.79+(i%2)*.38
                v=appeared('Model work layer',.11+i*.068,(u,y,.39+i*.175),sz,'blue' if i%2 else 'mint',.05)
                A(v,[(0,(u-1.6,y,.39+i*.175)),(.12+i*.066,(u-1.6,y,.39+i*.175)),(.19+i*.069,(u,y,.39+i*.175)),(1,(u,y,.39+i*.175))])
            for i in range(3 if side<0 else 7):
                xx=x-.98+i*.32
                appeared('Answer segment',.47+i*.059,(xx,-.39,.31),(.26,.17,.12),'mint')
        T('Two schematic runs • no measured watt-hours',-7.07,-3.69,.23,'ice')

    elif mode=='shared':
        g.footage();g.cam((7,-12,9),(0,0,.4),16)
        base('Can a new customer share fixed costs?','CONDITIONAL ON THE CONTRACT AND GRID CAPACITY')
        frame('Shared-node cutaway',2.4,.15,6.6,4.05,.01,'navy')
        reserve(3.55,.26)
        for x,y in ((.1,-.9),(1.3,-1.0),(2.4,-1.02)):office(x,y,.91)
        server(4.5,1.39,active=.50)
        track('Existing feeder',[(-.52,-.72,.21),(2.25,-.72,.21),(2.25,.25,.21),(2.99,.25,.21)],'ice')
        track('New connection',[(3.7,.28,.75),(4.5,.28,.75),(4.5,1.40,.75)],'steel')
        for i in range(5):
            n=B('Attached flow indicator',(3.7,.28,.75),(.16,.18,.17),'mint',.037)
            a=.21+i*.09
            A(n,[(0,(3.7,.28,.75)),(a,(3.7,.28,.75)),(a+.13,(4.5,.28,.75)),(a+.28,(4.5,1.40,.75)),(1,(4.5,1.40,.75))])
        T('Schematic • footage is illustrative',-7.1,-3.65,.21,'ice')

    elif mode=='forces':
        g.footage();g.cam((8,-13,10),(0,0,.3),17)
        base('Many costs share the same bill')
        frame('Regional system slice',2.8,.22,7.53,4.08,.16,'navy')
        for i,(key,col) in enumerate((('Fuel','ice'),('Upgrades','blue'),('Other investment','steel'))):
            yy=-1.05+i*1.14
            B(key+' switch',(1.1,yy,.65),(1.0,.62,.44),col,.095)
            track(key+' channel',[(1.59,yy,.65),(3.8,yy,.65),(4.1,.10,.65),(5.07,.10,.65)],col,.045)
            marker=B(key+' signal',(1.6,yy,.63),(.25,.22,.21),'mint',.06)
            t=.11+i*.145
            A(marker,[(0,(1.60,yy,.63)),(t,(1.60,yy,.63)),(t+.27,(3.8,yy,.65)),(t+.43,(4.17,.10,.65)),(1,(4.17,.10,.65))])
        B('Customer bill surface',(5.10,.09,.63),(1.0,1.04,.35),'paper',.09)
        T('Fuel  /  Upgrades  /  Other investments',-7.08,-3.67,.26,'ice')

    elif mode=='pjm':
        g.bg('navy');g.cam((6,-14,11),(0,0,.45),16.1)
        base('PJM capacity auction','JULY 2026  /  2028–29 DELIVERY')
        frame('Auction desk',.18,.05,10.8,5.30,.12,'cobalt')
        cap=[(-3.98,.45,1.34),(4.50,.45,1.34)]
        track('Regulatory cap',cap,'ice',.077)
        for j in range(10):
            x=-3.70+.79*j
            track('Scale groove '+str(j),[(x,.45,.28),(x,.45,1.20)],'steel',.018)
        z=B('Availability price flag',(-3.63,.43,.38),(.44,.40,.23),'mint',.065)
        A(z,[(0,(-3.63,.43,.38)),(.16,(-3.63,.43,.38)),(.43,(-.63,.43,.68)),(.66,(3.19,.43,1.34)),(1,(3.19,.43,1.34))])
        track('Price guide',[(-3.65,.43,.38),(-.63,.43,.68),(3.19,.43,1.34)],'ice',.043)
        T('REGULATORY CAP',2.00,1.60,.31,'ice')
        T('Availability price, not a retail rate',-7.04,-3.70,.25,'ice')

    elif mode=='auction':
        g.bg('navy');g.cam((8,-14,11),(0,0,.41),16.4)
        base('More load was part of the forecast','NOT PROOF OF A SINGLE CAUSE')
        frame('Resource balance platform',.10,.70,11.07,5.10,.02,'cobalt')
        # Broad resource and headline silhouettes intentionally not sized to an empirical ratio.
        for k in range(5):
            x=-4.25+.81*k
            B('Available resource module',(x,.69,.47),(.59,.62,.61),'ice',.08)
        for k in range(3):
            x=1.20+.84*k
            B('Forecast baseline module',(x,.68,.44),(.61,.66,.57),'steel',.07)
        for k in range(3):
            x=1.36+.84*k
            y=.80+(k%2)*.77
            a=.23+.13*k
            v=appeared('Additional forecast load',a,(x,y,.92),(.58,.65,.31),'mint')
            A(v,[(0,(x,y,1.80)),(a,(x,y,1.80)),(a+.20,(x,y,.92)),(1,(x,y,.92))])
        track('Clearing axis',[(-4.74,-.08,.33),(4.58,-.08,.33)],'steel',.04)
        track('Separation line',[(0,-1.3,.26),(0,2.38,.26)],'ice',.025)
        T('AVAILABLE RESOURCES',-6.64,-2.62,.29,'ice')
        T('FORECAST DEMAND',1.22,-2.62,.29,'mint')
        T('Schematic • PJM forecast context',-7.05,-3.69,.22,'ice')

    elif mode=='questions':
        g.footage();g.cam((7,-13,11),(0,0,.36),17)
        base('Ask for the actual agreement')
        frame('Document bay',2.95,.11,6.45,3.79,.02,'navy')
        folio=B('Public utility filing abstract',(3.10,.15,.23),(3.85,2.94,.12),'paper',.055)
        A(folio,[(0,(.37,-1.05,.25)),(.33,(3.10,.15,.25)),(1,(3.10,.15,.25))])
        for k in range(6):
            y=.84-k*.24
            line=B('Abstract document line',(3.10,y,.311),(2.16+(k%3)*.34,.057,.024),'steel',.010)
            A(line,[(0,(.37,y-1.20,.315)),(.33,(3.10,y,.315)),(1,(3.10,y,.315))])
        highlight=B('Highlighted obligation',(2.98,.14,.338),(2.65,.11,.039),'orange',.022)
        M(highlight,[(0,(.01,1,1)),(.34,(.01,1,1)),(.61,(1,1,1)),(1,(1,1,1))])
        T('Contracted power?',-7.03,1.46,.36,'white')
        T('Equipment required?',-7.03,.82,.36,'white')
        T('Who pays if it changes?',-7.03,.17,.36,'ice')
        T('Schematic filing • not an actual agreement',-7.04,-3.65,.22,'ice')

    elif mode=='clamp':
        g.bg('navy');g.cam((8,-11,11),(0,0,.50),15.8)
        base('The load can leave. The hardware cannot.','ILLUSTRATIVE CONTRACT TEST')
        frame('Fixed concrete utility base',1.39,.38,8.75,4.36,.06,'steel')
        reserve(2.42,.66,.26)
        track('Bolted service conductor',[(2.42,.4,.67),(.60,.4,.67),(.60,-1.61,.39),(-2.01,-1.61,.39)],'orange',.067)
        fol=B('Cancelled load book',(-1.9,-.08,.50),(2.66,1.65,.23),'paper',.075)
        tab=B('Load book tab',(-.64,-.34,.68),(.48,.33,.11),'mint',.045)
        A(fol,[(0,(-1.90,-.08,.50)),(.28,(-1.90,-.08,.50)),(.70,(-9,-.08,.50)),(1,(-9,-.08,.50))])
        A(tab,[(0,(-.64,-.34,.68)),(.28,(-.64,-.34,.68)),(.70,(-7.74,-.34,.68)),(1,(-7.74,-.34,.68))])
        T('Remaining obligation  __________________',-7.05,-3.68,.27,'orange')

    elif mode=='two_reads':
        g.bg('navy');g.cam((6,-15,11),(0,0,.44),17)
        base('Read the deal twice','HARDWARE STAYS THE SAME')
        for s in (-1,1):
            x=s*2.61
            frame('Matched bay shell',x,.60,4.59,3.90,.04,'cobalt')
            reserve(x,1.28,.19)
            track('Permanent electrical link',[(x,1.25,.53),(x,-.47,.53)],'orange',.041)
            for i in range(4):
                xx=x-1.35+.90*i
                if s<0 or i<2:
                    server(xx,-.49,height=1.28,active=.10+(i*.09 if s<0 else .44+i*.06))
                else:
                    B('Empty rack mounting points',(xx,-.49,.20),(.68,.53,.14),'steel',.035)
        fol=B('Single contract under both readings',(0,-2.55,.16),(2.8,.96,.13),'paper',.055)
        for k in range(3):B('Contract requirement',(0,-2.32-k*.21,.243),(1.92,.045,.02),'orange' if k==1 else 'steel',.011)
        T('1  /  FULL BAY',-6.45,-2.44,.32,'mint')
        T('2  /  HALF-EMPTY BAY',1.91,-2.44,.32,'ice')
        T('Same agreement • different outcome',-7.03,-3.68,.22,'ice')

    elif mode=='check':
        g.bg('navy');g.cam((6,-10,11),(0,0,.16),13.3)
        T('Whose name goes on the bill?',-7.10,4.07,.54,'white')
        B('Table linen',(0,.09,-.23),(11,6,.24),'paper',.15)
        plate(.50,.15,0)
        B('Table setting fork',(-1.30,.24,.21),(.13,1.21,.09),'steel',.024)
        track('Reserved seat conductor',[(-4.57,-1.25,.16),(-1.4,-1.25,.16),(.51,-1.25,.16),(.51,-.89,.16)],'orange',.046)
        doc=B('Unsigned check',(-3.8,.78,.41),(1.47,.82,.078),'paper',.037)
        A(doc,[(0,(-3.8,.78,.41)),(.18,(-3.8,.78,.41)),(.49,(.50,.15,.41)),(1,(.50,.15,.41))])
        for k in range(3):
            y1=.92-.14*k; y2=.29-.14*k
            name=B('Check line',(-3.8,y1,.458),(1.08,.044,.023),'orange' if k==1 else 'steel',.009)
            A(name,[(0,(-3.8,y1,.458)),(.18,(-3.8,y1,.458)),(.49,(.50,y2,.458)),(1,(.50,y2,.458))])
        lead=B('Visible reservation trail',(.51,-.88,.24),(.22,.22,.18),'orange',.06)
        A(lead,[(0,(.51,-.88,.24)),(.56,(.51,-.88,.24)),(.69,(.51,-1.25,.24)),(.97,(-4.61,-1.25,.24)),(1,(-4.61,-1.25,.24))])
        T('RESERVATION',-7.08,-3.62,.25,'orange')

    elif mode=='closing':
        g.footage();g.cam((6,-12,8),(0,0,.19),17)
        T('Follow the wire',-7.10,3.54,.56,(.009,.017,.041))
        pts=[(1.0,-2.83,.24),(2.08,-2.53,.24),(3.40,-1.86,.24),(4.15,-.38,.24),(4.35,1.23,.24)]
        track('Single service route',pts,'copper',.039)
        mark=B('One route, one live point',pts[0],(.16,.20,.16),'mint',.052)
        A(mark,[(0,pts[0]),(.22,pts[0]),(.38,pts[1]),(.53,pts[2]),(.69,pts[3]),(.83,pts[4]),(1,pts[4])])
        for k in range(3):
            hh=1.05-.19*k;x=3.12+k*.65;y=-1.84+k*.90
            pole(x,y,z=.20,col='ice',h=hh)
        T('Who paid to put it there?',-7.05,-3.59,.40,(.009,.017,.041))
    else:
        raise ValueError(f'Unsupported final-section mode: {mode}')

# A stable entrypoint for the shared dispatcher.
scene=build
