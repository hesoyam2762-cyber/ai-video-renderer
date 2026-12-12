"""One brief federal procedural update, intended for the federal evidence chapter only.
It displays genuine filed PDF metadata outside any attorney contact blocks.
Blender renderer supplied by the approved 20-range workflow.
"""
from pathlib import Path
import math
import bpy

def build(source_root, style):
    A=Path(source_root)
    # Values refer to the real 58–61 filed first-page headers. No speculative hearing status.
    files=[A/f'court-dkt-{k}-filed.png' for k in range(58,62)]
    for p in files:
        if not p.is_file(): raise FileNotFoundError(p)
    g=style['group']('Docket 58–61 / federal only')
    plane,make_text,stroke=style['quad'],style['type'],style['rule']
    plane('blue evidence wall',16.65,9.5,0,0,-.8,style['base'],g)
    make_text('DECEMBER 11, 2026  /  FEDERAL CASE',-7.15,3.54,.27,'edge',g)
    make_text('Four motions to dismiss filed',-7.15,2.50,.74,'white',g,f='s')
    make_text('A motion is not a ruling.',-7.12,-3.22,.42,'paper',g,f='m')
    marks=[]
    for i,(name,p) in enumerate(zip(['Anthropic','OpenAI','Google','SpaceXAI'],files)):
        y=1.38-i*.94
        row=style['group'](name,g)
        stroke(-7.12,y-.42,7.11,y-.42,row,'slate',.016)
        make_text(name,-7.12,y-.10,.37,'white',row,f='s')
        im=bpy.data.images.load(str(p),check_existing=True)
        m=bpy.data.materials.new(f'Filed stamp {58+i}');m.use_nodes=True
        nt=m.node_tree;nt.nodes.clear();out=nt.nodes.new('ShaderNodeOutputMaterial')
        em=nt.nodes.new('ShaderNodeEmission');tx=nt.nodes.new('ShaderNodeTexImage');tx.image=im
        nt.links.new(tx.outputs['Color'],em.inputs[0]);nt.links.new(em.outputs[0],out.inputs[0])
        w=8.50
        plane('actual federal CM/ECF header',w,w*im.size[1]/im.size[0],1.46,y+.036,.38,m,row)
        marks.append(stroke(-7.24,y-.32,-7.24,y+.29,row,'amber',.026))
    def select(on,p):
        def walk(obj):
            yield obj
            for child in obj.children: yield from walk(child)
        for obj in walk(g): obj.hide_render=not on
        if not on:return
        # The papers stay in place; a single amber status cue changes once.
        for i,k in enumerate(marks):
            k.hide_render=p<.13
            k.scale.x=max(.001,min(1,(p-.13)*5))
    select(False,0)
    return select
