"""Three original static look studies. No local render. GitHub renders only with --render."""
import bpy, math, sys, os
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view

args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
KEY=args[0] if args else 'live'
MEDIA=Path(os.environ.get('AVERO_STUDY_MEDIA','.'))
FONT=Path(os.environ.get('AVERO_STUDY_FONT','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
FONT_OBJ=bpy.data.fonts.load(str(FONT))
FONT_REG=bpy.data.fonts.load(str(Path(os.environ.get('AVERO_STUDY_FONT_REG',str(FONT)))))
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
SC=bpy.context.scene
SC.render.engine='CYCLES';SC.cycles.samples=6;SC.cycles.use_denoising=False
SC.render.resolution_x=1920;SC.render.resolution_y=1080;SC.render.resolution_percentage=100
SC.view_settings.view_transform='AgX';SC.world.color=(.055,.052,.065)
bpy.ops.object.camera_add(location=(0,0,20));cam=bpy.context.object
cam.data.type='ORTHO';cam.data.ortho_scale=16;SC.camera=cam
COLORS={'paper':'F3F4F8','lilac':'BDB1F4','cobalt':'3658EE','plum':'171625','magenta':'C92F65','lime':'E1F05B','amber':'FFBC45','mint':'A9E9CC','pine':'14342E','cold':'F0F5FF'}
def rgb(c):
    c=COLORS.get(c,c)
    def f(x): return x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4
    return tuple(f(int(c[i:i+2],16)/255) for i in (0,2,4))
def mat(name,c,rough=.45,met=0,emit=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes.get('Principled BSDF')
    n.inputs['Base Color'].default_value=(*rgb(c),1);n.inputs['Roughness'].default_value=rough;n.inputs['Metallic'].default_value=met
    if emit:n.inputs['Emission Color'].default_value=(*rgb(c),1);n.inputs['Emission Strength'].default_value=emit
    return m
MAT={k:mat(k,k) for k in COLORS}
TXT={}
def tint(o,k):o.data.materials.append(MAT[k]);return o
def block(name,xyz,size,k,bevel=.04):
    bpy.ops.mesh.primitive_cube_add(size=1,location=xyz);o=bpy.context.object;o.name=name;o.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bevel:
        b=o.modifiers.new('Material edge','BEVEL');b.width=bevel;b.segments=3
        o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return tint(o,k)
def label(value,x,y,z,size,color='cold',regular=False):
    c=bpy.data.curves.new(value,'FONT');c.body=value;c.font=FONT_REG if regular else FONT_OBJ;c.size=size
    o=bpy.data.objects.new(value,c);SC.collection.objects.link(o);o.location=(x,y,z)
    if color not in TXT:TXT[color]=mat('Ink '+color,color,emit=.8)
    o.data.materials.append(TXT[color]);return o
def lamp(name,xyz,power,size,color):
    d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=rgb(color)
    o=bpy.data.objects.new(name,d);SC.collection.objects.link(o);o.location=xyz;return o
def scene_light():
    lamp('Soft key',(-4.3,3.8,7.4),990,7,'cold')
    lamp('Warm rake',(5.8,-1.7,4.1),610,3,'amber')
def photo(path):
    img=bpy.data.images.load(str(path));mat=bpy.data.materials.new('Camera plate');mat.use_nodes=True
    nd=mat.node_tree.nodes;nd.clear();tex=nd.new('ShaderNodeTexImage');tex.image=img
    em=nd.new('ShaderNodeEmission');out=nd.new('ShaderNodeOutputMaterial')
    mat.node_tree.links.new(tex.outputs['Color'],em.inputs['Color']);mat.node_tree.links.new(em.outputs[0],out.inputs['Surface'])
    bpy.ops.mesh.primitive_plane_add(size=2,location=(0,0,-.8));p=bpy.context.object
    p.scale=(8,4.5,1);p.data.materials.append(mat)

if KEY=='live':
    photo(MEDIA/'laundry.jpg')
    scene_light()
    # The target point is on the handset, not the washer drum; the graphic is not the actual app UI.
    body=block('Phone edge',(4.8,.5,.5),(3.1,5.6,.2),'plum',.17);body.rotation_euler.z=-.12
    screen=block('Frosted screen',(4.79,.54,.67),(2.81,5.2,.09),'lilac',.12);screen.rotation_euler.z=-.12
    band=block('Birth date input',(4.8,.18,.77),(2.38,.66,.06),'cobalt',.07);band.rotation_euler.z=-.12
    label('APP SETUP',3.65,2.1,.86,.27,'plum')
    label('DATE OF BIRTH',3.65,.10,.9,.217,'paper')
    label('NOT THE DRUM',3.63,-1.14,.86,.22,'plum')
    block('Footage disclosure field',(-5.75,-3.93,.2),(3.8,.44,.03),'plum',.02)
    label('ILLUSTRATION / LAUNDRY',-7.5,-4.0,.29,.19)
    label('RECONSTRUCTION',3.06,-3.94,.76,.19)
elif KEY=='survey':
    scene_light();block('Tactile lilac ground',(0,0,-1),(27,20,.55),'plum',.3)
    label('WHAT DO WE KNOW?',-7.1,3.18,.4,.55)
    label('UK ICO SURVEY / JUNE 2026',-7.08,2.64,.42,.25,'lilac',True)
    # Two equal scales with a fixed reading direction. They do not imply overlapping individuals.
    for y,k,name,num,col in [(1.26,97,'OWN A SMART DEVICE','97%','cobalt'),(-1.3,14,'CLEARLY UNDERSTAND DATA USE','14%','lime')]:
        block(name+' platform',(-1.26,y-.27,-.11),(11.74,1.05,.46),'lilac',.09)
        label(name,-6.95,y+.48,.53,.26,'paper')
        label(num,4.98,y-.05,.68,.82,col)
        for i in range(100):
            block(name+' unit '+str(i+1),(-7+.115*i,y-.23,.16),(.080,.47,.35),col if i<k else 'plum',.022)
    label('SAME SCALE / SEPARATE SURVEY RESPONSES',-7.1,-3.58,.44,.225,'lilac',True)
elif KEY=='detail':
    scene_light();block('Deep aubergine tabletop',(0,0,-1),(25,16,.47),'plum',.2)
    # Original illustrative appliance assembly rather than a clone of a particular product.
    for name,r,w,z,k in [('Outer housing',3.04,.36,-.03,'cobalt'),('Door seal',2.57,.14,.30,'plum'),('Cold inner rim',2.38,.11,.44,'lilac')]:
        bpy.ops.mesh.primitive_torus_add(major_segments=96,minor_segments=20,location=(-2.04,-.15,z),major_radius=r,minor_radius=w)
        o=bpy.context.object;o.name=name;tint(o,k)
        for p in o.data.polygons:p.use_smooth=True
    bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=2.2,depth=.17,location=(-2.04,-.15,.11))
    tint(bpy.context.object,'pine')
    for radius in (1.45,1.82,2.0):
        for i in range(24):
            ang=math.tau*i/24
            bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=.037,depth=.035,location=(-2.04+radius*math.cos(ang),-.15+radius*math.sin(ang),.235))
            tint(bpy.context.object,'plum')
    block('App approval strip',(4.0,.68,.47),(3.82,2.77,.25),'lilac',.12)
    label('WASH CYCLE',2.39,1.25,.78,.26,'plum')
    label('≠',3.52,.41,.8,.58,'cobalt')
    label('DATA CONSENT',2.4,-.23,.8,.28,'plum')
    label('ILLUSTRATION',2.18,-1.48,.65,.22,'lilac')
else:raise SystemExit('Unknown study key')
bpy.context.view_layer.update()
for o in bpy.data.objects:
    if o.type=='FONT':
        for co in o.bound_box:
            p=world_to_camera_view(SC,cam,o.matrix_world@__import__('mathutils').Vector(co))
            assert .025<p.x<.978 and .025<p.y<.978,(o.name,tuple(p))
print(KEY,'geometry checked',sum(o.type=='FONT' for o in bpy.data.objects),'visible text bounds')
if '--render' in args:
    assert os.environ.get('GITHUB_ACTIONS')=='true','No local rendering'
    SC.render.image_settings.file_format='PNG'
    SC.render.filepath=str(Path(os.environ['AVERO_STUDY_OUTPUT']).resolve())
    bpy.ops.render.render(write_still=True)
