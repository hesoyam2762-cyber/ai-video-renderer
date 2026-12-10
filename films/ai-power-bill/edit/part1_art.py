"""Act I. Physical grids carry the distinction between requested, reserved and used."""
from math import sin, cos, pi, radians
from types import SimpleNamespace

MODES = ('reserve','ohio','plate','bill','heater','racks','transformer','sites',
         'cancel','crane','requests','national','servers','localmap','fence','reserve100')

def build(g, mode, start, end):
    if mode not in MODES:
        return
    blue, mint, orange = 'cobalt', 'mint', 'orange'
    steel, ink, white = 'steel', 'navy', 'white'
    def cam(scale=16, target=(0,0,.7), side=3.5):
        g.cam((side,-17,9), target, scale)
    def label(s, x,y,n=.27,c=white):
        return g.label(s,x,y,n,c)
    def word(s,p,n=.25,c=white):
        return g.txt(s,p,n,c)
    def box(s,p,d,c=steel,r=.05):
        return g.box(s,p,d,c,r)
    def line(s,pts,r=.028,c=blue):
        return g.line(s,pts,r,c)
    def cyl(s,p,r,d,c=steel,rot=None):
        return g.cyl(s,p,r,d,c,rot)
    def pin(s,p,c=mint,r=.09):
        q=cyl(s,p,r,.12,c)
        cyl(s+' housing',(p[0],p[1],p[2]-.07),r*1.35,.04,ink)
        return q
    def track(s,path,lo,hi,c=mint,r=.072):
        bead=cyl(s,path[0],r,.065,c)
        lengths=[0.]
        for a,b in zip(path,path[1:]):
            lengths.append(lengths[-1]+sum((i-j)**2 for i,j in zip(a,b))**.5)
        length=max(.001,lengths[-1])
        g.move(bead,[(lo+(hi-lo)*d/length,p) for d,p in zip(lengths,path)])
        return bead
    def grow(o,t=.22,u=.42):
        g.scale(o,[(0,(.001,.001,.001)),(t,(.001,.001,.001)),(u,(1,1,1))])
    def circle(s,x,y,z,r,th=.032,c=steel):
        return line(s,[(x+r*cos(a*pi/32),y+r*sin(a*pi/32),z) for a in range(65)],th,c)
    def gridpad(x=0,y=0,w=5,h=3):
        box('Insulated yard slab',(x,y,-.15),(w,h,.22),ink,.1)
        for q in range(-4,5):
            yy=y+q*h/10
            line('etched slab seam',[(x-w*.44,yy,-.034),(x+w*.44,yy,-.034)],.008,'grey')
    def transformer(x=0,y=0,k=1,res=True):
        # Shared family: flat transformer lid, cooling fins, ceramic bushings, buried conduit.
        def p(a,b,c):return (x+k*a,y+k*b,k*c)
        def b(a,position,dims,c=steel,r=.05):
            return box(a,p(*position),tuple(k*q for q in dims),c,r*k)
        b('foundation',(0,0,.11),(3.1,2.14,.20),ink)
        for a in [-.92,.92]:
            b('foundation shoe',(a,0,.22),(.27,1.9,.13),'grey')
        b('welded transformer tank',(0,0,.83),(2.42,1.34,1.33),steel,.13)
        b('bolted removable cover',(0,0,1.51),(2.52,1.42,.14),'grey')
        for side in (-1,1):
            for i in range(-5,6):
                b('folded radiator fin',(i*.18,side*.73,.82),(.069,.29,.85),'grey',.012)
        for i in [-1,0,1]:
            for j in range(4):
                cyl('ceramic bushing rib',p(.73*i,.12,1.68+.082*j),.10*k,.047*k,'paper')
            cyl('lead terminal',p(.73*i,.12,1.99),.047*k,.15*k,'copper')
        cable=[p(-3.9,.45,.17),p(-2.2,.45,.17),p(-1.86,.36,.19),p(-1.51,.13,.31),p(-1.29,.04,.55),p(-1.13,.02,.66)]
        line('steel-shielded feed',cable,.085*k,ink)
        if res:
            for a,b in [((-1.5,-1.03,.22),(1.5,-1.03,.22)),((1.5,-1.03,.22),(1.5,.87,.22)),((-1.5,-1.03,.22),(-1.5,.87,.22))]:
                line('reserved envelope', [p(*a),p(*b)],.026*k,orange)
        return cable
    def page(x=1.5,y=0,z=.21,w=4,h=3,c='paper'):
        box('Matte source sheet',(x,y,z),(w,h,.068),c,.035)
        for i in range(6):
            yy=y+.52-i*.18
            box('Printed text rule',(x-.15,yy,z+.043),(w*(.61 if i in (0,3) else .72),.024,.008),'grey',.001)
        return (x,y,z)
    def rack(x,y,z=.9,k=1):
        holder=box('Network cabinet',(x,y,z),(1.12*k,.97*k,1.78*k),ink,.05)
        for row in range(7):
            h=z-.66*k+row*.22*k
            box('Rack unit',(x,y-.5*k,h),(1*k,.09*k,.153*k),steel,.01)
            pin('Link LED',(x+.36*k,y-.56*k,h),mint,.032*k)
        return holder
    def topo(x=1.4,y=.2,c=blue):
        gridpad(x,y,6.1,3.8)
        route=[(x-2.85,y-.98,.075),(x-1.6,y-.98,.075),(x-1.13,y-.49,.075),
               (x+.11,y-.49,.075),(x+.61,y+.14,.075),(x+1.6,y+.14,.075),(x+2.55,y+1.06,.075)]
        line('Main physical feeder',route,.082,'steel')
        for i in range(3):
            off=.23+i*.45
            line('Local topographic row',[(x-2.8,y+off,.02),(x-1.57,y+off,.02),
                 (x-.7,y+off*.75,.02),(x+.3,y+off*.75,.02),(x+2.5,y+off+.25,.02)],.014,'grey')
        return route
    def gauge(x,y,z=.12,r=1.1):
        cyl('Meter body',(x,y,z),r,.21,steel)
        cyl('Meter enamel dial',(x,y,z+.124),r*.9,.061,ink)
        for n in range(27):
            a=pi*(.18+n*.65/26)
            u=r*(.71 if n%5==0 else .78)
            v=r*.86
            line('engraved scale tick',[(x+u*cos(a),y+u*sin(a),z+.168),
                                        (x+v*cos(a),y+v*sin(a),z+.168)],.009,'grey')
        pin('meter axle',(x,y,z+.177),'ice',.07)
        return (x,y,z+.2)
    foot = mode in ('reserve','bill','racks','transformer','sites','cancel','crane','servers','localmap','fence')
    if foot:g.footage()
    else:g.bg('navy')
    cam()
    if mode=='reserve':
        gridpad(2.15,0,7.7,3.55)
        cable=transformer(3.75,.3,.76,True)
        path=[(-.85,.04,.16)]+cable
        line('dark plate continuation',path,.051,steel)
        track('live current stops short of future bay',path[:4],.15,.42)
        for j in (-1,1):
            line('outlined unused equipment bay',[(.2,-1.22,.025),(.2,j*.43,.025),
                  (.95,j*.43,.025)],.028,orange)
        title=g.txt('RESERVED',(1.4,-1.3,.35),.24,orange)
        grow(title,.38,.54)
        label('POWER HELD IN RESERVE',-7.15,-3.52,.40,'ice')

    elif mode=='ohio':
        cam(13,(0,0,.45),.8)
        p=page(1.3,.2,.17,6.2,3.65)
        line('retained feeder under paper',[(-5,-1.35,.08),(-.8,-1.35,.08),(-.24,-.75,.09),
                                          (-.24,1.28,.09),(5.4,1.28,.09)],.08,steel)
        word('OHIO  /  JULY 2025',(-1.41,.84,.83),.35,ink)
        word('Data center capacity commitments',(-1.4,.48,.62),.24,ink)
        h=box('Minimum-demand line marker',(1.25,-.38,.215),(4.65,.10,.018),orange,.01)
        grow(h,.22,.52)
        label('PUCO  •  CASE 24-0508-EL-ATA',-6.63,-3.35,.23,'ice')
        label('Minimum billing demand',-6.63,-2.78,.53,white)
        label('RULE SUMMARY  /  NOT A QUOTE',-6.6,-2.38,.19,orange)

    elif mode=='plate':
        cam(13,(0,0,.4),1.8)
        box('Table linen',(1.3,.1,-.23),(11,6,.24),'paper',.15)
        ring=cyl('Glazed ceramic plate',(2.4,.5,.13),1.32,.16,'ice')
        interior=cyl('Empty recessed center',(2.4,.5,.225),.96,.032,'paper')
        rim=circle('Reserved rim',2.4,.5,.24,1.19,.031,orange)
        for z,obj in [(.13,ring),(.225,interior)]:
            g.move(obj,[(0,(5.4,.5,z)),(.27,(2.4,.5,z))])
        g.move(rim,[(0,(3,0,0)),(.27,(0,0,0))])
        for x in (.56,4.21):
            box('Cast cutlery handle',(x,.35,.08),(.072,1.28,.078),steel,.027)
            box('Silver cutlery shoulder',(x,.89,.075),(.17,.28,.078),steel,.047)
        tag=word('RESERVED',(1.48,-1.46,.39),.28,ink)
        grow(tag,.22,.38)
        label('THE CAPACITY IS THERE FIRST',-7.06,2.75,.30,orange)
        label('Schematic analogy',-7.06,2.37,.19,'ice')

    elif mode=='bill':
        cam(14,(0,0,.45),1.2)
        gauge(3.55,.65,.22,.88)
        page(3.05,-.28,.1,4.45,3.2)
        case=box('Usage line rule',(3.17,-1.21,.2),(3.8,.072,.02),mint,.013)
        grow(case,.4,.56)
        word('ENERGY USED',(1.55,-.56,.52),.26,ink)
        word('kWh',(3.18,-.78,.6),.61,ink)
        label('Kilowatt-hours',-7.15,-2.92,.55,white)
        label('ILLUSTRATIVE BILL LINE',-7.15,-3.41,.22,'ice')

    elif mode=='heater':
        cam(14,(.6,0,.55),1.25)
        gridpad(2,0,6.8,3.6)
        box('Plug-in heater shell',(4,.15,.65),(2,1.31,1.35),steel,.15)
        box('Dark vent inset',(4,-.54,.72),(1.75,.13,.98),ink,.04)
        for v in range(8):
            box('Ceramic vent vane',(3.3+v*.2,-.63,.73),(.051,.12,.87),'grey',.014)
        heatpath=[(3.05,-.2,.15),(2.4,-.2,.15),(1.75,.25,.15),(1.22,.25,.15)]
        line('Plug line',heatpath,.07,steel)
        box('Outlet block',(1.04,.25,.23),(.52,.61,.41),'paper',.07)
        track('Same power while on',list(reversed(heatpath)),.18,.36)
        for i,(name,w,on) in enumerate([('60 MIN',3.3,.32),('30 MIN',1.65,.61)]):
            y=-1.24-i*.52
            line('time rail',[(-3.8,y,.15),(-.5,y,.15)],.018,steel)
            bar=box('run duration '+name,(-3.8+w*.5,y,.18),(w,.18,.05),mint,.018)
            g.scale(bar,[(0,(.001,1,1)),(on,(.001,1,1)),(on+.15,(1,1,1))])
            g.move(bar,[(0,(-3.8,y,.18)),(on,(-3.8,y,.18)),(on+.15,(-3.8+w*.5,y,.18))])
            word(name,(-4.83,y,.27),.21,'ice')
            word(('1 kWh','0.5 kWh')[i],(-.32,y,.28),.25,mint)
        label('FIXED DRAW WHEN ON: 1,000 W',-6.95,2.88,.32,orange)
        label('RUN TIME CHANGES ENERGY',-6.95,2.36,.22,'ice')

    elif mode=='racks':
        cam(15,(0,0,.76),3.7)
        gridpad(3,0,6.4,3.3)
        p=transformer(1.2,-.46,.58,False)
        for x,y in [(4.6,.38),(5.66,.56),(4.6,1.45),(5.66,1.6)]:
            rack(x,y,.76,.83)
        route=[(-.85,-.68,.105),(1.26,-.68,.105),(2.5,-.68,.105),
               (3.15,-.2,.105),(3.9,-.2,.105),(4.62,-.06,.135)]
        line('Substation to server rows',route,.066,steel)
        track('Metered real load',route,.28,.64)
        label('SAME PRINCIPLE. A MUCH BIGGER OUTLET.',-7.1,-3.38,.26,'ice')

    elif mode=='transformer':
        cam(12,(.9,0,.65),2.8)
        gridpad(2.1,0,6.4,3.6)
        p=transformer(3.25,.25,1.03)
        track('One brief peak draw',p,.42,.71)
        meter=box('Month use indicator',(2.75,-1.7,.26),(2.4,.13,.12),mint,.04)
        g.scale(meter,[(0,(1,1,1)),(.57,(1,1,1)),(.8,(.42,1,1))])
        g.move(meter,[(0,(2.75,-1.7,.26)),(.57,(2.75,-1.7,.26)),(.8,(2.05,-1.7,.26))])
        label('LESS ENERGY',-7.06,-2.35,.31,'mint')
        label('SAME RATED HARDWARE',-7.06,-2.93,.36,orange)

    elif mode=='sites':
        route=topo(2.4)
        pin('existing connection',route[1],mint,.13)
        spine=route[3]
        for j,(x,y) in enumerate([(.5,1.43),(2.3,.57),(4.72,-1.22)]):
            v=(x,y,.11)
            circle('alternative site socket',x,y,.09,.26,.043,steel)
            wall=box('potential footprint',(x,y,.055),(.68,.42,.08),ink,.04)
            arm=[spine,(spine[0]+(x-spine[0])*.65,spine[1],.09),v]
            line('prospective connection',arm,.032,orange)
            pulse=track('option request',list(reversed(arm)),.12+.09*j,.32+.1*j,orange)
            grow(pulse,.08+.09*j,.12+.09*j)
            g.scale(pulse,[(0,(.001,.001,.001)),(.12+.09*j,(1,1,1)),(.59,(1,1,1)),(.72,(.001,.001,.001))])
            word(('HIGHWAY','FORMER PLANT','COUNTY LINE')[j],(x-.41,y+.33,.27),.15,'ice')
        label('THREE SITES MAY BE ONE PROJECT',-7.14,-3.41,.34,'ice')
        label('ILLUSTRATIVE NETWORK',-7.14,-3.78,.18,orange)

    elif mode=='cancel':
        gridpad(2.5,.1,6,3)
        transformer(.87,.41,.62)
        pad=box('Installed foundation never disconnected',(4.01,.31,.06),(2.3,1.72,.24),steel,.12)
        for dx in [-.76,.76]:
            for dy in [-.57,.57]:
                cyl('exposed foundation bolt',(4.01+dx,.31+dy,.25),.052,.18,'copper')
        line('buried cable stub',[(1.61,.14,.08),(2.19,.14,.08),(2.54,.3,.08),(3.08,.3,.11)],.065,mint)
        paper=box('Unbuilt footprint plan',(4.01,.31,.87),(2.05,1.55,.045),'paper',.025)
        g.move(paper,[(0,(4.01,.31,.87)),(.34,(4.01,.31,.87)),(.66,(7.75,1.13,1.72))])
        g.rotate(paper,[(0,(0,0,0)),(.37,(0,0,0)),(.68,(0,-.7,.28))])
        label('THE PROJECT CAN GO.',-7.1,-2.75,.38,white)
        label('THE FOUNDATION STAYS.',-7.1,-3.29,.35,orange)

    elif mode=='crane':
        gridpad(3,.18,6.85,3.8)
        box('Wet concrete foundation',(3.08,.02,.1),(2.9,1.72,.37),'grey',.07)
        for i in range(5):
            x=2.15+i*.43
            cyl('Foundation rebar',(x,.09,.49),.031,.54,steel)
        line('Crane tower',[(4.9,.63,0),(4.9,.63,2.91)],.073,orange)
        line('Crane jib',[(2.44,.63,2.91),(5.48,.63,2.91)],.059,orange)
        line('Crane diagonal',[(5.35,.63,2.91),(4.9,.63,2.36),(4.40,.63,2.91)],.037,steel)
        box('Footing load',(3.24,.63,.94),(.85,.51,.28),steel,.05)
        hook=cyl('Hanging hook',(3.24,.63,2.23),.071,.20,orange)
        g.move(hook,[(0,(3.24,.63,2.23)),(.22,(3.24,.63,2.23)),(.64,(3.24,.63,1.19))])
        box('Lead-time rail',(3.18,-1.35,.14),(3.73,.11,.08),steel,.023)
        pm=box('Long lead pin',(1.29,-1.35,.15),(.20,.20,.12),mint,.018)
        g.move(pm,[(0,(1.29,-1.35,.15)),(.63,(3.38,-1.35,.15)),(.9,(5.01,-1.35,.15))])
        label('BUILD BEFORE THE SERVERS ARRIVE',-7.1,-3.02,.35,white)
        label('ILLUSTRATIVE BUILD SEQUENCE',-7.1,-3.51,.19,orange)

    elif mode=='requests':
        cam(15,(0,0,.48),1.3)
        box('One shared zero ruler spans the two dates',(-.25,-2.14,.235),(9.30,.075,.05),'ice',.018)
        for k in range(19):
            box('Etched zero ruler tick',(-4.75+.5*k,-2.14,.265),(.017,.20 if k%4==0 else .09,.011),'grey',.002)
        for x,head,cap,d,h,c,t0 in [(-2.71,'REQUESTS','Before tariff approval','30,000 MW',2.15,orange,.20),
                                    (2.25,'SIGNED CONTRACTS','February 2026 update','5,642 MW',2.15*(5642/30000),mint,.45)]:
            page(x,.3,.18,4,3.8)
            box('Baseline of comparable MW scale',(x,-.66,.26),(3.06,.07,.042),steel,.013)
            p=box('Magnitude on a shared MW scale',(x-.81,.11,.25+h*.5),(.48,.69,h),c,.035)
            g.scale(p,[(0,(1,1,.001)),(t0,(1,1,.001)),(t0+.21,(1,1,1))])
            g.move(p,[(0,(x-.81,.11,.25)),(t0,(x-.81,.11,.25)),(t0+.21,(x-.81,.11,.25+h*.5))])
            word(head,(x-1.72,-1.24,.47),.235,ink)
            word(d,(x-1.10,-.49,.62),.40,ink)
            word(cap,(x-1.72,-1.61,.38),.187,ink)
        label('AEP OHIO  /  DIFFERENT STATUSES AND DATES',-7.15,3.3,.29,'ice')
        label('THE GAP IS NOT A CANCELLATION COUNT',-7.1,-3.72,.25,orange)

    elif mode=='national':
        cam(17,(0,0,.63),1.8)
        line('time axis',[(-5.65,0,.05),(4.12,0,.05)],.042,steel)
        line('share axis',[(4.12,0,.05),(4.12,0,3.95)],.042,steel)
        for y in [0,.9,1.8,2.7,3.6]:
            line('benchmark line',[(-3.5,.09,y+.05),(4.1,.09,y+.05)],.014,'grey')
        for x,tag,h,c,t in [(3.78,'9.5%',2.22,blue,.35),(4.10,'11.8%',2.76,mint,.52),(4.42,'15.3%',3.56,blue,.70)]:
            guide=box('Scenario column at 2030',(x,0,h*.5+.05),(.18,.15,h),c,.025)
            g.scale(guide,[(0,(1,1,.001)),(t,(1,1,.001)),(t+.13,(1,1,1))])
            g.move(guide,[(0,(x,0,.05)),(t,(x,0,.05)),(t+.13,(x,0,h*.5+.05))])
            tag_obj=word(tag,(4.7,0,h),.28,c)
            grow(tag_obj,t,t+.13)
        label('U.S. DATA-CENTER ELECTRICITY SHARE',-7.04,3.32,.34,'ice')
        label('2030 SCENARIOS  /  NOT A MEASUREMENT',-7.04,2.82,.22,orange)
        label('11.8% reference case',-7.04,-3.01,.39,mint)
        label('LBNL  /  2025 UPDATE  /  ALL DATA CENTERS',-7.04,-3.51,.20,'ice')

    elif mode=='servers':
        cam(18,(.15,0,.8),2.5)
        for x,y in [(4.11,.22),(5.37,.71),(6.37,1.47)]:
            rack(x,y,.85,.87)
        line('One shared connection bus',[(2.0,-.82,.13),(5.0,-.82,.13),(6.32,.91,.13)],.05,steel)
        for i,desc in enumerate(('Video call','Search','AI workloads')):
            x=3.75+i*.93
            p=[(2.0,-.81,.15),(x,-.81,.15),(x,-.2,.36)]
            q=track('Undivided traffic evidence',p,.16+.15*i,.35+.13*i, mint if i<2 else blue)
            tx=word(desc,(2.7+i*.98,-1.35,.25),.16,white)
            grow(tx,.12+.14*i,.26+.14*i)
        label('ALL DATA CENTERS',-7.06,-2.89,.47,'ice')
        label('NO ESTIMATED AI-ONLY SPLIT',-7.06,-3.44,.20,orange)

    elif mode=='localmap':
        route=topo(2.65,.07)
        a=route[3]
        ground=[(-2.7,1.46,.11),(-1.9,1.46,.11),(-1.2,.58,.11),a]+route[4:]
        line('National scale stitched to one local line',ground,.034,blue)
        track('Map anchor carried through scales',ground,.13,.76)
        circle('County scale',a[0],a[1],.083,1.03,.023,'grey')
        circle('Connection scale',a[0],a[1],.087,.34,.037,orange)
        pin('Same anchor, tighter crop',a,mint,.12)
        label('ONE CONNECTION AT A TIME',-7.09,-3.34,.35,'ice')

    elif mode=='fence':
        cam(17,(0,0,.7),2.9)
        gridpad(2.1,0,8.75,4.28)
        x=2.81
        for y in [-1.66,0,1.66]:
            box('Retained steel fence upright',(x,y,.88),(.16,.16,1.78),steel,.019)
        for z in [.28,.83,1.44]:
            line('Straight fence strand',[(x,-1.66,z),(x,1.66,z)],.014,steel)
        p=transformer(4.44,.42,.61)
        for y in [-1.0,.07,1.2]:
            box('Neighborhood lot',(.3,y,.1),(1.55,.71,.12),ink,.04)
            box('House body',(.3,y,.34),(.65,.49,.42),'paper',.036)
            roof=box('Pitched roof edge',(.3,y,.55),(.78,.59,.14),blue,.018)
            g.rotate(roof,[(0,(0,.24,0))])
        f=[(-.52,-1.4,.075),(1.43,-1.4,.075),(1.92,-.55,.075),(3.35,-.55,.075)]
        line('One feeder across both sides of fence',f,.046,steel)
        track('Neighborhood connection anchor',f,.2,.68)
        label('SAME PROJECT. DIFFERENT VIEW.',-7.15,-3.36,.34,white)

    elif mode=='reserve100':
        cam(14,(.75,0,.68),2.45)
        gridpad(2.04,0,7.4,3.6)
        t=transformer(3.65,.33,1.03)
        # One orange 100 MW physical rail; no animation can collapse the transformer.
        line('Fixed rated capacity rail',[(-3.28,-.85,.26),(.56,-.85,.26)],.08,orange)
        draw=box('Actual power rail',(-1.36,-1.38,.235),(3.84,.20,.09),mint,.023)
        g.scale(draw,[(0,(1,1,1)),(.36,(1,1,1)),(.63,(.5,1,1))])
        g.move(draw,[(0,(-1.36,-1.38,.235)),(.36,(-1.36,-1.38,.235)),(.63,(-2.32,-1.38,.235))])
        word('100 MW RESERVED',(-3.3,-.67,.43),.27,orange)
        new=word('50 MW DRAWN',(-3.3,-1.30,.42),.34,mint)
        grow(new,.48,.65)
        label('ILLUSTRATIVE EXAMPLE  /  NOT A PROJECT',-7.11,3.30,.23,'ice')
        label('THE COST OF THE HARDWARE IS ALREADY HERE',-7.1,-3.57,.26,orange)
