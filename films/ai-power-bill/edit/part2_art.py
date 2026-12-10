"""Original 2.5D explanatory geometry for chapter two. No rendering here."""
from math import sin, cos, tau, pi

MODES = ('ohio_order','floor','fork','ramp','contract','virginia','delivery',
         'bottleneck','watchdog','tax','construction','boundaries','sequence')
def _in(g, obj, t, s=(1,1,1), d=.10):
    g.scale(obj, [(0,(.001,.001,.001)), (max(0,t),(.001,.001,.001)),(min(1,t+d),s)])
def _p(g,name,a,b,c='steel',r=.035):
    return g.line(name,[a,b],r,c)
def _hdr(g,k,h,sub=None):
    g.label(k,-7.12,3.8,.24,'mint')
    g.label(h,-7.12,3.27,.53,'white')
    if sub: g.label(sub,-7.12,2.77,.27,'ice')
def _outside(g,k,h):
    g.label(k,-7.12,3.82,.22,'mint')
    g.label(h,-7.12,3.32,.42,'white')
def _bg(g):
    g.bg('navy')
    g.cam((0,-.8,20),scale=16)
def _tab(g, x,y,c='mint'):
    return g.box('Report division',(x,y,.9),(.14,.46,.12),c,.035)
def _page(g, name, x=0, y=-.74, width=9.9, height=5.1):
    g.box(name+' paper shadow',(x+.12,y-.15,.05),(width,height,.16),'black',.05)
    g.box(name+' paper body',(x,y,.23),(width,height,.14),'paper',.045)
def _shown(g, title, loc, s, c, at):
    x=g.txt(title,loc,s,c)
    _in(g,x,at)
def _pole(g, x,y=.0,z=.0):
    g.box('Pole shaft',(x,y-.35,z),(.11,1.35,.17),'steel')
    g.box('Crossarm',(x,y+.25,z),(.52,.11,.17),'steel')
    for d in (-.20,.20):g.cyl('Insulator',(x+d,y+.31,z+.1),.065,.13,'ice')
def _track(g, name, pts, color='mint', start=.1, end=.6, size=.14):
    obj=g.cyl(name,pts[0],size,.12,color)
    g.move(obj,[(0,pts[0]),(start,pts[0])]+[(start+(end-start)*i/(len(pts)-1),p) for i,p in enumerate(pts[1:],1)])
    return obj

def ohio_order(g):
    _bg(g)
    _hdr(g,'OHIO  /  RATE ORDER','A specific tariff, not a national rule')
    _page(g,'Docket', y=-.54, height=4.7)
    g.txt('OHIO POWER COMPANY',(-4.22,1.12,.48),.43,'navy')
    g.txt('P.U.C.O. NO. 22  /  DCT  /  SHEET 223-4',(-4.22,.56,.47),.29,'navy')
    g.txt('After the ramp period',(-4.12,-.05,.47),.32,'navy')
    g.txt('For contracts above 75 MW:',(-4.12,-.47,.47),.30,'navy')
    bar=g.box('Raking underlight',(0,-.98,.42),(8.05,.44,.03),'orange',.025)
    g.move(bar,[(0,(0,1.0,.42)),(.20,(0,.72,.42)),(.32,(0,-.98,.42)),(.83,(0,-.98,.42))])
    _shown(g,'57.5 MW + all capacity above 75 MW',(-4.12,-.98,.53),.36,'navy',.34)
    _shown(g,'Contract formula capped at 85% of capacity',(-4.12,-1.62,.49),.25,'navy',.57)
    g.label('TARIFF RULE, PARAPHRASED  /  OHIO POWER  /  SHEET 223-4',-7.12,-3.95,.22,'ice')

def floor(g):
    _bg(g)
    _hdr(g,'ILLUSTRATIVE  /  CONTRACT DEMAND','Actual draw falls. The minimum does not.')
    y=-.48
    for i in range(11):
        x=-5+i
        _p(g,'Scale tick',(x,y-.21,0),(x,y+.04,0),'ice',.022)
    _p(g,'Fixed rail',(-5,y,0),(5,y,0),'steel',.082)
    g.label('0',-5.0,-1.15,.22,'ice')
    g.label('100 MW contracted',3.65,-1.15,.25,'ice')
    stop=g.box('Mechanical billing stop',(3.25,y,.13),(.24,1.1,.24),'orange',.06)
    g.box('Rail end',(5,y,.05),(.22,.38,.28),'steel')
    draw=g.box('Sliding measured demand',(4.92,y+.24,.45),(.20,.75,.22),'mint',.06)
    g.move(draw,[(0,(4.92,y+.24,.45)),(.40,(4.92,y+.24,.45)),(.535,(0,y+.24,.45)),(1,(0,y+.24,.45))])
    metered=g.txt('50 MW metered peak',(-2.10,.42,.22),.47,'mint')
    _in(g,metered,.514,d=.026)
    limit=g.txt('82.5 MW contract floor',(1.05,-1.87,.22),.43,'orange')
    _in(g,limit,.395,d=.022)
    _p(g,'Capacity gap low',(0,y-.61,0),(0,y-.84,0),'ice',.023)
    _p(g,'Capacity gap high',(3.25,y-.61,0),(3.25,y-.84,0),'ice',.023)
    _in(g,_p(g,'Capacity gap bracket',(0,y-.85,0),(3.25,y-.85,0),'ice',.025),.53)
    g.label('Post-ramp example; recent billed demand can raise the floor',-5,-2.61,.27,'ice')

def fork(g):
    g.footage()
    _outside(g,'A SHARED CONNECTION  /  ILLUSTRATION','The same connection, two kinds of risk')
    hub=(.23,-1.15,0)
    pts=[(-5.4,-2.77,0),(-2.2,-2.77,0),hub,(2.3,-1.15,0),(5.4,-2.77,0)]
    g.line('Single shared route',pts,.066,'ice')
    g.cyl('Capacity junction',hub,.24,.14,'orange')
    for i,x in enumerate((-5.4,5.4)):
        g.box('Terminal end',(x,-2.77,0),(.72,.36,.25),'navy',.11)
    _track(g,'Capacity request moving to the shared route',pts,'orange',.12,.77)
    g.label('HOUSEHOLDS',-6.15,-3.55,.27,'white')
    g.label('DEVELOPER',4.4,-3.55,.27,'white')
    g.label('Who faces the reserved cost?',-3.0,-2.27,.28,'ice')

def ramp(g):
    _bg(g)
    g.cam((2,-4,19),scale=16)
    _hdr(g,'HYPOTHETICAL COMMISSIONING','Racks arrive in waves')
    for i,x in enumerate((-4,-1.35,1.3,3.95)):
        y=-.15
        g.box('Rack chassis',(x,y,.02),(1.6,3,.54),'steel',.11)
        g.box('Empty rack cavity',(x,y,.32),(1.36,2.73,.14),'black',.025)
        for j in range(4):
            q=(x,y-.97+j*.64,.46)
            tray=g.box('Tray seated into bay',(x,q[1],1.25),(1.16,.47,.23),'blue',.055)
            a=.10+i*.18+j*.025
            _in(g,tray,a,d=.06)
            g.move(tray,[(0,(x,q[1]-.45,1.55)),(a,(x,q[1]-.45,1.55)),(a+.11,q)])
            g.box('Fastener strip',(x,q[1]-.26,.38),(1.25,.04,.05),'steel',.02)
    marks=[(-5.15,-2.12,0),(-3.55,-2.12,0),(-3.55,-2.04,0),(-1.15,-2.04,0),(-1.15,-1.94,0),(1.4,-1.94,0),(1.4,-1.84,0),(4.9,-1.84,0)]
    g.line('Illustrative stepped commissioning timeline',marks,.035,'orange')
    _track(g,'Time pointer',marks,'orange',.14,.86,.12)
    g.label('Early months need a ramp, not an instant full minimum.',-6.2,-3.2,.29,'ice')

def contract(g):
    _bg(g)
    g.cam((2.8,-3.6,19),scale=16)
    _hdr(g,'AGREEMENT ANATOMY','Three different commitments')
    _p(g,'Contract timeline',(-5.4,-2.25,0),(5.6,-2.25,0),'ice',.055)
    # Physical weight on the connection socket.
    g.box('Connection socket',(-4.2,-.63,.02),(1.64,.8,.36),'steel')
    w=g.cyl('Deposit weight',(-4.2,.71,2),.59,.48,'copper')
    g.move(w,[(0,(-4.2,.71,2)),(.12,(-4.2,.71,2)),(.31,(-4.2,-.57,.52))])
    # Clamp holding a continuous reserve cord; not an interchangeable icon.
    _p(g,'Capacity cable',(-1.6,-.6,.27),(1.4,-.6,.27),'mint',.085)
    c=g.box('Reserve cable clamp',(0,-.55,1.45),(1.06,1.0,.33),'blue',.11)
    g.move(c,[(0,(0,-.55,1.45)),(.34,(0,-.55,1.45)),(.51,(0,-.55,.4))])
    # Exit unlatches a hinge while the copper obligation remains on its plate.
    g.box('Exit socket',(4.2,-.63,.03),(1.65,.80,.36),'steel')
    g.cyl('Exit residual weight',(4.2,-.72,.44),.36,.40,'copper')
    latch=g.box('Hinge at exit',(4.22,-.43,.67),(1.55,.17,.22),'blue')
    g.rotate(latch,[(0,(0,0,0)),(.63,(0,0,0)),(.79,(0,0,1.12))])
    for x,name in ((-4.2,'DEPOSIT'),(0,'CONTRACT TERM'),(4.2,'POSSIBLE EXIT PAYMENT')):
        _p(g,'Date on agreement',(x,-2.16,.03),(x,-1.72,.03),'orange',.028)
        g.label(name,x-.98,-2.86,.26,'white')
    g.label('Start of work                     Capacity held                      If a project leaves',-5.8,-3.44,.24,'ice')

def virginia(g):
    _bg(g)
    _hdr(g,'VIRGINIA  /  DOMINION ENERGY VIRGINIA','Two minimums, not one')
    _page(g,'Virginia SCC order summary',y=-.61)
    g.txt('SCC   /   GS-5',(-4.25,1.4,.51),.45,'navy')
    g.txt('Scheduled January 2027',(-4.25,.85,.51),.28,'navy')
    for row,n,col in ((0,85,'blue'),(1,60,'copper')):
        y=-.08-row*1.10
        label=('Transmission + distribution' if row==0 else 'Generation')
        g.txt(label,(-4.23,y+.23,.49),.29,'navy')
        _p(g,'Equal demand-scale rail',(-4.19,y-.16,.44),(2.3,y-.16,.44),'grey',.025)
        q=-4.19+(2.3+4.19)*n/100
        _in(g,_p(g,'Minimum demand line',(-4.19,y-.16,.52),(q,y-.16,.52),col,.076),.35+.24*row)
        _shown(g,str(n)+'%',(2.89,y+.19,.63),.53,'navy',.35+.24*row)
    g.label('EDITORIAL SUMMARY  /  CONTRACTED DEMAND  /  COVERED CUSTOMERS',-7.12,-3.97,.2,'ice')

def delivery(g):
    g.footage()
    _outside(g,'POWER DELIVERY  /  ILLUSTRATIVE LOCATION','Three different parts of the trip')
    a=(-5.6,-1.80,.05); b=(-1.5,-1.80,.05); c=(1.15,-2.16,.05); d=(5.65,-2.16,.05)
    g.line('Generation to local connection',[a,b,c,d],.068,'ice')
    for i,(p,title) in enumerate(((a,'GENERATION'),(b,'TRANSMISSION'),(d,'DISTRIBUTION'))):
        n=g.cyl('Route stage',p,.19,.16,'navy')
        _in(g,n,.12+.17*i)
        g.label(title,p[0]-.67,-3.02,.24,'white')
    _track(g,'Route focus, not actual power flow',[a,b,c,d],'orange',.23,.81)
    g.label('Example location, not the projects in the order',-7.12,-4,.20,'ice')

def bottleneck(g):
    _bg(g)
    g.cam((2,-3.2,19),scale=16)
    _hdr(g,'SCHEMATIC  /  LOCAL BOTTLENECK','Power may be available farther away')
    for sign in (-1,1):
        p=[(-5.65,sign*1.14-.75,.22),(-1.28,sign*1.14-.75,.22),(0.85,sign*.40-.75,.22),(5.5,sign*.40-.75,.22)]
        g.line('Channel wall, schematic',p,.16,'steel')
    for i,y in enumerate((-1.37,-.75,-.13)):
        p=[(-5.1,y,.23),(-1.7,y,.23)]
        if i==1:p +=[(.95,-.75,.23),(4.9,-.75,.23)]
        else:p +=[(-.31,y*.50-.32,.23)]
        _track(g,'Capacity request'+str(i),p,'mint' if i==1 else 'orange',.16+i*.06,.48+i*.13,.32)
    _shown(g,'Space for the center route only',(-1.9,-2.05,.17),.37,'ice',.58)
    g.label('Requests are constrained; energy is not shown vanishing.',-5.8,-3.42,.25,'ice')

def watchdog(g):
    _bg(g)
    _hdr(g,'VIRGINIA  /  JLARC','Two findings, different time frames')
    _page(g,'JLARC editorial summary',y=-.57)
    tab=_tab(g,4.95,.43,'orange')
    g.move(tab,[(0,(4.95,.43,.9)),(.42,(4.95,.43,.9)),(.63,(4.95,-1.42,.9))])
    g.txt('DATA CENTERS IN VIRGINIA',(-4.15,1.36,.51),.38,'navy')
    g.txt('Existing rates reviewed',(-4.15,.66,.54),.31,'navy')
    _shown(g,'Paying allocated costs of service',(-4.15,.06,.52),.41,'navy',.22)
    _p(g,'Editorial section divide',(-4.14,-.43,.43),(4.21,-.43,.43),'grey',.022)
    _shown(g,'Future demand growth',(-4.15,-1.04,.52),.30,'navy',.56)
    _shown(g,'Likely higher costs for other customers',(-4.15,-1.69,.55),.37,'navy',.67)
    g.label('SOURCE: VIRGINIA JLARC  /  EDITORIAL SUMMARY',-7.12,-3.98,.20,'ice')

def tax(g):
    _bg(g)
    g.cam((2,-3,19),scale=16)
    _hdr(g,'LOCAL FISCAL IMPACT  /  SCHEMATIC','Local tax money stops at the county')
    g.box('County footprint',(-2.44,-.58,.03),(5.75,3.55,.14),'blue',.13)
    for x,y in ((-4.3,.12),(-3.3,.14),(-4.21,-1.02),(-2.40,-1.14)):
        g.box('County structure',(x,y,.23),(.67,.54,.42),'steel')
    g.box('Site footprint',(-1.17,.54,.26),(1.2,.72,.48),'navy')
    g.line('Grid serving other places',[(-4.65,.91,.44),(-1.25,.91,.44),(2.0,.38,.44),(5.45,.38,.44)],.055,'mint')
    for x,y in ((3.1,-.60),(4.5,-.88),(5.36,-.43)):
        g.box('Structure outside county',(x,y,.23),(.74,.59,.39),'steel')
    ticket=g.box('Local tax receipt',(-1.25,.54,.85),(1.06,.51,.10),'paper',.065)
    g.move(ticket,[(0,(-1.25,.54,.85)),(.23,(-1.25,.54,.85)),(.48,(-2.7,-1.47,.85))])
    g.label('LOCAL TAX',-4.0,-2.67,.27,'white')
    g.label('GRID CONTINUES',2.24,-2.67,.27,'mint')
    g.label('Different receipts, different geographies',-5.7,-3.48,.24,'ice')

def construction(g):
    g.footage()
    _outside(g,'ILLUSTRATIVE FOOTAGE','Building it and operating it are different jobs')
    g.line('Time divider',[(-6.0,-2.95,.10),(0,-2.95,.10),(5.9,-2.95,.10)],.036,'ice')
    for x,title,col in ((-5.7,'BUILD PHASE','orange'),(1.37,'OPERATING PHASE','mint')):
        obj=g.cyl('Time distinction',(x,-2.95,.22),.14,.12,col)
        _in(g,obj,.08 if col=='orange' else .58)
        g.label(title,x,-3.42,.26,col)
    g.label('No headcount implied for this site',-7.12,-4.0,.18,'ice')

def boundaries(g):
    _bg(g)
    _hdr(g,'ILLUSTRATIVE MAP  /  NOT REAL BOUNDARIES','Tax borders and utility footprints differ')
    g.box('Map base',(0,-.55,.02),(11,4.74,.19),'black',.13)
    g.line('Same road across both areas',[(-5.20,-1.2,.22),(-3.16,-.16,.22),(-.58,-.43,.22),(2.38,-.50,.22),(5.08,.54,.22)],.086,'grey')
    p=[(-4.54,.46,.25),(-3.26,1.37,.25),(-.18,1.24,.25),(.22,.45,.25),(-.77,-1.74,.25),(-3.94,-1.67,.25),(-4.54,.46,.25)]
    q=[(-1.89,1.62,.29),(2.04,1.30,.29),(4.73,.14,.29),(4.63,-1.54,.29),(1.97,-2.15,.29),(-2.31,-1.36,.29),(-3.31,-.23,.29),(-1.89,1.62,.29)]
    for name,color,pts,delay in (('Tax district','orange',p,.13),('Utility territory','mint',q,.43)):
        for i in range(len(pts)-1):
            _in(g,_p(g,name,pts[i],pts[i+1],color,.041),delay+i*.029)
    g.cyl('Site by the same road',(-1.32,-.35,.30),.22,.14,'white')
    g.label('COUNTY TAX BORDER',-4.9,-3.39,.24,'orange')
    g.label('UTILITY SERVICE AREA',1.52,-3.39,.24,'mint')

def sequence(g):
    g.footage()
    _outside(g,'WHO OWES WHAT?  /  ILLUSTRATIVE LOCATION','The commitment can come before the building')
    y=-2.51
    _p(g,'Continuous cable to timeline',(-7.0,y,0),(6.0,y,0),'ice',.040)
    for i,(x,name) in enumerate(((-5.8,'POWER REQUEST'),(-2.2,'GRID DECISIONS'),(1.25,'IF BUILT'),(5.15,'JOBS + TAXES'))):
        t=.11+.14*i
        v=g.cyl('Stage anchor',(x,y,.1),.115,.1,'orange' if i<2 else 'mint')
        _in(g,v,t)
        g.label(name,x-.51,-2.98,.23,'white')
    g.label('The agreement sets the downside before the ribbon-cutting.',-6.1,-3.77,.25,'ice')

def build(g, mode, start=0.0, end=1.0):
    if mode not in MODES: raise ValueError(f'Chapter two does not own {mode!r}')
    return globals()[mode](g)

def scene(g, mode, start=0.0, end=1.0):
    return build(g, mode, start, end)
