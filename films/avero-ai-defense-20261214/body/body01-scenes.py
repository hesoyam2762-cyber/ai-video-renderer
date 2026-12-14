"""First approved-continuity body block: original editorial reconstructions, not attack evidence."""
amber=mat('amber enamel','FFBC45',.43,.05)

def body01(k):
    drop()
    sc=bpy.context.scene
    sc.view_settings.view_transform='AgX'; sc.world.color=(.043,.038,.053)
    out={}
    if k=='pivot':
        floor(violet); lights()
        box('Folded edge - foreground',(-4.9,-1.8,.20),(2.0,5.1,.42),ink,.03)
        for j in range(4):
            box('Edge of paper %d'%j,(.30+j*.09,.3+j*.08,.05+j*.11),(9.8,4.76,.14),soft if j<3 else paper,.016)
        label('THE ECONOMICS',(-3.85,1.30,.483),.76,ink,'SemiBold',True,.012)
        label('REUTERS REPORTING  /  OCT 19, 2026',(-3.86,-1.20,.483),.29,muted,'Medium',True)
        out['bar']=box('Amber underline',(-2.20,-.77,.488),(3.33,.047,.027),amber,.002)
        camera((-.7,-5.7,13.3),(0,0,.26),42)
    elif k=='scale':
        floor(ink); lights()
        for row in range(5):
            for col in range(9):
                x=-.6+col*.57;y=-1.42+row*.68;ht=.13+.12*((row+2*col)%4)
                box('Abstract group — no unit scale',(x,y,ht/2),(.42,.41,ht),lilac if row<2 else cobalt,.011)
        box('Full-size printed claim',(-2.45,.13,.06),(5.4,6.20,.22),paper,.012)
        label('REUTERS  /  OCT 19, 2026',(-4.69,2.50,.174),.29,muted,'Medium',True)
        out['hero']=label('100+',(-4.72,-.54,.174),1.37,cobalt,'SemiBold',True,.031)
        label('COMPANIES',(-4.69,-1.51,.174),.43,ink,'SemiBold',True)
        label('SITES REPORTED AFFECTED',(-4.69,-2.14,.174),.28,ink,'Medium',True)
        camera((.82,-4.5,13.0),(0,0,.23),43)
    elif k=='limits':
        floor(paper);lights(True);flatcam(scale=13.7)
        label('WHAT THE NUMBER DOES NOT SHOW',(-5.96,2.55,.03),.36,ink,'SemiBold',True)
        a=label('CORPORATE NETWORKS BREACHED',(-5.18,1.0,.03),.52,ink,'SemiBold',True)
        b=label('DATABASES STOLEN',(-5.18,-.25,.03),.52,ink,'SemiBold',True)
        d=label('CUSTOMERS AFFECTED',(-5.18,-1.50,.03),.52,ink,'SemiBold',True)
        marks=[]
        for j,y in enumerate((1.10,-.15,-1.40)):
            o=box('Not inferred %d'%j,(-5.67,y,.012),(.38,.063,.05),warm,.006);marks.append(o)
        out['terms']=[(a,marks[0]),(b,marks[1]),(d,marks[2])]
    elif k=='meaning':
        floor(violet);lights(True)
        box('Printed result',(.3,.04,.16),(9.7,4.8,.26),cobalt,.025)
        label('REPORTED REACH',(-3.98,.17,.296),.8,white,'SemiBold',True,.012)
        label('ONE CAMPAIGN',(-3.96,-1.07,.296),.36,amber,'Medium',True)
        out['crease']=box('Exposed paper edge',(4.92,0,.303),(.048,4.40,.028),lilac,.003)
        camera((.16,-5.10,13.7),(.1,.1,.22),45)
    out['cam']=tuple(sc.camera.location)
    return out

def body01_advance(mode,info,t,l,n,i):
    cam=bpy.context.scene.camera
    x,y,z=info['cam']
    if mode=='pivot':
        cam.location=(x+.12*ease(l),y+.38*ease(l),z-.36*ease(l))
        info['bar'].scale.x=max(.005,ease((i-1810)/24))
    elif mode=='scale':
        cam.location=(x-.46*ease(l),y+.19*ease(l),z-.37*ease(l))
        info['hero'].hide_render=i < 2037
    elif mode=='limits':
        for pair,mark in zip(info['terms'],[2096,2195,2270]):
            for o in pair:o.hide_render=i<mark
    elif mode=='meaning':
        cam.location=(x+.28*ease(l),y+.34*ease(l),z-.28*ease(l))
