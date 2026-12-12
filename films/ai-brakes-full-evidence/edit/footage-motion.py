"""Blender picture planes for individually sourced documentary plates.
Stock analogues remain marked, and actual cut intervals are verified from the master schedule.
"""
from pathlib import Path
import math
import textwrap
import bpy

def build(source_root, style, placements, timestamps):
    A=Path(source_root)
    G,Q,T,L=map(style.get,('group','quad','type','rule'))
    shots={}
    keys=('id','file','preceding_source_frame','classification','caption','provenance')
    for row in placements:
        assert all(k in row for k in keys)
        key=row['id']; assert key not in shots and key in timestamps
        p=A/row['file'];assert p.is_file(),p
        plan=timestamps[key];assert 0<=row['preceding_source_frame']
        start=plan['start_frame']+int(row.get('start_offset_frames',0))
        duration=int(row.get('duration_frames',plan['end_frame_exclusive']-start))
        assert plan['start_frame']<=start<start+duration<=plan['end_frame_exclusive'],key
        source=bpy.data.images.load(str(p),check_existing=True)
        assert source.source=='MOVIE' and source.size[0]>0
        # Prepared 30fps CFR media has frame indices synchronized with the master.
        g=G(key+' / source footage')
        fullscreen=row.get('composition','full')=='full'
        Q('shadow base',16.65,9.5,0,0,-.8,style['base'],g)
        m=bpy.data.materials.new(str(p));m.use_nodes=True;n=m.node_tree.nodes;n.clear()
        e=n.new('ShaderNodeEmission');im=n.new('ShaderNodeTexImage');im.image=source
        o=n.new('ShaderNodeOutputMaterial')
        m.node_tree.links.new(im.outputs['Color'],e.inputs[0]);m.node_tree.links.new(e.outputs[0],o.inputs[0])
        im.image_user.frame_duration=row['source_frames'];im.image_user.frame_start=start+1
        im.image_user.frame_offset=row['preceding_source_frame']
        im.image_user.use_cyclic=False; im.image_user.use_auto_refresh=True
        aspect=source.size[0]/source.size[1]
        w=max(16.03,9.03*aspect) if fullscreen else min(9.2,5.45*aspect)
        assert row['preceding_source_frame']+duration<=row['source_frames'],key
        plane=Q('real original moving image',w,w/aspect,0 if fullscreen else 3.17,.23 if fullscreen else .02,.38,m,g)
        if fullscreen:
            Q('navy attribution band',16,.78,0,-4.14,.62,'deep',g)
            T(row['provenance'],-7.12,-4.22,.245,'white',g,f='m')
            if row['caption']:
                Q('context band',16,.74,0,4.11,.63,'deep',g)
                T(row['caption'],-7.12,3.98,.275,'white',g,f='m')
        else:
            T(row['classification'].upper(),-7.12,3.52,.23,'edge',g)
            # Keep documentary callouts to the left of the moving source plate.
            # The film starts near x=-1.43; this gives a genuine gutter at phone size.
            lines=textwrap.fill(row['caption'],width=20,break_long_words=False,break_on_hyphens=False)
            caption=T(lines,-7.12,2.38,.49,'white',g,f='s')
            bpy.context.view_layer.update()
            if caption.dimensions.x>5.28:
                caption.data.size*=5.28/caption.dimensions.x
            T(row['provenance'],.03,-3.38,.245,'paper',g,f='r')
            L(-7.12,-.71,-4.38,-.71,g,'amber',.022)
        if row['classification']=='illustration':
            assert 'ILLUSTRATION' in row['provenance'].upper()
        else:
            assert row['classification'] in ('official_archive','location_archive')
        shots[key]=(g,plane,row)
    def vis(o,y):
        o.hide_render=not y
        for c in o.children:vis(c,y)
    def select(key,p):
        for other,(g,_,_) in shots.items():vis(g,other==key)
        if key not in shots:return False
        _,plane,r=shots[key]
        if r.get('micro_zoom'):
            s=1+float(r['micro_zoom'])*max(0,min(1,p));plane.scale.x=s;plane.scale.y=s
        return True
    return select
