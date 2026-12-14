import bpy, math, sys
from mathutils import Vector
from pathlib import Path
ROOT=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
def rgb(h):
    s=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in s)
def mat(name,h,rough=.52,grain=.0):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*rgb(h),1)
    n=m.node_tree.nodes; b=n.get('Principled BSDF');b.inputs['Base Color'].default_value=m.diffuse_color;b.inputs['Roughness'].default_value=rough
    if grain:
        t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=145;t.inputs['Detail'].default_value=2
        k=n.new('ShaderNodeBump');k.inputs['Distance'].default_value=.028;k.inputs['Strength'].default_value=grain
        m.node_tree.links.new(t.outputs['Fac'],k.inputs['Height']);m.node_tree.links.new(k.outputs['Normal'],b.inputs['Normal'])
    return m
def box(name,xyz,size,m,edge=.025):
    bpy.ops.mesh.primitive_cube_add(size=1,location=xyz);o=bpy.context.object;o.name=name;o.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if edge:
        mod=o.modifiers.new('machined edge','BEVEL');mod.width=edge;mod.segments=3
        mod=o.modifiers.new('normals','WEIGHTED_NORMAL')
    o.data.materials.append(m);return o
def label(name,xyz,size,m,weight='Medium',flat=False,extrude=.0):
    c=bpy.data.curves.new(name,'FONT');c.body=name;c.size=size;c.extrude=extrude;c.resolution_u=16
    c.font=bpy.data.fonts.load(str(ROOT/'fonts'/f'{weight}.ttf'),check_existing=True)
    o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.location=xyz
    o.rotation_euler.x=0 if flat else math.pi/2;c.materials.append(m);return o
def aim(obj,p):
    obj.rotation_euler=(Vector(p)-obj.location).to_track_quat('-Z','Y').to_euler()
def lamp(name,xyz,p,energy,size,color):
    d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.shape='DISK';d.size=size;d.color=color
    o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=xyz;aim(o,p)
def camera(xyz,p,lens):
    bpy.ops.object.camera_add(location=xyz);o=bpy.context.object;aim(o,p);o.data.lens=lens;bpy.context.scene.camera=o
lilac=mat('lilac mineral','BDB1F4',.51,.19);cobalt=mat('cobalt ceramic','3658EE',.37,.11)
ink=mat('ink textile','171625',.62,.25);paper=mat('warm paper','F7F1E7',.78,.16)
white=mat('cool porcelain','F0F5FF',.51,.11);lime=mat('lime enamel','E1F05B',.51)
muted=mat('muted purple print','544D73',.64);soft=mat('paper edge','D8D0C6',.72)

import os,json,math,sys
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
FIRST,LAST=int(args[0]),int(args[1])
SCHED=json.loads(Path(args[2]).read_text())
OUT=Path(os.environ['AVERO_FRAMES']);OUT.mkdir(parents=True,exist_ok=True)
MEDIA=Path(os.environ.get('AVERO_MEDIA',ROOT/'assets'))
def drop():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def roundish(name,xyz,r,depth,m,verts=128):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=depth,location=xyz)
    o=bpy.context.object;o.name=name;o.data.materials.append(m)
    mod=o.modifiers.new('highlight edge','BEVEL');mod.width=.027;mod.segments=3
    return o
def cardframe(path,xy=(0,0),z=0,w=16,h=9):
    bpy.ops.mesh.primitive_plane_add(size=2,location=(*xy,z))
    o=bpy.context.object;o.name='Documented physical plate';o.scale=(w/2,h/2,1)
    m=bpy.data.materials.new(path.name);m.use_nodes=True;g=m.node_tree;g.nodes.clear()
    im=g.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(str(path),check_existing=True)
    em=g.nodes.new('ShaderNodeEmission');out=g.nodes.new('ShaderNodeOutputMaterial')
    g.links.new(im.outputs['Color'],em.inputs['Color']);g.links.new(em.outputs[0],out.inputs[0]);o.data.materials.append(m)
    return o,im
def flatcam(z=17,scale=16):
    camera((0,0,z),(0,0,0),37);c=bpy.context.scene.camera;c.data.type='ORTHO';c.data.ortho_scale=scale;c.rotation_euler=(0,0,0)
def lights(warm=False):
    lamp('window',(-4.4,-3.3,7),(0,0,0),1570,4.0,(1,.86,.73) if warm else (.87,.94,1))
    lamp('wall bounce',(5,2.4,4),(0,0,1),820,4.2,(.81,.93,1) if warm else (1,.81,.65))
def ease(x):
    x=max(0,min(1,x));return x*x*(3-2*x)
def floor(m):
    box('Contact surface',(0,0,-.17),(160,160,.28),m,0)
warm=mat('terracotta fired clay','E5573F',.64,.13)
teal=mat('teal rubber inlay','007D82',.56,.14)
mint=mat('mint ceramic glaze','A9E9CC',.45,.12)
violet=mat('deep aubergine','2A132A',.61,.12)
def build(k):
    drop();extra={}
    sc=bpy.context.scene;sc.view_settings.view_transform='AgX';sc.world.color=(.038,.033,.046)
    if k=='record':
        floor(ink);lights()
        box('lilac measurement plinth',(0,1.3,.12),(10.3,4.05,.26),lilac,.04)
        box('ceramic scale bed',(0,.8,.33),(8.2,2.38,.29),cobalt,.033)
        extra['hero']=label('27 s',(-2.87,.34,.49),2.43,white,'SemiBold',extrude=.17)
        ticks=[]
        for i in range(27):
            x=-3.6+7.2*i/26; ht=.10+.21*((i%5)==0)
            o=box('second tick %d'%i,(x,-.54,.48+ht/2),(.065,.19,ht),lime if i==26 else lilac,.009);ticks.append((o,ht))
        extra['ticks']=ticks
        label('FASTEST OBSERVED',(-3.82,.16,2.88),.34,lime,'SemiBold')
        label('CROWDSTRIKE  /  2026 GLOBAL THREAT REPORT',(-3.82,.16,2.49),.22,white,'Regular')
        camera((.50,-12.85,6.05),(0,.48,1.08),45)
    elif k=='burrito':
        sc.view_settings.view_transform='Standard';flatcam()
        box('warm editorial background',(0,0,-.35),(18,11,.10),ink)
        pic,im=cardframe(MEDIA/'burrito.jpg',(-2.2,-.18),.02,11.67,8.75)
        extra['food']=pic
        box('photo credit shadow',(-4.9,-4.07,.15),(5.5,.51,.10),ink)
        label('PHOTO: RIGHTCOWLEFTCOAST / CC BY-SA 4.0',(-7.45,-4.20,.214),.25,white,'Medium',True)
        box('contrast column',(5.67,0,.15),(4.5,9.25,.25),violet,.018);lights(True)
        extra['hot']=label('HOT', (4.02,1.5,.292),.83,warm,'SemiBold',True)
        label('OUTSIDE',(4.02,.92,.292),.39,white,'Medium',True)
        extra['cold']=label('COLD',(4.02,-.52,.292),.76,mint,'SemiBold',True)
        label('INSIDE',(4.02,-1.08,.292),.39,white,'Medium',True)
    elif k=='source':
        floor(ink);lights(True)
        box('lilac folder',(.1,.1,.036),(8.4,4.85,.11),lilac,.04)
        for i in range(4):box('stack page '+str(i),(-.035*i,-.023*i,.117+i*.015),(7.7,4.22,.025),paper,.012)
        box('source paper',(-.08,-.06,.205),(7.74,4.24,.043),paper,.012)
        label('SOURCE  /  01',(-3.50,1.43,.235),.27,cobalt,'SemiBold',True)
        label('CrowdStrike',(-3.50,.64,.235),.76,ink,'SemiBold',True)
        label('2026 Global Threat Report',(-3.50,.02,.235),.44,ink,'Medium',True)
        label('AI not established for the 27-second case',(-3.50,-1.03,.235),.31,ink,'Medium',True)
        o=box('underline',(-.93,-1.19,.243),(5.14,.043,.025),cobalt,.007);extra['rule']=o
        label('Editorial source card',(-3.50,-1.62,.235),.26,muted,'Medium',True)
        camera((.3,-6.5,9.3),(-.42,-.19,.19),45)
    elif k=='change':
        floor(violet);lights()
        # Paired bars share scale, 2024 index = 100. Separate from the 27s and 29min panels.
        bars=[]
        for yy,ww,mm,year in [(1.26,2.0,lilac,'2024'),(2.42,3.78,cobalt,'2025')]:
            left=1.05
            o=box('AI-enabled activity '+year,(left+ww/2,yy,.17),(ww,.86,.34),mm,.045)
            bars.append((o,left,ww))
            label(year,(left-.86,yy-.34,.17),.31,white,'Medium')
        extra['bars']=bars
        extra['hero']=label('+89%',(-4.36,.41,.13),2.28,white,'SemiBold',extrude=.065)
        label('ATTACKS BY AI-ENABLED ADVERSARIES',(-4.36,.42,2.65),.37,lime,'Medium')
        label('2025 vs. 2024  /  CrowdStrike',(-4.35,.42,2.29),.23,white,'Regular')
        label('2024 = 100', (2.03,3.04,.046),.29,lilac,'Medium',True)
        camera((1.2,-12.6,5.25),(0,.45,1.35),44)
    elif k=='average':
        floor(paper);lights(True)
        for r,z,m in [(2.61,.14,teal),(2.46,.304,mint),(2.17,.392,paper)]:
            roundish('minute dial',(1.90,.21,z),r,.16,m)
        for i in range(60):
            a=math.tau*i/60; o=box('minute %d'%i,(1.9+2.01*math.sin(a),.21+2.01*math.cos(a),.487),(.029,.125 if i%5 else .22,.033),teal,.004);o.rotation_euler.z=-a
        arm=box('hand',(1.90,.21+1.00,.535),(.070,2,.05),warm,.009);extra['arm']=arm
        roundish('hand pin',(1.9,.21,.56),.11,.12,ink,56)
        extra['hero']=label('29',(-5.43,-.35,.03),2.02,ink,'SemiBold',True)
        label('MINUTES',(-5.27,-1.12,.03),.45,teal,'SemiBold',True)
        label('AVERAGE BREAKOUT TIME',(-5.27,1.73,.03),.35,ink,'Medium',True)
        label('2025  /  CrowdStrike',(-5.27,-1.70,.03),.28,ink,'Regular',True)
        camera((.3,-5.7,13.2),(-.74,-.08,.2),43)
    elif k=='live':
        sc.view_settings.view_transform='Standard';flatcam()
        o,node=cardframe(MEDIA/'typing-000001.jpg')
        node.image.source='FILE'
        extra['movie']=node;lights(True)
        plate=box('Notification placard',(-5.83,1.99,.17),(3.75,1.38,.13),ink,.018);plate.rotation_euler.z=.10
        a=label('ALERT RECEIVED',(-7.52,1.91,.25),.36,white,'SemiBold',True);a.rotation_euler.z=.10
        b=label('Illustration',(-7.48,1.50,.25),.245,lime,'Medium',True);b.rotation_euler.z=.10
        extra['alert']= [plate,a,b]
        label('Footage: C40115 / CC BY 4.0',(-7.52,-4.08,.23),.24,white,'Medium',True)
    elif k=='resolve':
        floor(ink);lights()
        for i in range(10):
            o=box('time block %d'%i,(-4.7+1.04*i,1.15,.12),(.84,1.45,.24),lilac if i>5 else cobalt,.031)
            o.rotation_euler.z=.02*(i-4.5)
            if i>=6: extra.setdefault('fadeblocks',[]).append(o)
        label('LESS TIME',(-3.40,.17,1.66),1.46,white,'SemiBold',extrude=.105)
        label('THE SAME OLD SECURITY PROBLEMS',(-3.38,.05,1.13),.37,lime,'Medium')
        camera((.0,-11.9,5.85),(0,.75,1.61),45)
    else: raise ValueError(k)
    sc.render.engine='CYCLES';sc.cycles.samples=20;sc.cycles.use_denoising=os.environ.get('AVERO_REVIEW')!='1'
    sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=50 if os.environ.get('AVERO_REVIEW')=='1' else 100
    sc.render.fps=30;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
    extra['cam0']=sc.camera.location.copy()
    extra['lens']=sc.camera.data.lens
    return extra
def advance(mode,info,t,l,n,i):
    sc=bpy.context.scene;cam=sc.camera
    cam.location=info['cam0'];q=ease(l)
    if mode=='record':
        cam.location.x+=.38*q;cam.location.y+=.55*q
        for j,(o,h) in enumerate(info['ticks']):
            z=ease((t-.18-j*.070)/.27);o.scale.z=max(.01,z);o.location.z=.48+h*z/2
    if mode=='burrito':
        info['food'].scale.x=11.67/2*(1+.045*q);info['food'].scale.y=8.75/2*(1+.045*q)
        info['hot'].hide_render=i < n.get('hot', n['start']+78)
        info['cold'].hide_render=i < n.get('cold', n['start']+115)
    if mode=='source':
        cam.location.z-=.44*q;cam.location.y+=.16*q
        info['rule'].scale.x=max(.01,ease((t-.9)/.7));info['rule'].location.x=-3.50+2.57*info['rule'].scale.x
    if mode=='change':
        cam.location.x-=.33*q;cam.location.y+=.72*q
        rp=n.get('reveal',n['start'])
        info['hero'].hide_render=i<rp
        for j,(o,left,width) in enumerate(info['bars']):
            k=max(.005,ease((i-rp+9-j*9)/16));o.scale.x=k;o.location.x=left+width*k/2
    if mode=='average':
        cam.location.y+=.28*q
        info['hero'].hide_render=i < n.get('reveal',n['start'])
        a=math.tau*(29/60)*ease((i-n.get('reveal',n['start'])+2)/26)
        o=info['arm'];o.location.x=1.9+math.sin(a);o.location.y=.21+math.cos(a);o.rotation_euler.z=-a
    if mode=='live':
        node=info['movie']; previous=node.image
        number=min(355,11+i-n['start']); still=MEDIA/f'typing-{number:06d}.jpg'
        if not still.exists(): raise FileNotFoundError(still)
        node.image=bpy.data.images.load(str(still),check_existing=True)
        if previous!=node.image and previous.users==0: bpy.data.images.remove(previous)
        for j,o in enumerate(info['alert']):
            o.hide_render=i<n.get('reveal',n['start'])
        if i>=n.get('ticket',10**9):
            info['alert'][1].data.body='TICKET OPENED'
        if i>=n.get('morning',10**9):
            info['alert'][1].data.body='WAIT UNTIL MORNING?'
            info['alert'][1].data.size=.275
    if mode=='resolve':
        cam.location.y+=.55*q
        for j,o in enumerate(info['fadeblocks']):
            o.location.z=.12-.24*ease((l-j*.09)/.55)
prev=None;info={};sc=bpy.context.scene
for i in range(FIRST,LAST+1):
    row=next(x for x in SCHED['scenes'] if x['start']<=i<x['stop']);mode=row['id']
    if mode!=prev:
        info=build(mode);prev=mode
    t=(i-row['start'])/30
    advance(mode,info,t,(i-row['start'])/max(1,row['stop']-row['start']-1),row,i)
    sc.render.filepath=str(OUT/f'f{i:06d}.png')
    bpy.ops.render.render(write_still=True)
    print(f'AVERO frame {i} {mode}',flush=True)
