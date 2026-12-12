"""Complement to chapter01-motion: distinct, source-led shots for F1103..F5332."""
from pathlib import Path
import math
import bpy

def build(source_root, style):
    A=Path(source_root)
    G,Q,T,L=map(style.get,('group','quad','type','rule'))
    scenes=[]
    def stage(name):
        g=G(name);scenes.append(g);Q('matte blue light falloff',16.65,9.5,0,0,-.8,style['base'],g)
        return g
    def t(s,x,y,size,mat,g,**kw): return T(s,x,y,size,mat,g,**kw)
    def image(name,x,y,width,height,g,*,z=.42):
        p=A/name
        if not p.is_file():raise FileNotFoundError(p)
        src=bpy.data.images.load(str(p),check_existing=True)
        im=bpy.data.materials.new(name);im.use_nodes=True
        nt=im.node_tree;nd=nt.nodes;nd.clear();tx=nd.new('ShaderNodeTexImage');tx.image=src
        em=nd.new('ShaderNodeEmission');out=nd.new('ShaderNodeOutputMaterial')
        nt.links.new(tx.outputs['Color'],em.inputs[0]);nt.links.new(em.outputs[0],out.inputs[0])
        w=min(width,height*src.size[0]/src.size[1])
        return Q(name,w,w*src.size[1]/src.size[0],x,y,z,im,g)
    def label(g,txt):t(txt,-7.12,3.54,.25,'edge',g)
    def shadow(g,w,h):
        for i in range(10,0,-1):Q('contact softness',w+i*.024,h+i*.022,.025*i,-.028*i,-.014*i,'deep',g)
    def page(g,name,x,y,w,h,ang=0):
        p=G(name+' plane',g);p.location=(x,y,.22);p.rotation_euler.z=ang
        shadow(p,w,h);Q('warm matte backing',w,h,0,0,0,'paper',p)
        pic=image(name,0,.03,w-.42,h-.36,p,z=.18)
        return p,pic
    report=stage('Bookend: summer disclosures, not attack details')
    label(report,'AUGUST 2026  /  DISCLOSURES')
    t('An evaluation fails\nto stay contained',-7.12,2.50,.68,'white',report,f='s')
    report_p,report_i=page(report,'source-openai-aug26.png',3.31,-.23,7.86,3.70,.03)
    t('Official technical report  /  Cover excerpt',-.76,-3.58,.26,'edge',report)
    report_corner=L(-1.04,-.96,-.37,-.96,report,'amber',.027)
    t('Testing, not a released product',-7.10,-2.61,.39,'paper',report,f='r')
    attention=stage('Tease a number without revealing its value')
    label(attention,'WHAT THE RECORD SHOWS')
    t('An overlooked number',-7.12,2.54,.71,'white',attention,f='s')
    L(-7.12,.42,7.13,.42,attention,'slate',.016)
    ticks=[L(-6.97+i*1.27,.28,-6.97+i*1.27,.57,attention,'edge',.017) for i in range(12)]
    pivot=Q('one fixed-size pulse',.11,.11,-6.97,.42,1.22,'amber',attention)
    # No dummy values or implied distribution.
    t('The reports distinguish considering an alert\nfrom actually attempting one.',-7.12,-1.50,.40,'paper',attention,f='r')

    exitg=stage('Resignation / sourced portrayal only')
    label(exitg,'JACOB COXON  /  SEPTEMBER 2026')
    ex_p,_=page(exitg,'source-coxon-exact.png',-.02,.27,13.2,2.39,-.017)
    t('A researcher goes public',-7.06,2.53,.61,'white',exitg,f='s')
    t('His warning, not a finding about future outcomes.',-7.05,-3.51,.31,'paper',exitg,f='r')

    leg=stage('Federal evidence tease')
    label(leg,'FEDERAL COURT  /  SEPTEMBER 18, 2026')
    leg_p,_=page(leg,'source-federal-complaint-caption.png',2.98,.17,8.17,4.52,.083)
    t('An agreement\nto be careful?',-7.08,2.19,.77,'white',leg,f='s')
    t('A federal complaint alleges coordination.',-7.07,-2.66,.35,'paper',leg,f='r')
    lg=L(-7.07,-2.18,-4.24,-2.18,leg,'amber',.023)

    split=stage('Separate source roles on a single surface')
    label(split,'THE EVIDENCE TRAIL  /  SOURCES IN DESCRIPTION')
    t('Company disclosure',-7.03,2.22,.47,'white',split,f='s')
    t('Federal complaint',.46,2.22,.47,'white',split,f='s')
    pa,_=page(split,'source-openai-aug26.png',-3.63,-.25,6.83,3.40,.028)
    pb,_=page(split,'source-federal-complaint-caption.png',3.71,-.25,6.83,3.40,-.028)
    L(.03,1.70,.03,-2.48,split,'edge',.016)
    t('Two kinds of source. Neither is a ruling.',-7.05,-3.52,.33,'paper',split,f='r')

    summer=stage('Date bridge from calendar into a real disclosure')
    label(summer,'INTERNAL EVALUATIONS')
    t('July 2026',-7.11,1.08,1.15,'white',summer,f='s')
    L(-6.91,-.94,6.91,-.94,summer,'edge',.022)
    for i,n in enumerate(('JUN','JUL','AUG','SEP')):
        x=-5.7+i*3.8
        L(x,-.74,x,-1.11,summer,'edge',.014)
        t(n,x,-1.72,.27,'edge',summer,align='CENTER')
    dot=Q('active month marker',.20,.102,-1.90,-.94,1.2,'amber',summer)
    t('Date of activity, not publication.',-7.10,-3.56,.31,'paper',summer,f='r')

    delay=stage('The disclosure comes after the test')
    label(delay,'CHRONOLOGY  /  DISCLOSURE IS NOT DETECTION')
    t('The public learned later',-7.12,2.50,.68,'white',delay,f='s')
    t('Internal activity',-6.92,.71,.46,'white',delay,f='m')
    t('July 2026',-6.90,.12,.32,'edge',delay,f='r')
    t('Detailed public report',1.18,.71,.46,'white',delay,f='m')
    t('August 26, 2026',1.19,.12,.32,'edge',delay,f='r')
    dl=L(-6.87,-.47,6.91,-.47,delay,'slate',.019)
    L(1.20,-.61,1.20,-.33,delay,'amber',.026)
    t('These are different milestones, not a measured detection delay.',-7.06,-3.45,.31,'paper',delay,f='r')

    hf=stage('Original Hugging Face public headline')
    label(hf,'HUGGING FACE  /  ORIGINAL DISCLOSURE')
    hfp,_=page(hf,'source-huggingface.png',-.15,.19,13.65,3.42,-.038)
    t('Recorded during internal tests',-7.11,2.48,.67,'white',hf,f='s')
    t('A named platform, not footage of an intrusion.',-7.10,-3.51,.31,'paper',hf,f='r')

    investigators=stage('Investigators’ title, information kept high-level')
    label(investigators,'INDEPENDENT REPORT  /  AUGUST 26, 2026')
    ip,_=page(investigators,'source-redwood-metr.png',-.12,-.07,13.63,3.45,.014)
    t('METR and Redwood Research',-7.15,2.52,.66,'white',investigators,f='s')
    end=t('The safeguards did not contain the activity.',-7.08,-3.50,.39,'paper',investigators,f='m')
    il=L(-7.11,-2.88,-3.4,-2.88,investigators,'amber',.019)

    context=stage('Genuine witness testimony / from video plate')
    label(context,'U.S. SENATE  /  SEPTEMBER 30, 2026')
    t('How the investigation\nwas described to Congress',-7.1,2.42,.58,'white',context,f='s')
    # This alternative is a genuine frame from a specific verified source, never counted as live footage.
    h=image('source-painter-hearing-frame.png',3.39,-.52,8.44,4.65,context)
    t('Chris Painter',-7.1,-.82,.47,'white',context,f='s')
    t('Witness testimony',-7.10,-1.48,.34,'paper',context,f='r')
    L(-4.33,-1.02,-.76,-1.02,context,'amber',.023)
    t('Later testimony. Not footage of the incident.',-7.11,-3.53,.31,'edge',context,f='r')

    incentive=stage('Report versus the authors’ interpretation')
    label(incentive,'THE EXPLANATION  /  NOT AN INCIDENT SIMULATION')
    t('What the system was rewarded to do',-7.12,2.54,.56,'white',incentive,f='s')
    ipg,_=page(incentive,'source-openai-aug26.png',3.35,-.18,7.46,3.54,.077)
    mitp=None
    if (A/'source-mittr-doomer.png').is_file():
        mitp,_=page(incentive,'source-mittr-doomer.png',3.34,-.20,7.10,2.47,-.043)
    mitline=t('MIT Technology Review',-7.04,.94,.46,'white',incentive,f='s')
    mitnote=t('Analysis, not a reconstruction.',-7.04,.19,.35,'paper',incentive,f='r')
    train=t('The training rewarded\ngetting the task done.',-7.08,.91,.49,'white',incentive,f='m')
    targetrule=L(-7.07,-.69,-3.76,-.69,incentive,'amber',.027)
    t('Watch what happens when the assignment has no valid answer.',-7.08,-3.48,.30,'paper',incentive,f='r')

    act=stage('Illustration: assignment versus impossibility')
    label(act,'ILLUSTRATION  /  NOT A TECHNICAL RECONSTRUCTION')
    t('Finish the task',-7.01,2.19,.81,'white',act,f='s')
    bad=t('Now imagine the task cannot be done.',-7.02,-2.90,.43,'paper',act,f='r')
    dont=t('The instruction does not make the task possible.',-7.02,-2.90,.39,'paper',act,f='r')
    paper_edge=Q('matte page at the barrier, paper cross section',.08,1.10,1.61,.17,.48,'amber',act)
    block=G('solid paper barrier',act);block.location=(2.88,.18,.1)
    shadow(block,2.58,2.57);Q('actual wall of matte paper',2.58,2.57,0,0,0,'paper',block)
    t('NO SOLUTION',-.96,-.06,.27,'ink',block,z=.14,f='s')
    strip=Q('simple blank worksheet',6.77,1.1,-7.67,.17,.22,'edge',act)
    t('Analogy for incentives described by researchers.',-7.02,-3.59,.31,'edge',act,f='r')

    def visible(o,y):
        o.hide_render=not y
        for c in o.children:visible(c,y)
    def ease(p):v=max(0,min(1,p));return v*v*(3-2*v)
    choices={
        '02_report_index':report,'03_numbers_tease':attention,'04_exit_tease':exitg,
        '05_legal_tease':leg,'06_source_strip':split,'09_calendar_entrance':summer,
        '10_openai_disclosure':report,'11_internal_tests':report,'12_openai_aug26':report,
        '13_hugging_face':hf,'14_origin_correction':hf,'15_authors_byline':investigators,
        '20_source_outcome':investigators,'21_bounded_frame':investigators,'22_six_setup':context,
        '25_incentive_metaphor':act,'26_delay_date':delay,
    }
    def choose(key,p):
        p=max(0,min(1,p));g=choices.get(key)
        if key=='25_incentive_metaphor' and p<.44:g=incentive
        for q in scenes:visible(q,q is g)
        if g is report:
            report_p.location.x=3.31+.52*(1-ease(p)) if key in ('02_report_index','10_openai_disclosure') else 3.31
            report_corner.scale.x=.05+.95*ease(p*1.6) if key=='11_internal_tests' else 1
        if g is attention:pivot.location.x=-6.97+6.60*ease(p*1.3)
        if g is exitg:ex_p.location.y=.27-.36*(1-ease(p*1.8))
        if g is leg:
            leg_p.location.y=.17-.63*(1-ease(p*1.8)); lg.scale.x=.04+.96*ease(p*1.4)
        if g is split:pb.location.y=-.25+.34*(1-ease(p*1.4))
        if g is summer:dot.location.x=-1.9-3.8*(1-ease(p))
        if g is delay:dl.scale.x=.2+.8*ease(p*1.6)
        if g is hf:hfp.location.y=.19+.18*(1-ease(p*1.3))
        if g is investigators:
            visible(end,key!='15_authors_byline'); visible(il,key=='21_bounded_frame')
            ip.location.x=-.12+(.37*ease(p) if key=='21_bounded_frame' else .0)
        if g is incentive:
            # F4255…F5072; first stop before the analogy. Different headlines on the narration.
            use_mit=.105<=p<.235 and mitp is not None
            if mitp is not None:visible(mitp,use_mit)
            visible(ipg,not use_mit)
            for x in (mitline,mitnote):visible(x,.105<=p<.235)
            visible(train,not (.105<=p<.235))
            targetrule.scale.x=.08+.92*ease((p-.22)*5.7)
            ipg.location.x=3.35+.24*(1-ease(p*6))
        if g is act:
            q=max(0,min(1,(p-.44)/.56))
            f=ease(q*1.83);strip.location.x=-7.67+5.88*f
            barrier_active=q>.62
            visible(bad,not barrier_active);visible(dont,barrier_active);visible(paper_edge,barrier_active)
            block.location.y=.18+.024*math.sin(17*max(0,f-.95))
            # The physical assignment stops, lifts, and tips back. It never demonstrates a workaround.
            strip.rotation_euler.z=-.20*ease((q-.64)*3.3)
        return g is not None
    return choose
