"""Final editorial replacements: large type, distinct materials and physical states."""
from math import pi
MODES={'ohio','ohio_order','virginia','watchdog','shared','auction','questions','floor'}
def build(g,m):
    def B(n,p,d,c,r=.07): return g.box(n,p,d,c,r)
    def L(n,p,c,r=.056): return g.line(n,p,r,c)
    def T(s,x,y,z=.48,c='white'): return g.label(s,x,y,z,c)
    def H(k,t): T(k,-7.03,3.8,.33,'mint');T(t,-7.03,3.12,.70)
    def slide(o,a,b,t0=.14,t1=.34): g.move(o,[(0,a),(t0,a),(t1,b),(1,b)]);return o
    def reveal(o,a,b):
        g.scale(o,[(0,(.001,.001,.001)),(a,(.001,.001,.001)),(b,(1,1,1))]);return o
    g.cam((0,-2.35,20),(0,0,.4),16)
    g.bg('navy')
    if m=='ohio':
        g.cam((.8,-6.2,20),(0,0,.35),15.6)
        H('OHIO  /  JULY 2025','Pay to hold the capacity')
        # Gap in a line physically closes around a future connection, then locks.
        for x in (-5.25,4.92):
            B('Isolator base',(x,.21,0),(2.18,2.1,.37),'steel',.16)
            for yy in (-.35,.77):
                g.cyl('Porcelain bushing',(x,yy,.5),.26,.51,'ice')
        p=[(-5.3,.22,.77),(-3.1,.22,.77),(-1.6,.22,.77),(1.6,.22,.77),(3.1,.22,.77),(4.9,.22,.77)]
        L('Service lead left',p[:3],'steel',.11);L('Service lead right',p[3:],'steel',.11)
        o=B('Reservation bridge',(0,2.25,1.07),(3.47,.56,.58),'orange',.13)
        slide(o,(0,2.25,1.07),(0,.22,.77),.18,.52)
        T('PUCO DOCKET 24-0508-EL-ATA',-7,-3.65,.34,'ice')
        T('The infrastructure is booked even if the power goes unused.',-7,-2.9,.45)
    elif m=='ohio_order':
        H('OHIO POWER TARIFF  /  SHEET 223-4','Build the minimum')
        T('AFTER RAMP   •   ABOVE 75 MW',-7,1.98,.42,'ice')
        for x,w,c in ((-3.65,4.35,'blue'),(2.84,4.0,'copper')):
            B('Machined formula block',(x,-.32,.32),(w,2.0,.38),c,.18)
            for yy in (-1.12,.47):
                for dx in (-w/2+.24,w/2-.24):
                    g.cyl('Retaining pin',(x+dx,yy,.53),.08,.23,'steel')
        base=g.txt('57.5 MW',(-3.65,-.34,.62),.77,'white',align='CENTER')
        extra=g.txt('ABOVE 75 MW',(2.84,-.34,.61),.55,'white',align='CENTER')
        reveal(base,.26,.33);reveal(extra,.40,.48)
        plus=g.txt('+',(-.40,-.31,.82),.91,'orange',align='CENTER');reveal(plus,.35,.41)
        limit=B('Cap bar',(-1.35,-1.92,.17),(9.0,.27,.25),'orange')
        slide(limit,(-1.35,-3.2,.17),(-1.35,-1.92,.17),.59,.77)
        T('Formula capped at 85% of contracted capacity',-7,-2.74,.56)
        T('PARAPHRASED, NOT A QUOTE',-7,-3.64,.35,'ice')
    elif m=='virginia':
        H('VIRGINIA  /  DOMINION ENERGY VIRGINIA','Two minimums, not one')
        T('GS-5   •   SCHEDULED JANUARY 2027',-7,2.15,.42,'ice')
        for i,(p,c,n) in enumerate(((.86,'orange',85),(-.98,'mint',60))):
            B('Separate brass-backed meter',(.86,p,.02),(10.7,1.10,.28),'steel',.18)
            B('Recessed black channel',(.86,p,.18),(9.91,.37,.11),'black',.04)
            x=-4.05+9.75*n/100
            a=.21+i*.25
            pin=B('Contracted demand stop',(-4.05,p,.35),(.29,.83,.44),c)
            slide(pin,(-4.05,p,.35),(x,p,.35),a,a+.21)
            out=g.txt(str(n)+'%',(6.39,p,.44),.86,c,align='CENTER')
            reveal(out,a+.11,a+.21)
        T('Transmission + distribution',-4.1,1.47,.48)
        T('Generation',-4.1,-.38,.48)
        T('Minimums are shares of contracted demand for covered customers.',-7,-3.28,.45)
    elif m=='watchdog':
        H('VIRGINIA  /  JLARC','What changes when demand grows?')
        T('RATES REVIEWED',-6.82,1.79,.52,'mint')
        T('FUTURE DEMAND',1.22,1.79,.52,'orange')
        for x in (-3.82,3.85):
            L('One timeline conductor',[(x-2.67,.04,.12),(x+2.67,.04,.12)],'steel',.10)
            B('Standing rate base',(x,.04,.11),(4.29,1.62,.25),'cobalt',.18)
        for i in range(3):
            x=-4.66+i*.85
            g.cyl('Allocated cost layer',(x,.03,.43),.30,.42,'mint')
        for i in range(4):
            x=2.58+i*.79;z=.42+i*.12
            layer=g.cyl('Additional cost pressure plate',(x,.03,z+.8),.30,.46+i*.19,'orange')
            slide(layer,(x,.03,z+.8),(x,.03,z),.40+i*.07,.57+i*.07)
        T('Paid their allocated costs',-6.83,-1.86,.52)
        T('Likely higher costs',1.23,-1.86,.52)
        T('under the rates reviewed',-6.83,-2.57,.41,'ice')
        T('for other customers',1.23,-2.57,.41,'ice')
        T('EDITORIAL SUMMARY  /  NOT A QUOTE',-7.03,-3.67,.33,'ice')
    elif m=='shared':
        H('SHARED EQUIPMENT  /  SCHEMATIC','Can a new customer share the cost?')
        for i,y in enumerate((-.98,.42)):
            B('Existing customer cabinet',(-4.55,y,.39),(1.47,.93,.91),'steel',.13)
            L('Existing service lead',[(-3.85,y,.38),(-1.20,y,.38),(-.19,.02,.38)],'ice')
        B('Common terminal',(.18,.02,.41),(1.17,1.10,1.06),'blue',.13)
        B('Unoccupied receptacle',(2.08,.02,.36),(1.94,.98,.30),'navy',.16)
        B('New industrial cabinet',(5.43,.02,.46),(2.19,1.75,1.22),'cobalt',.13)
        L('New service lead',[(3.30,.02,.40),(4.45,.02,.40)],'steel',.10)
        cable=B('Moving service plug',(3.14,.02,.41),(1.54,.50,.53),'mint',.12)
        slide(cable,(3.14,.02,.41),(2.08,.02,.41),.38,.58)
        T('Existing customers',-5.8,-2.31,.50)
        T('New load',4.25,-2.31,.50)
        T('Only if the contract and available capacity make it possible.',-7,-3.51,.44,'ice')
    elif m=='auction':
        H('PJM FORECAST  /  SCHEMATIC','More load was part of the forecast')
        g.cyl('Fulcrum',(0,-.17,.12),.51,.28,'steel')
        beam=B('Comparison balance beam',(0,-.11,.45),(9.3,.38,.48),'steel',.1)
        g.rotate(beam,[(0,(0,0,0)),(.37,(0,0,0)),(.75,(0,-.14,0)),(1,(0,-.14,0))])
        for i,y in enumerate((-.69,.00,.69)):
            B('Available resource cylinder deck',(-3.18,y,.62),(1.47,.53,.44),'blue')
            if i<2: B('Expected load deck',(3.17,y,.76),(1.47,.53,.48),'ice')
            surge=B('Incremental demand load',(3.17,y,2.4),(1.22,.47,.35),'orange')
            slide(surge,(3.17,y,2.4),(3.17,y,.96),.25+i*.12,.43+i*.12)
        T('Available resources',-6.5,-2.3,.55)
        T('Forecast demand',1.9,-2.3,.55)
        T('A factor in the auction. Not proof of a single cause.',-7,-3.55,.47,'ice')
    elif m=='questions':
        H('THE CONTRACT TEST','Ask for the actual agreement')
        for i,(line,y) in enumerate((('How much power?',1.47),('What has to be built?',.09),('Who pays if it changes?',-1.26))):
            p=(3.91,y,.18)
            B('Stamped filing rail',p,(6.7,.93,.26),'steel',.12)
            c='orange' if i==2 else 'mint'
            pin=g.cyl('Sequential document tab',(6.33,y,.45),.23,.27,c)
            slide(pin,(6.33,y,1.5),(6.33,y,.45),.26+i*.15,.38+i*.15)
            s=g.txt(line,(-6.47,y,.32),.58,'white')
            reveal(s,.20+i*.15,.26+i*.15)
        T('The answers are in the terms, not the announcement.',-7,-3.50,.46,'ice')
    elif m=='floor':
        # Reuse the already verified Ohio rail and add only one high-contrast outcome.
        import part2_art
        part2_art.floor(g)
        n=g.txt('32.5 MW gap',(1.67,-2.38,.24),.46,'ice',align='CENTER')
        reveal(n,.618,.655)
