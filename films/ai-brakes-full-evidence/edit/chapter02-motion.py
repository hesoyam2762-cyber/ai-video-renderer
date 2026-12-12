"""Unique Blender compositions for the safety/policy and federal chapter.
Sources are passed as verified original crops. Absence of a crop is a hard render error.
"""
from pathlib import Path
import math
import bpy

def build(source_root, style, federal):
    A=Path(source_root)
    group,Q,T,L=map(style.get,('group','quad','type','rule'))
    layers=[]
    def stage(name):
        g=group(name);layers.append(g);Q(name+' background',16.65,9.5,0,0,-.8,style['base'],g);return g
    def initial(kicker, title, g):
        T(kicker,-7.10,3.54,.26,'edge',g)
        T(title,-7.15,2.52,.68,'white',g,f='s')
    def image(name,x,y,width,height,g):
        p=A/name
        if not p.is_file():raise FileNotFoundError(p)
        im=bpy.data.images.load(str(p),check_existing=True)
        m=bpy.data.materials.new(name);m.use_nodes=True
        nt=m.node_tree;nt.nodes.clear();em=nt.nodes.new('ShaderNodeEmission')
        tx=nt.nodes.new('ShaderNodeTexImage');tx.image=im
        out=nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(tx.outputs['Color'],em.inputs[0]);nt.links.new(em.outputs[0],out.inputs[0])
        xpx,ypx=im.size;assert xpx>0 and ypx>0
        w=min(width,height*xpx/ypx)
        return Q(name,w,w*ypx/xpx,x,y,.30,m,g)
    # Abstract dial, not a fictional live interface; timing is explicit conditional policy.
    g=stage('Ch2 / human deadline')
    initial('OPENAI  /  SEVERE ALERTS ONLY','The deadline is for people',g)
    T('Responders review the flag.',-7.09,1.10,.44,'white',g,f='r')
    T('If a false alarm cannot be ruled out,',-7.09,.43,.371,'paper',g,f='r')
    T('the relevant activity is paused.',-7.09,-.02,.37,'paper',g,f='r')
    T('Not a universal automatic shutdown.',-7.04,-3.47,.34,'white',g,f='m')
    guide=group('fixed dial',g); active=group('limited deadline highlight',g)
    x,y,r=4.03,-.43,2.09
    def ring(gr,material,w):
        bars=[]
        for i in range(42):
            a=math.radians(130+280*i/42);b=math.radians(130+280*(i+1)/42)
            bars.append(L(x+r*math.cos(a),y+r*math.sin(a),x+r*math.cos(b),y+r*math.sin(b),gr,material,w,1.2))
        return bars
    ring(guide,'slate',.030); bars=ring(active,'amber',.036)
    T('30',x,y-.03,1.42,'white',g,f='s',align='CENTER')
    T('MINUTES',x,y-.55,.30,'edge',g,f='m',align='CENTER')

    # Live source is the anchored object; labels stay editorial and are never folded into the source pixels.
    letter=stage('Ch2 / employee letter')
    initial('JULY 2026  /  PUBLIC STATEMENT','A request to prepare',letter)
    letter_main=image('source-pacing-frontier.png',-2.85,.54,8.35,2.35,letter)
    badge=group('statement scope text',letter)
    T('1,000+',3.19,.67,.95,'white',badge,f='s')
    T('employee signers',3.24,.15,.37,'paper',badge,f='r')
    T('Not a commitment to slow down now.',-7.10,-3.06,.40,'white',letter,f='s')
    L(-7.12,-2.61,-4.58,-2.61,letter,'amber',.021)

    editions=stage('Ch2 / illustrated research editions')
    initial('ILLUSTRATION  /  NOT AN ESTABLISHED CAPABILITY','Who can check the next edition?',editions)
    books=[]
    for i in range(3):
        q=group('Matte volume '+str(i+1),editions)
        ox=-4.95+i*4.85
        q.location=(ox,-.40,0);q.rotation_euler.z=(-.025,.045,-.045)[i]
        for j in range(8,0,-1): Q('contact shadow',3.74+.03*j,2.71+.035*j,.025*j,-.015*j,-.004*j,'deep',q)
        Q('matte cover',3.72,2.73,0,0,.1,'paper',q)
        Q('book linen spine',.25,2.73,-1.73,0,.13,'slate',q)
        for k in range(6):L(-1.42,-.77-.055*k,1.58,-.77-.055*k,q,'slate',.010,.22)
        T('EDITION '+str(i+1),-1.42,.61,.32,'ink',q,f='m')
        T(['Human-directed','Assisted research','Hypothetical next step'][i],-1.41,.03,.24,'ink',q,f='s')
        books.append(q)
    T('A scenario under debate, not a demonstrated loop.',-7.08,-3.58,.33,'white',editions,f='r')
    claim=stage('Ch3 / prove an agreement is a different question')
    initial('FEDERAL COMPLAINT  /  ALLEGATION','What the plaintiffs have to show',claim)
    claim_doc=image('source-federal-complaint-caption.png',3.43,-.23,7.88,4.12,claim)
    T('An agreement',-7.14,.72,.56,'white',claim,f='s')
    T('Not one company’s individual choice.',-7.12,.06,.36,'paper',claim,f='r')
    T('Not a finding or a conviction.',-7.12,-2.79,.34,'white',claim,f='m')
    underline=L(-7.11,.48,-4.01,.48,claim,'amber',.024)

    def toggle(o,on):
        o.hide_render=not on
        for c in o.children:toggle(c,on)
    def ease(p):return max(0,min(1,p))**2*(3-2*max(0,min(1,p)))
    def choose(key,p):
        p=max(0,min(1,p))
        is_docket=key=='54_december_motions'
        federal(is_docket,p)
        scene={
            '34_alert_scope':g,'35_30m':g,'36_people_decide':g,
            '37_statement':letter,'38_signers_who':letter,'41_requested_not_actual':letter,
            '50_editions_illustration':editions,'51_scope_and_caveat':editions,
            '55_legal_claim':claim,'56_antitrust_question':claim,'58_claim_not_conviction':claim,
        }.get(key)
        for s in layers:toggle(s,s is scene)
        if scene is g:
            n=int(42*ease(p*1.25)) if key=='35_30m' else (42 if key=='36_people_decide' else 0)
            for i,b in enumerate(bars):toggle(b,i<n)
        if scene is letter:
            toggle(badge,key!='37_statement')
            letter_main.location.y=.54-.14*(1-ease(p)) if key=='37_statement' else .54
        if scene is editions:
            for i,b in enumerate(books):
                pr=1 if key=='51_scope_and_caveat' else ease((p-i*.20)*2.8)
                b.location.y=-.40-.9*(1-pr)
                b.scale=(.92+.08*pr,.92+.08*pr,1)
                toggle(b,pr>.01)
        if scene is claim:
            underline.scale.x=max(.001,ease(p*1.9)) if key=='55_legal_claim' else 1.0
        return scene is not None or is_docket
    return choose
