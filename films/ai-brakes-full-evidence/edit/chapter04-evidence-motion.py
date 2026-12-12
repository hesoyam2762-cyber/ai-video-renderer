"""Specific policy, law and viewer beats. Evidence assets are exact, not retyped facsimiles."""
from pathlib import Path
import math
import bpy

def build(source_root, style):
    A=Path(source_root)
    G,Q,T,L=map(style.get,('group','quad','type','rule'))
    scenes=[]
    def stage(n,title=None,kicker=None):
        g=G(n);scenes.append(g)
        Q('Matte navy/Ink falloff',16.65,9.5,0,0,-.8,style['base'],g)
        if kicker:T(kicker,-7.11,3.54,.257,'edge',g)
        if title:T(title,-7.15,2.50,.66,'white',g,f='s')
        return g
    def photo(name,w,h,x,y,g,z=.5):
        fn=A/name
        if not fn.is_file():raise FileNotFoundError(fn)
        im=bpy.data.images.load(str(fn),check_existing=True)
        m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;nd=nt.nodes;nd.clear()
        e=nd.new('ShaderNodeEmission');tex=nd.new('ShaderNodeTexImage');tex.image=im
        o=nd.new('ShaderNodeOutputMaterial')
        nt.links.new(tex.outputs['Color'],e.inputs[0]);nt.links.new(e.outputs[0],o.inputs[0])
        asp=im.size[0]/im.size[1];width=min(w,asp*h)
        return Q(name,width,width/asp,x,y,z,m,g)
    def mount(n,w,h,x,y,g,ang=0):
        p=G(n+' source mounted on paper',g);p.location=(x,y,.11);p.rotation_euler.z=ang
        for i in range(10,0,-1):Q('cast paper shadow',w+.032*i,h+.021*i,.018*i,-.023*i,-.014*i,'deep',p)
        Q('matte paper mount',w,h,0,0,0,'paper',p)
        photo(n,w-.39,h-.34,0,0,p,.13);return p
    def vis(o,on):
        o.hide_render=not on
        for c in o.children:vis(c,on)
    def ease(p):v=max(0,min(1,p));return v*v*(3-2*v)

    # Real policy chronology with a quiet still background and an in-plane document slide.
    pause=stage('Separate policy statements','Some work paused. Not all work.','COMPANY ACCOUNTS / 2026')
    po=mount('source-openai-nov30.png',7.0,3.25,3.53,-.34,pause,.018)
    pa=mount('source-amodei-nov30.png',6.9,3.25,3.53,-.34,pause,-.032)
    a=T('OpenAI described a pause on\nits most capable models.',-7.12,.80,.43,'white',pause,f='m')
    b=T('Anthropic described holding\nback some frontier work.',-7.12,.80,.43,'white',pause,f='m')
    caveat=T('Separately reported actions. Not an agreement.',-7.08,-3.49,.33,'paper',pause,f='r')
    hold=L(-7.09,-1.37,-3.43,-1.37,pause,'amber',.027)

    # Named signers are shown on their actual list and otherwise on no invented signature.
    sign=stage('Genuine signers list','What the signers asked for','PACING THE FRONTIER / JULY 2026')
    so=mount('source-pacing-frontier.png',7.28,3.80,3.42,-.22,sign,-.03)
    people=T('Dario Amodei\nJakub Pachocki',-7.06,1.14,.58,'white',sign,f='s')
    people_c=T('Signed as people, not as companies.',-7.06,-2.61,.33,'paper',sign,f='r')
    words=T('Build tools to slow development\nif that becomes necessary.',-7.06,1.10,.44,'white',sign,f='m')
    words_c=T('A request to prepare, not a binding rule.',-7.05,-2.58,.33,'paper',sign,f='r')
    seam=L(-7.08,-.41,-4.96,-.41,sign,'amber',.023)

    essay=stage('The dated essay heading','A proposal, not a law','SEPTEMBER 12, 2026 / DARIO AMODEI')
    eo=mount('source-amodei-sep12.png',8.04,3.51,2.98,.02,essay,.041)
    points=G('Independent response categories',essay)
    for i,txt in enumerate(('International cooperation','Outside evaluators','A slower frontier pace')):
        yy=1.05-i*.85
        L(-7.09,yy-.24,-2.01,yy-.24,points,'slate',.016)
        T(txt,-7.07,yy,.35,'white',points,f='m')
    T('An essay by a company’s CEO.',-7.08,-3.47,.31,'paper',essay,f='r')

    exitg=stage('Date and provenance of the resignation','A researcher’s warning','JACOB COXON / SEPTEMBER 2026')
    ex=mount('source-coxon-exact.png',12.22,3.32,0,-.17,exitg,.015)
    T('His assessment, not an observed future outcome.',-7.06,-3.50,.33,'paper',exitg,f='r')

    filing=stage('Federal caption / names / date','A federal class action','NORTHERN DISTRICT OF CALIFORNIA')
    fd=mount('source-federal-complaint-caption.png',8.51,4.35,3.33,-.02,filing,.052)
    fdate=T('September 18, 2026',-7.09,1,.47,'paper',filing,f='m')
    fedlist=T('Anthropic\nOpenAI\nGoogle\nSpaceXAI',-7.1,1.25,.48,'white',filing,f='s')
    T('Filing date. Allegations remain contested.',-7.08,-3.48,.32,'edge',filing,f='r')

    compare=stage('One decision versus a claimed agreement','The distinction at the heart of the case','FEDERAL COMPLAINT / NOT A FINDING')
    cp=mount('source-federal-complaint-caption.png',6.33,2.10,.03,1.04,compare,-.014)
    T('A company acts alone',-7.08,-.87,.49,'white',compare,f='s')
    T('Plaintiffs allege a deal',.76,-.87,.49,'white',compare,f='s')
    T('Individual decision',-7.08,-1.70,.30,'paper',compare,f='r')
    T('Contested claim',.76,-1.70,.32,'paper',compare,f='r')
    ruler=L(0,.15,0,-2.27,compare,'edge',.017)
    emphasis=L(-7.04,-2.11,-4.23,-2.11,compare,'amber',.028)
    glow=T('Not a finding of collusion.',-7.08,-3.57,.32,'edge',compare,f='m')

    cal=stage('Separate state caption','A different case in state court','SAN FRANCISCO / NOVEMBER 12, 2026')
    ca=mount('source-state-complaint-caption.png',8.23,4.14,3.14,-.43,cal,-.041)
    T('Four nonprofits',-7.12,1.13,.53,'white',cal,f='s')
    stated=T('Meta is also a defendant here.',-7.12,.36,.33,'paper',cal,f='r')
    stated2=T('California unfair competition claim',-7.09,-2.32,.32,'paper',cal,f='r')
    T('Published complaint copy. No ruling.',-7.07,-3.48,.31,'edge',cal)

    recap=stage('One narrative / two actual legal exhibits','Same industry. Different requests.','THE TWO CASES / QUICK RECAP')
    a1=mount('source-federal-complaint-caption.png',6.65,3.05,-3.55,.09,recap,.056)
    a2=mount('source-state-complaint-caption.png',6.65,3.05,3.55,.09,recap,-.048)
    T('FEDERAL',-7.06,-2.1,.30,'edge',recap)
    T('Alleges a deal to slow down',-7.06,-2.63,.37,'white',recap,f='s')
    T('STATE',.67,-2.1,.30,'edge',recap)
    T('Asks to stop more capable models',.67,-2.63,.35,'white',recap,f='s')
    T('Neither is a ruling.',-7.05,-3.59,.31,'paper',recap,f='m')

    # Editorial reasoning from two actual publications; no hardware or fictional chart.
    nov=stage('The two essays in order','Two plans appear on the same day','NOVEMBER 30, 2026 / TWO SEPARATE ESSAYS')
    a3=mount('source-amodei-nov30.png',6.57,3.38,-3.60,.07,nov,.023)
    a4=mount('source-openai-nov30.png',6.57,3.38,3.60,.07,nov,-.020)
    T('Amodei’s proposal',-7.12,-2.43,.34,'white',nov,f='m')
    T('Altman and Brockman’s essay',.68,-2.43,.34,'white',nov,f='m')
    nv=T('Each author proposes their own rules.',-7.10,-3.50,.32,'paper',nov,f='r')

    enforce=stage('Proposed limits are different from enforcement','Who would enforce it?','OPENAI ESSAY / NOVEMBER 30, 2026')
    en=mount('source-openai-nov30.png',8.00,3.76,3.08,-.18,enforce,.022)
    e1=T('Proposal for limits',-7.09,1.08,.46,'white',enforce,f='s')
    e2=T('An enforcement mechanism',-7.09,-.30,.42,'paper',enforce,f='m')
    L(-7.08,.71,-2.14,.71,enforce,'edge',.017)
    dash=[L(-7.08+i*.56,-.68,-6.84+i*.56,-.68,enforce,'slate',.018) for i in range(9)]
    e3=T('Not specified in the essay.',-7.09,-1.35,.35,'amber',enforce,f='m')
    T('This is a proposal, not an existing law.',-7.07,-3.48,.32,'edge',enforce)

    voice=stage('Audience arguments no fake comments','Which evidence would change your mind?','THE CHOICE / CALL FOR COMMENTS')
    fas=[('SLOW DOWN','Prove it is safe first.'),('KEEP MOVING','Who benefits if one side pauses?'),('MAKE IT RELIABLE','Start with the AI people already use.')]
    selected=[]
    for i,(label,note) in enumerate(fas):
        y=1.19-i*1.12
        T(label,-7.08,y,.41,'white',voice,f='s')
        T(note,-1.04,y,.35,'paper',voice,f='r')
        L(-7.09,y-.38,7.11,y-.38,voice,'slate',.015)
        selected.append(L(-7.20,y-.23,-7.20,y+.31,voice,'amber',.023))
    T('It’s not a poll. Give the strongest argument.',-7.07,-3.49,.31,'edge',voice)

    shots={
      '31_pause_beat':pause,'32_openai_pause':pause,'33_other_lab':pause,'74_pauses_limited':pause,
      '39_named_signers':sign,'40_what_they_ask':sign,
      '43_amodei_essay':essay,'44_essay_ask':essay,'49_coxon_resigns':exitg,
      '52_federal_reentry':filing,'53_federal_filing':filing,'54_defendants':filing,
      '59_individual_choice':compare,'60_group_allegation':compare,'62_two_explanations':compare,
      '67_new_state_case':cal,'68_nonprofit_source':cal,'71_ca_allegation':cal,'72_dual_recap':recap,'110_recap_turn':recap,
      '87_nov30_pair':nov,'96_openai_nov30':nov,
      '97_guard_slope':enforce,'98_claimed_tradeoff':enforce,'99_enforcement_gap':enforce,
      '111_call_open':voice,'112_team_brakes':voice,'113_team_gas':voice,'114_team_reliability':voice,'115_audience_question':voice,
    }
    def choose(key,p):
        p=max(0,min(1,p));q=ease(p);s=shots.get(key)
        for g in scenes:vis(g,g is s)
        if s is pause:
            other=key=='33_other_lab'
            for x in (a,po):vis(x,not other)
            for x in (b,pa):vis(x,other)
            hold.scale.x=.08+.92*ease(p*1.6);(pa if other else po).location.y=-.34-.18*(1-q)
        if s is sign:
            for x in (people,people_c):vis(x,key=='39_named_signers')
            for x in (words,words_c):vis(x,key=='40_what_they_ask')
            so.location.y=-.22+.22*(1-ease(p*1.6))
        if s is essay:vis(points,key=='44_essay_ask');eo.location.x=2.98+.30*(1-ease(p*1.6))
        if s is exitg:ex.location.y=-.17-.26*(1-ease(p*1.6))
        if s is filing:
            vis(fdate,key!='54_defendants');vis(fedlist,key=='54_defendants')
            fd.location.y=-.02-.39*(1-ease(p*1.65))
        if s is compare:
            emphasis.location.x=-5.63 if key=='59_individual_choice' else 2.19
            emphasis.scale.x=.06+.94*ease(p*1.8);cp.rotation_euler.z=-.014
        if s is cal:
            vis(stated,key!='67_new_state_case');vis(stated2,key=='71_ca_allegation')
            ca.location.x=3.14+.24*(1-ease(p*1.55))
        if s is recap:
            a1.location.x=-3.55-.31*(1-q);a2.location.x=3.55+.31*(1-q)
        if s is nov:
            vis(a3,key=='87_nov30_pair')
            a4.location.x=3.60 if key=='87_nov30_pair' else 3.60-.52*ease(p*1.4)
        if s is enforce:
            for x in (*dash,e2,e3):vis(x,key=='99_enforcement_gap')
            en.location.y=-.18+.14*(1-ease(p*1.64))
        if s is voice:
            ii={'112_team_brakes':0,'113_team_gas':1,'114_team_reliability':2}.get(key)
            for j,o in enumerate(selected):vis(o,j==ii)
        return s is not None
    return choose
