"""Last tailored editorial sequences. Evidence is verified or visibly marked as illustration."""
from pathlib import Path
import math
import bpy

def build(source_root, style):
    A=Path(source_root)
    G,Q,T,L=map(style.get,('group','quad','type','rule'))
    scenes=[]
    def stage(n,title,kicker):
        g=G(n);scenes.append(g)
        Q('print navy falloff',16.65,9.5,0,0,-.8,style['base'],g)
        T(kicker,-7.10,3.54,.25,'edge',g);T(title,-7.14,2.38,.66,'white',g,f='s')
        return g
    def photo(name,w,h,x,y,g,z=.41):
        p=A/name
        if not p.is_file():raise FileNotFoundError(p)
        src=bpy.data.images.load(str(p),check_existing=True);ratio=src.size[0]/src.size[1]
        m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;nd=nt.nodes;nd.clear()
        e=nd.new('ShaderNodeEmission');tex=nd.new('ShaderNodeTexImage');tex.image=src
        out=nd.new('ShaderNodeOutputMaterial')
        nt.links.new(tex.outputs['Color'],e.inputs[0]);nt.links.new(e.outputs[0],out.inputs[0])
        ww=min(w,h*ratio)
        return Q(name,ww,ww/ratio,x,y,z,m,g)
    def evidence(g,n,x=3.12,y=-.12,w=8.15,h=3.52):
        pg=G(n,g);pg.location=(x,y,.24)
        for i in range(8,0,-1):Q('paper shadow',w+.025*i,h+.021*i,.02*i,-.023*i,-.015*i,'deep',pg)
        Q('neutral paper backing',w,h,0,0,0,'paper',pg)
        photo(n,w-.39,h-.37,0,0,pg,.18)
        return pg
    def vis(o,on):
        o.hide_render=not on
        for c in o.children:vis(c,on)
    def ease(p):u=max(0,min(1,p));return u*u*(3-2*u)

    pedal=stage('Editorial metaphor, no incident staging','A brake someone has to design','ILLUSTRATION / AN ANALOGY')
    shape=G('the simple pedal lever',pedal);shape.location=(3.07,-.41,.2)
    Q('matte illustrative pedal',2.30,1.31,0,1.18,.37,'paper',shape)
    Q('stem grounded under foot plate',.30,2.31,0,.03,.22,'edge',shape)
    for i in range(5):L(-.88+.43*i,.81,-.88+.43*i,1.52,shape,'slate',.028,1.0)
    L(-7.09,.47,-2.61,.47,pedal,'amber',.027)
    T('Preparing to stop is not stopping now.',-7.10,-.44,.37,'paper',pedal,f='r')
    T('A metaphor, not actual vehicle telemetry.',-7.09,-3.47,.31,'edge',pedal)

    subs=stage('Plain paper claim, no invented receipt','What subscribers say they lost','FEDERAL PLAINTIFFS’ ALLEGATION')
    ep=evidence(subs,'source-federal-complaint-caption.png')
    T('Paid subscriptions',-7.08,.82,.46,'white',subs,f='s')
    T('They allege reduced value.',-7.08,-.05,.35,'paper',subs,f='r')
    T('No damages finding.',-7.08,-3.40,.32,'edge',subs)
    sl=L(-7.08,.53,-4.58,.53,subs,'amber',.024)

    us=stage('Government location context / no invented meeting','Could the companies slow down together?','WASHINGTON / ASKED IN REPORTING')
    cp=photo('source-capitol-exterior.jpg',8.0,5.3,3.23,-.52,us)
    T('Safety framework',-7.08,.89,.45,'white',us,f='s')
    T('Antitrust limits',-7.08,-.68,.45,'paper',us,f='m')
    T('U.S. Capitol / location photograph',-.05,-3.45,.29,'edge',us)
    up=L(-7.06,.59,-4.09,.59,us,'amber',.024)

    hearing=stage('Named senator, attributed official portrait','One senator’s opposition','U.S. SENATE / SEPTEMBER 2026')
    # Production may use a checked official hearing extract instead, never an unrelated reenactment.
    hs=photo('source-hawley-official.jpg',7.9,5.83,3.32,-.35,hearing)
    T('Sen. Josh Hawley',-7.07,.75,.49,'white',hearing,f='s')
    T('Opposed an exemption.',-7.07,-.10,.36,'paper',hearing,f='r')
    T('Archive portrait, not footage of the hearing.',-7.08,-3.47,.31,'edge',hearing)
    hh=T('Not a vote by Congress.',-7.08,-1.15,.42,'amber',hearing,f='m')

    turn=stage('Two different pace measurements','Pause in one place. Progress elsewhere.','A MODEL’S BENCHMARK RATE IS NOT COMPANY ACTIVITY')
    l1=L(-6.95,.62,6.83,.62,turn,'edge',.017); l2=L(-6.95,-.91,6.83,-.91,turn,'slate',.017)
    T('Some work paused',-7.08,1.04,.40,'white',turn,f='m')
    T('Other work continued',-7.08,-.53,.40,'white',turn,f='m')
    p1=Q('hold bracket for the limited pause',2.28,.092,-3.98,.62,.65,'edge',turn)
    p2=Q('advance highlight on separate lane',1.73,.087,-4.80,-.91,.65,'amber',turn)
    T('Illustrative comparison. These lines are not data.',-7.07,-3.52,.31,'paper',turn,f='r')

    metr=stage('Exact METR technical report excerpt','How the pace was estimated','METR / INDEPENDENT ASSESSMENT')
    mp=evidence(metr,'source-metr-people.png')
    T('Selected benchmark tasks',-7.08,.91,.44,'white',metr,f='s')
    T('A rate estimate, with uncertainty.',-7.08,.18,.34,'paper',metr,f='r')
    T('Do not generalize to all products or tasks.',-7.08,-3.42,.32,'edge',metr)

    alternative=stage('Opinion source and condition','A different reading of the incident','MIT TECHNOLOGY REVIEW / COMMENTARY')
    alt=evidence(alternative,'source-mittr-doomer.png')
    aa=T('Weak safeguards, not proof\nof an uncontrollable model.',-7.08,.89,.40,'white',alternative,f='m')
    bb=T('If the problem is how\nsystems were trained…',-7.08,.89,.40,'white',alternative,f='m')
    T('An interpretation, not a reconstruction.',-7.08,-3.46,.33,'edge',alternative)
    asub=L(-7.06,-.30,-3.57,-.30,alternative,'amber',.024)

    geo=stage('Accurate outlines from Natural Earth','A second pressure: competition','GEOGRAPHIC CONTEXT ONLY')
    mp2=photo('source-world-natural-earth.png',15,6.43,0,-.35,geo,.39)
    T('UNITED STATES',-6.92,-3.15,.32,'white',geo)
    T('CHINA',6.91,-3.15,.32,'white',geo,align='RIGHT')
    T('Public-domain cartography: Natural Earth.',0,-3.76,.242,'edge',geo,align='CENTER')

    nov=stage('Change to safety staffing, attributed only','More technical staff on safety','DARIO AMODEI / NOVEMBER 30, 2026')
    np=evidence(nov,'source-amodei-nov30.png')
    T('Dozens had already moved.',-7.09,.68,.43,'white',nov,f='m')
    nn=T('100+ more were being moved.',-7.09,-.28,.43,'paper',nov,f='m')
    T('Company account, not independently audited.',-7.08,-3.43,.30,'edge',nov)

    critic=stage('Two separate forms of public criticism','Even supporters of a pause disagree','REACTIONS TO THE NOVEMBER PROPOSAL')
    cx=evidence(critic,'source-amodei-nov30.png',.01,.92,6.78,2.20)
    T('Pace',-7.06,-.88,.49,'white',critic,f='s')
    T('Who decides?',.75,-.88,.49,'white',critic,f='s')
    T('Some advocates wanted a longer pause.',-7.06,-1.58,.33,'paper',critic,f='r')
    T('Some asked for greater public oversight.',.75,-1.58,.33,'paper',critic,f='r')
    L(0,-.53,0,-2.40,critic,'slate',.016)
    co=T('These are critiques, not reported consensus.',-7.06,-3.48,.33,'edge',critic)

    human=stage('Scope, people and accountability','Who gets to decide?','THE QUESTION THE EVIDENCE DOES NOT SETTLE')
    pA=evidence(human,'source-federal-complaint-caption.png',-4.92,-.39,4.52,2.91)
    pB=evidence(human,'source-state-complaint-caption.png',4.92,-.39,4.52,2.91)
    t=T('People',0,.17,.81,'white',human,f='s',align='CENTER')
    T('Not a claim about anyone’s motives.',0,-3.52,.31,'paper',human,align='CENTER')
    s=L(-.83,-.10,.83,-.10,human,'amber',.026)

    closingq=stage('Editorial prompt, no fake platform UI','What evidence would change your mind?','YOUR TURN')
    L(-7.08,.54,7.10,.54,closingq,'slate',.019)
    T('An independent test?',-7.08,.94,.46,'white',closingq,f='s')
    T('A reported incident?',-7.08,-.32,.46,'white',closingq,f='s')
    T('Something the companies haven’t shown?',-7.08,-1.53,.46,'white',closingq,f='s')
    ql=L(-7.05,-2.02,-4.53,-2.02,closingq,'amber',.023)

    shots={
      '42_brakes_metaphor':pedal,'61_subscription_claim':subs,'63_washington':us,'65_hearing':hearing,'66_scope_caveat':hearing,
      '73_skeptics':turn,'78_parallel_lanes':turn,'75_metr_method':metr,'79_alt_explanation':alternative,'80_conditional':alternative,
      '83_map_context':geo,'90_staff_claim':nov,'95_criticism':critic,'107_accountability':human,'109_interests':human,'116_cta_like':closingq,
    }
    def choose(key,p):
        p=max(0,min(1,p));e=ease(p);o=shots.get(key)
        for x in scenes:vis(x,x is o)
        if o is pedal:shape.rotation_euler.z=-.24*ease(p*1.14)
        if o is subs:sl.scale.x=max(.001,ease(p*1.8))
        if o is us:cp.location.y=-.52+.16*e;up.scale.x=max(.001,ease(p*1.8))
        if o is hearing:vis(hh,key=='66_scope_caveat')
        if o is turn:p2.location.x=-4.80+5.25*e if key=='78_parallel_lanes' else -4.80
        if o is metr:mp.location.y=-.12-.25*(1-ease(p*1.5))
        if o is alternative:
            vis(aa,key=='79_alt_explanation');vis(bb,key=='80_conditional');asub.scale.x=max(.001,ease(p*1.4))
        if o is nov:vis(nn,p>.38)
        if o is critic:cx.location.y=.92-.26*(1-ease(p*1.8))
        if o is human:
            pA.location.x=-4.92-.40*e;pB.location.x=4.92+.40*e;s.scale.x=max(.001,ease(p*1.5))
        if o is closingq:ql.scale.x=max(.001,ease(p*1.5))
        return o is not None
    return choose
