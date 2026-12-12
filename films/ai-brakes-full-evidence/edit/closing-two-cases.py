"""Approved closing motif: two actual filed covers part to reveal a real phone.
Keep proposal distinguished from experiment; no fake software interface."""
from pathlib import Path
import math
import bpy

def build(source_root, style, span, media_frames):
    if media_frames<330:raise ValueError('Need enough real closing phone footage')
    A=Path(source_root)
    G,Q,T,L=map(style.get,('group','quad','type','rule'))
    g=G('Closed evidence, open question')
    Q('same dark gradient as opener',16.65,9.5,0,0,-.8,style['base'],g)
    def material(name):
        p=A/name
        if not p.is_file():raise FileNotFoundError(p)
        src=bpy.data.images.load(str(p),check_existing=True)
        m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;nd=nt.nodes;nd.clear()
        e=nd.new('ShaderNodeEmission');im=nd.new('ShaderNodeTexImage');im.image=src
        out=nd.new('ShaderNodeOutputMaterial')
        nt.links.new(im.outputs['Color'],e.inputs[0]);nt.links.new(e.outputs[0],out.inputs[0])
        return m,im,src
    def doc(name,turn):
        p=G(name,g);p.rotation_euler.z=turn;p.location.y=-1.38
        m,_,i=material(name)
        w,h=6.56,6.56*i.size[1]/i.size[0]
        if h>4.35:w*=4.35/h;h=4.35
        for amount in range(10,0,-1):
            Q('contact shadow',w+.032*amount,h+.023*amount,.015*amount,-.018*amount,-.011*amount,'deep',p)
        Q('matte filing',w,h,0,0,.18,m,p)
        return p
    left=doc('source-federal-complaint-caption.png',.080)
    right=doc('source-state-complaint-caption.png',-.079)
    m,texture,i=material('phone-946147-cfr.mp4');assert i.source=='MOVIE'
    texture.image_user.frame_duration=media_frames
    texture.image_user.frame_start=span[0]+1
    texture.image_user.frame_offset=0
    texture.image_user.use_auto_refresh=True
    assert span[1]-span[0]<=media_frames
    w=7.65
    phone=Q('real phone, illustrative footage only',w,w*i.size[1]/i.size[0],0,-.77,.23,m,g)
    t1=T('14 DAYS',-7.12,2.50,.72,'white',g,f='s')
    t2=T('60–90 DAYS',7.10,2.50,.72,'amber',g,f='s',align='RIGHT')
    T('ANTHROPIC EXPERIMENT',-7.09,1.91,.25,'paper',g)
    T('POLICY PROPOSAL',7.10,1.91,.25,'paper',g,align='RIGHT')
    T('Both concern model-assisted capabilities research.',0,1.43,.30,'white',g,align='CENTER')
    T('ILLUSTRATIVE FOOTAGE  /  Carlos Arribas · Pexels',0,-3.69,.251,'edge',g,align='CENTER')
    # Identical linear day scale, separated from the image to avoid a faux device UI.
    x=-6.93;w=13.86
    L(x,-4.04,x+w,-4.04,g,'slate',.019)
    L(x,-4.04,x+w*14/90,-4.04,g,'white',.034)
    L(x+w*60/90,-4.04,x+w,-4.04,g,'amber',.036)
    def walk(o,on):
        o.hide_render=not on
        for c in o.children:walk(c,on)
    def ease(p):v=max(0,min(1,p));return v*v*(3-2*v)
    def select(key, global_frame):
        on=key in ('117_follow_up','118_end');walk(g,on)
        if on:
            texture.image_user.frame_offset=-max(0,global_frame-(span[1]-25))
            p=(global_frame-span[0])/max(1,span[1]-span[0]-1)
            q=ease(p*1.72)
            left.location.x=-3.71-2.67*q;right.location.x=3.71+2.67*q
            left.location.z=.5;right.location.z=.52
            phone.location.y=-.83+.08*q;phone.scale=(.96+.04*q,.96+.04*q,1)
        return on
    return select
