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
    lamp('Violet fill',(5.8,-1.7,4.1),390,4,'lilac')
def photo(path):
    img=bpy.data.images.load(str(path));mat=bpy.data.materials.new('Camera plate');mat.use_nodes=True
    nd=mat.node_tree.nodes;nd.clear();tex=nd.new('ShaderNodeTexImage');tex.image=img
    em=nd.new('ShaderNodeEmission');out=nd.new('ShaderNodeOutputMaterial')
    mat.node_tree.links.new(tex.outputs['Color'],em.inputs['Color']);mat.node_tree.links.new(em.outputs[0],out.inputs['Surface'])
    bpy.ops.mesh.primitive_plane_add(size=2,location=(0,0,-.8));p=bpy.context.object
    p.scale=(8,4.5,1);p.data.materials.append(mat)

def align_to_phone(o, parent):
    o.parent=parent
    return o

if KEY=='live':
    photo(MEDIA/'laundry.jpg')
    scene_light()
    # Editorial split, not an object pretending to be in the stock photo.
    # A true right-hand cylindrical handset rests on a separate physical,
    # frosted tabletop. Let the crisp separating blade run to the edge of frame.
    block('Right reconstruction tabletop', (5.00,0,-.34),(7.83,10.05,.79),'lilac',.07)
    block('Physical edge at split', (1.11,0,.053),(.10,10,.065),'cobalt',.02)
    rig=bpy.data.objects.new('Handset lying on right inset surface',None);SC.collection.objects.link(rig)
    rig.location=(4.79,-.67,.08);rig.rotation_euler.z=-.141
    for o in [
        block('Black glass-edge housing',(0,0,.05),(4.57,5.67,.30),'plum',.16),
        block('Matte pale handset backing',(0,.05,.22),(4.30,5.38,.10),'paper',.125),
        block('Field selection only',(0,-.08,.31),(4.00,1.31,.045),'cobalt',.085),
        block('Top lens notch',(0,2.50,.31),(.78,.12,.02),'plum',.03),
        label('DATE OF BIRTH',-1.80,-.23,.39,.45,'paper'),
    ]:align_to_phone(o,rig)
    label('APP RECONSTRUCTION',1.69,3.54,.40,.48,'plum')
    label('Which? / 2023 app test',1.70,2.95,.40,.45,'plum',True)
    block('Live wash disclosure',(-5.41,-3.80,.24),(4.03,.82,.055),'plum',.035)
    label('ILLUSTRATION',-7.12,-3.94,.39,.45,'paper')
elif KEY=='survey':
    lamp('Large overhead window',(-5,5,8),1080,7,'cold')
    lamp('Low side bounce',(6,-3,6),300,5,'lilac')
    block('Ivory powder-coated table',(0,0,-.96),(25,16,.6),'paper',.14)
    block('Ink on source tab',(-3.52,3.53,-.39),(7.96,.79,.53),'plum',.055)
    label('UK ICO  /  JUNE 2026  /  n=2,080',-7.19,3.39,-.06,.43,'paper',True)
    for y,k,name,num,col in [(1.26,97,'Own a smart device','97%','cobalt'),(-1.38,14,'Clearly understand data use','14%','magenta')]:
        label(name,-7.03,y+.59,.28,.53,'plum')
        label(num,4.14,y-.25,.29,1.39,'plum')
        for i in range(10):
            x=-7.02+1.056*i
            ratio=max(0,min(10,k-10*i))/10
            block(name+' negative fraction '+str(i+1),(x+.48,y-.24,-.24),(.97,.80,.55),'lilac',.042)
            if ratio:
                fill=.97*ratio
                block(name+' measured fraction '+str(i+1),(x+fill/2,y-.24,.08),(fill,.80,.36),col,.043)
    block('Separate response label rail',(-2.20,-3.65,-.35),(10.61,.91,.60),'plum',.07)
    label('Same 0–100 scale / separate responses',-7.09,-3.8,.01,.46,'paper',True)
elif KEY=='detail':
    lamp('Key through laundry window',(-5,5,8),1150,5,'cold')
    lamp('Floor reflection',(6,-4,5),390,4,'lilac')
    block('Dark worktop',(0,0,-1.34),(22,18,.4),'plum',.12)
    block('Washer body / white enamel',(-2.91,-.24,-.75),(8.55,7.67,.9),'paper',.29)
    block('Washer side reveal',(-6.98,-.25,-.24),(.32,7.07,.42),'lilac',.08)
    for name,r,w,z,k in [('Hairline on door edge',2.76,.11,-.12,'lilac'),('Actual black rubber door gasket',2.52,.22,.11,'plum'),('Interior door lip',2.34,.12,.25,'cold')]:
        bpy.ops.mesh.primitive_torus_add(major_segments=96,minor_segments=20,location=(-2.97,-.50,z),major_radius=r,minor_radius=w)
        o=bpy.context.object;o.name=name;tint(o,k)
        for q in o.data.polygons:q.use_smooth=True
    bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=2.24,depth=.17,location=(-2.97,-.50,.002))
    tint(bpy.context.object,'pine')
    for radius in (1.42,1.70,2.00,2.11):
        for i in range(28):
            ang=math.tau*i/28
            bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=.037,depth=.031,location=(-2.97+radius*math.cos(ang),-.50+radius*math.sin(ang),.115))
            tint(bpy.context.object,'cold')
    block('Asymmetric door hinge',(-5.58,-.54,.34),(.65,1.04,.44),'plum',.11)
    block('Recessed door handle',(-.41,-.49,.33),(.21,.76,.35),'plum',.08)
    # A knitted textile mass gives the aperture its actual laundry function.
    for i,(dx,dy,k) in enumerate([(0,0,'amber'),(.67,.11,'magenta'),(-.65,.24,'amber'),(.25,.39,'magenta')]):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=14,location=(-3.17+dx,-1.65+dy,.26+i*.10))
        o=bpy.context.object;o.name='Separate cloth fold '+str(i+1);o.scale=(.72,.23,.19);o.rotation_euler.z=-.34+i*.31;tint(o,k)
        for q in o.data.polygons:q.use_smooth=True
    block('Top washer control strip',(-2.95,3.00,-.035),(7.87,.69,.34),'lilac',.09)
    label('WASH CYCLE',-6.64,2.86,.22,.42,'plum')
    for i in range(6):
        block('Unlabeled detergent panel mark '+str(i),(-2.25+.32*i,3.06,.25),(.13,.11,.08),'plum',.03)
    block('Independent app mock-up', (4.62,-.51,-.25),(4.89,5.36,.68),'plum',.23)
    block('Matte phone glass',(4.62,-.52,.15),(4.58,4.99,.27),'lilac',.19)
    block('One illustrated app field',(4.62,-.48,.35),(4.09,1.16,.19),'magenta',.08)
    label('APP EXAMPLE',2.72,.81,.54,.48,'plum')
    label('DATE OF BIRTH',2.61,-.65,.56,.47,'paper')
    label('ILLUSTRATION',2.65,-2.14,.55,.44,'plum')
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
