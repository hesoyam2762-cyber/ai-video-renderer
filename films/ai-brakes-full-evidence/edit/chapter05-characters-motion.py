"""Named people appear on their narration cues. Archival portraits are dated context."""
from pathlib import Path
import math
import bpy

def build(source_root, style):
    A=Path(source_root)
    G,Q,T,L=map(style.get,('group','quad','type','rule'))
    scenes=[]
    def stage(n,title,kicker):
        g=G(n);scenes.append(g);Q('ink falloff',16.65,9.5,0,0,-.8,style['base'],g)
        T(kicker,-7.10,3.54,.25,'edge',g);T(title,-7.14,2.38,.67,'white',g,f='s')
        return g
    def photo(name,w,h,x,y,g,z=.4):
        p=A/name
        if not p.is_file():raise FileNotFoundError(p)
        src=bpy.data.images.load(str(p),check_existing=True);ratio=src.size[0]/src.size[1]
        m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;nd=nt.nodes;nd.clear()
        e=nd.new('ShaderNodeEmission');tex=nd.new('ShaderNodeTexImage');tex.image=src
        out=nd.new('ShaderNodeOutputMaterial')
        nt.links.new(tex.outputs['Color'],e.inputs[0]);nt.links.new(e.outputs[0],out.inputs[0])
        ww=min(w,h*ratio)
        return Q(name,ww,ww/ratio,x,y,z,m,g)
    def person(g,name,credit,x=3.10,y=-.13):
        pt=G(name,g);pt.location=(x,y,.17)
        photo(name,7.44,6.03,0,0,pt)
        T(credit,0,-3.30,.24,'edge',pt,align='CENTER')
        return pt
    def vis(o,on):
        o.hide_render=not on
        for c in o.children:vis(c,on)
    def ease(p):u=max(0,min(1,p));return u*u*(3-2*u)

    react=stage('What the executives said','Agreement in public?','REACTIONS TO AMODEI / SEPTEMBER 2026')
    rows={
      '45_altman':('Sam Altman','OpenAI','source-altman-2019.jpg','TechCrunch / 2019 archive photograph'),
      '46_hassabis':('Demis Hassabis','Google DeepMind','source-hassabis-2018.jpg','Royal Society / 2018 archive portrait'),
      '47_musk':('Elon Musk','xAI','source-musk-2018.jpg','Royal Society / 2018 archive portrait'),
    }
    names={}
    for k,(name,co,fn,cred) in rows.items():
        w=G(name+' reaction',react); names[k]=w
        person(w,fn,cred)
        T(name,-7.09,.77,.57,'white',w,f='s');T(co,-7.08,.14,.37,'paper',w,f='r')
    T('Support for a proposal is not evidence of a legal agreement.',-7.06,-3.54,.31,'edge',react)

    ipo=stage('IPO: no future date asserted','An IPO off the table for 2026','ALTMAN INTERVIEW / AS REPORTED BY FORTUNE')
    pic=person(ipo,'source-altman-2019.jpg','TechCrunch / 2019 archive photograph')
    T('Not a confirmed date for an IPO.',-7.08,.52,.39,'paper',ipo,f='r')
    after=G('Calendar mark changes before the answer',ipo)
    T('2026',-7.11,-.84,.77,'white',after,f='s')
    strike=L(-7.12,-.51,-4.76,-.51,after,'amber',.036)

    response=stage('Response on a federal framework','Consistent rules, if Washington acts','OPENAI PUBLIC RESPONSE / SEPTEMBER 2026')
    pr=person(response,'source-altman-2019.jpg','TechCrunch / 2019 archive photograph')
    T('A federal framework.',-7.10,1.10,.47,'white',response,f='s')
    T('The work need not wait for an exemption.',-7.10,-.01,.31,'paper',response,f='r')
    L(-7.06,-.56,-3.83,-.56,response,'amber',.025)
    T('What the company says; not a law.',-7.10,-3.49,.31,'edge',response)

    trade=stage('US-China policy tradeoff','A race seen from Washington','POLITICAL ARGUMENT / NOT A MEASURE OF SAFETY')
    tr=person(trade,'source-trump-2025.jpg','White House / 2025 official portrait')
    T('United States',-7.08,.66,.54,'white',trade,f='s')
    T('China',-7.08,-1.05,.51,'white',trade,f='s')
    a=L(-7.08,.31,-4.08,.31,trade,'amber',.025)
    b=L(-7.08,-1.41,-4.08,-1.41,trade,'edge',.019)
    T('Position as reported by AP, September 13, 2026.',-7.08,-3.49,.30,'paper',trade,f='r')

    which=stage('Different harms people are balancing','The skeptics’ case','ARGUMENTS, NOT SETTLED FINDINGS')
    axes=[('Safety','What happens if capability outpaces oversight?'),
          ('Competition','What if rules protect the companies already ahead?'),
          ('Incentives','What does pausing one part of a business actually change?')]
    slines=[]
    for j,(group,detail) in enumerate(axes):
        y=1.13-1.10*j
        T(group,-7.10,y,.48,'white',which,f='s');T(detail,-2.62,y,.34,'paper',which,f='r')
        sline=L(-7.06,y-.37,7.15,y-.37,which,'slate',.016)
        sline.scale.x=.01
        sline['rule_index']=j;slines.append(sline)
    T('They can all matter at once.',-7.07,-3.50,.34,'edge',which)

    mapping={**{k:react for k in rows},'48_ipo_context':ipo,'64_altman_response':response,
        '84_trump_attribution':trade,'85_competition_question':trade,'86_tradeoff_transition':which}
    def choose(key,p):
        p=max(0,min(1,p));s=mapping.get(key)
        for g in scenes:vis(g,g is s)
        if s is react:
            for k,o in names.items():vis(o,key==k)
        if s is ipo:strike.scale.x=max(.001,ease(p*1.72))
        if s is response:pr.location.y=-.13+.14*(1-ease(p*1.5))
        if s is trade:
            vis(tr,key=='84_trump_attribution')
            a.scale.x=1 if key=='84_trump_attribution' else .5+.5*ease(p)
            b.scale.x=.75 if key=='84_trump_attribution' else .45+.55*ease(p)
        if s is which:
            for i,l in enumerate(slines):l.scale.x=max(.001,ease((p-i*.15)*1.62))
        return s is not None
    return choose
