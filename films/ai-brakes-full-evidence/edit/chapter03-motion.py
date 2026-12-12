"""Authored comparison and explanatory motion for the last half of TWO CASES."""
from pathlib import Path
import math
import bpy

def build(source_root, style):
    g,Q,T,L=map(style.get,('group','quad','type','rule'))
    scenes=[]
    def stage(n):
        group=g(n);scenes.append(group)
        Q('spatial falloff',16.65,9.5,0,0,-.8,style['base'],group)
        return group
    def title(g,a,b):
        T(a,-7.12,3.54,.25,'edge',g)
        T(b,-7.15,2.50,.70,'white',g,f='s')
    def live(o,ok):
        o.hide_render=not ok
        for c in o.children:live(c,ok)
    def ease(p):
        p=max(0,min(1,p));return p*p*(3-2*p)
    def image(name,x,y,width,h,g):
        p=Path(source_root)/name
        if not p.is_file():raise FileNotFoundError(p)
        src=bpy.data.images.load(str(p),check_existing=True)
        m=bpy.data.materials.new(name);m.use_nodes=True
        nd=m.node_tree.nodes;nd.clear();nt=m.node_tree
        em=nd.new('ShaderNodeEmission');tex=nd.new('ShaderNodeTexImage');tex.image=src
        out=nd.new('ShaderNodeOutputMaterial')
        nt.links.new(tex.outputs['Color'],em.inputs[0]);nt.links.new(em.outputs[0],out.inputs[0])
        width=min(width,h*src.size[0]/src.size[1])
        return Q(name,width,width*src.size[1]/src.size[0],x,y,.45,m,g)
    legal=stage('Actual prayer for relief, directly cropped from state filing')
    title(legal,'SAN FRANCISCO SUPERIOR COURT / COMPLAINT','What the plaintiffs are asking for')
    page=image('source-state-relief.png',3.30,-.27,8.0,4.0,legal)
    T('More capable than at filing',-7.11,.45,.45,'white',legal,f='s')
    T('Not a request to stop every chatbot.',-7.09,-.28,.33,'paper',legal,f='r')
    T('Requested relief. Not a ruling.',-7.09,-3.47,.34,'white',legal,f='r')
    lrule=L(-7.12,.17,-4.43,.17,legal,'amber',.021)

    # Quantities are relative measured rate, not two fabricated precise aggregate scores.
    rate=stage('One common measured-rate baseline')
    title(rate,'METR / INDEPENDENT ESTIMATE','A faster pace on measured tasks')
    x=-1.38; dx=3.62
    for i in range(3):
        L(x+dx*i,-2.31,x+dx*i,1.26,rate,'slate',.013,.16)
        T(f'{i}×',x+dx*i,-2.71,.26,'edge',rate,align='CENTER')
    T('Earlier period\nMar 2024–Oct 2025',-7.07,.52,.33,'white',rate,f='m')
    T('As of October 2026\nApproximate estimate',-7.07,-.76,.33,'white',rate,f='m')
    Q('baseline rate',dx,.36,x+dx/2,.67,.34,'edge',rate)
    new=Q('about twice the benchmark rate',dx*2,.36,x+dx,-.60,.38,'amber',rate)
    ct=T('~2×',x+dx*2+.23,-.76,.48,'amber',rate,f='s')
    T('Not twice as fast at every task. Not proof of a cause.',-7.06,-3.56,.33,'paper',rate,f='r')

    # Calendar: shifting the start, not a row of fabricated events.
    cal=stage('Training date moved by at least six weeks')
    title(cal,'ANTHROPIC / NOVEMBER 30, 2026','A later start for training')
    for i,month in enumerate(('NOVEMBER','DECEMBER','JANUARY')):
        xpos=-4.55+i*4.55
        L(xpos-2.0,.95,xpos+1.99,.95,cal,'edge',.017)
        T(month,xpos,.46,.39,'white',cal,align='CENTER')
        for n in range(4): L(xpos-1.6+n*1.0,1.02,xpos-1.6+n*1.0,1.17,cal,'slate',.017)
    T('At least six weeks',0,-2.18,.56,'amber',cal,f='s',align='CENTER')
    cap=Q('start date position on separate month strip',1.80,.057,-4.55,.93,.8,'amber',cal)
    T('Training start, not a product release date.',-7.08,-3.51,.34,'paper',cal,f='r')

    # Separate duration ruler. A range is a range, not a chosen point.
    wait=stage('Waiting-period proposal versus company experiment')
    title(wait,'MODEL-ASSISTED CAPABILITY RESEARCH','Two weeks versus a wider proposal')
    left=-6.90;width=13.72
    for i in range(10):
        xpos=left+width*i/9
        L(xpos,-1.62,xpos,1.21,wait,'slate',.013,.12)
        if i%2==0 or i==9:T(str(i*10),xpos,-2.04,.24,'edge',wait,align='CENTER')
    T('DAYS',6.82,-2.55,.24,'edge',wait,align='RIGHT')
    a=Q('proposal only: range from 60 through 90 on one axis',width/3,.30,left+width*5/6,.56,.45,'edge',wait)
    b=Q('14 days on identical axis',width*14/90,.33,left+width*7/90,-.67,.43,'amber',wait)
    prop=T('PROPOSAL   60–90 DAYS',left+width,.96,.35,'white',wait,align='RIGHT')
    trial=T('COMPANY EXPERIMENT   14 DAYS',left,-.23,.35,'amber',wait)
    T('Not a release hold or a ban on safety work.',left,-3.55,.31,'paper',wait,f='r')

    # Language demonstration is illustrative and has no invented probability.
    word=stage('Same sentence can have two continuations')
    title(word,'ILLUSTRATION / NO MODEL TEST','How surprising is the next word?')
    T('She spread butter on the',-6.12,.46,.77,'white',word,f='s')
    expected=T('toast.',3.43,.46,.78,'amber',word,f='s')
    surprise=T('ceiling.',3.43,.46,.78,'amber',word,f='s')
    L(3.43,.26,6.45,.26,word,'edge',.021)
    T('Useful for text prediction. Not a safety score.',-6.10,-3.14,.42,'paper',word,f='r')
    judge=stage('An evidence window, not a mechanism diagram')
    title(judge,'INDEPENDENT OVERSIGHT','Who gets to check the line?')
    T('What the company says',-7.14,1.17,.49,'white',judge,f='s')
    T('What an outside evaluator can verify',-7.14,-1.52,.49,'white',judge,f='s')
    L(-7.10,.61,7.10,.61,judge,'edge',.017)
    L(-7.10,-2.05,7.10,-2.05,judge,'slate',.018)
    marker=Q('independent evidence presence is the question',2.2,.06,-5.98,-2.05,.5,'amber',judge)
    mapping={
      '69_prayer_relief':legal,'70_remedy_scope':legal,
      '76_growth_ratio':rate,'77_not_all_work':rate,
      '88_training_delay':cal,'89_purpose':cal,
      '91_wait_proposal':wait,'92_wait_compare':wait,'93_two_weeks':wait,'94_release_caveat':wait,
      '100_prediction_entry':word,'101_perplexity':word,'102_metric_boundary':word,
      '103_line_question':judge,'104_independent_check':judge,'105_press_release':judge,
    }
    def choose(key,p):
        p=max(0,min(1,p)); s=mapping.get(key)
        for group in scenes:live(group,group is s)
        if s is legal:
            page.location.x=3.30+.24*(1-ease(p)) if key=='69_prayer_relief' else 3.30
            lrule.scale.x=max(.001,ease(p*1.4)) if key=='69_prayer_relief' else 1
        if s is rate:
            f=max(.001,ease(p*1.35)) if key=='76_growth_ratio' else 1
            new.scale.x=f;new.location.x=x+dx*f
            ct.location.x=x+dx*2*f+.23;live(ct,f>.55)
        if s is cal: cap.location.x=-4.55+9.1*ease(p*1.42) if key=='88_training_delay' else 4.55
        if s is wait:
            show_trial=key in ('93_two_weeks','94_release_caveat')
            live(b,show_trial);live(trial,show_trial)
            f=max(.001,ease(p*1.8)) if key=='93_two_weeks' else 1.0
            b.scale.x=f;b.location.x=left+width*7/90*f
        if s is word:
            live(expected,key=='101_perplexity' and p<.58)
            live(surprise,key=='101_perplexity' and p>=.58)
        if s is judge:
            live(marker,key!='103_line_question')
            marker.location.x=-5.98+5.73*ease(p*1.38) if key=='104_independent_check' else -.25
        return s is not None
    return choose
