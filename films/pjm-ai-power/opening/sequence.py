"""Render only the assigned contiguous frames in Blender. The timeline comes from reviewed speech."""
import bpy, json, math, os, sys, subprocess
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import art
MEDIA=art.MEDIA

def clamp(x):return min(1,max(0,x))
def ease(x):
    x=clamp(x);return x*x*(3-2*x)
def put(name,words,point,size=.43,color='white',weight='Medium'):
    return art.text(words,point,size,art.emit(name,color),weight)
def label(txt,color='white'):
    # Inset caption carries place/provenance, with local contrast behind the lettering.
    plate=art.slab('Location caption',(-3.58,-3.27,.55),(5.63,.65,.04),art.emit('Location base','19232B'),.02)
    put('Caption lettering',txt,(-6.20,-3.39,.60),.365,color)
def flatcam():return art.camera((0,0,14),(0,0,0),14)
def get_word_frame(key):return schedule['anchors'][key]
def ribbon(x):
    art.line([(-6,-1.05,.14),(x,-1.05,.14)],art.emit('Active date underline','coral'),.036)

def still_image(name,path,width,xyz=(0,0,0)):
    o=art.plane_image(path,width,xyz);o.name=name;return o

def build(shot, first, last):
    name=shot['id'];s=art.prepare();s.render.threads_mode='FIXED';s.render.threads=4
    s.cycles.samples=14;s.cycles.use_denoising=os.environ.get('PJM_NO_DENOISE') != '1'
    def motion(fn):return fn
    if name=='rack':
        art.rack();cam=s.camera
        def motion(f,p):
            cam.location.x=-.12+ease(p)*.12;cam.data.ortho_scale=13.55+ease(p)*.4
            for ob in bpy.data.objects:
                if ob.name.startswith(('RACK CABLING','Detail leader','Inset annotation')):
                    ob.hide_render=f<get_word_frame('center')
    elif name in ('meter','meter-return'):
        flatcam(); base=art.mat('Warm wall','paper',.93,.2);art.slab('Painted wall',(0,0,-.085),(30,17,.14),base,.08)
        art.light('Wall daylight',(-5,5,8),650,7,(0,0,0))
        photo=still_image('Ewing residential meter',MEDIA/'meter.png',10.4,(2.7,.35,.04))
        dark=art.mat('Letterpress','pine');x=-6.15
        if name=='meter':
            art.text('kWh',(x,0.15,.12),1.48,dark,extrude=.008)
            art.text('Energy used',(x,-.59,.12),.50,dark,'Medium')
        else:
            art.text('One meter',(x,1.09,.12),.91,dark,extrude=.013)
            art.text('Energy used',(x,.24,.12),.51,dark,'Medium')
        art.text('Residential meter', (x,-2.60,.12),.38,dark,'Medium')
        art.text('Ewing, New Jersey', (x,-3.08,.12),.34,dark,'Regular')
        art.text('Famartin  /  CC BY-SA 4.0', (x,-3.51,.12),.27,dark,'Regular')
        def motion(f,p):
            # Approach the glass dial, holding its screen position as the scale changes.
            scale=1+.065*ease(p);photo.scale.x=10.4*scale;photo.scale.y=10.4*(4032/3024)*scale
            photo.location.y=.35+.17*ease(p)
    elif name=='street':
        flatcam()
        photo=still_image('Residential neighborhood',MEDIA/'street.jpg',14.6)
        label('Haddonfield, NJ  /  Famartin')
        def motion(f,p):
            photo.location.x=.15-.29*ease(p)
    elif name=='report':
        flatcam();art.slab('Desk',(0,0,-.55),(30,20,.7),art.mat('Textured lilac tabletop','lavender',.65,.18),.08)
        cover=still_image('PJM planning report, original cover',ROOT/'media/pjm-cover.png',7.8,(2.52,.19,.12))
        cover.rotation_euler.z=math.radians(-6.0)
        ink=art.mat('Stationery ink','ink')
        art.text('PJM',(-6.02,1.12,.1),1.43,art.mat('Cobalt mark','cobalt'),extrude=.02)
        art.text('Grid operator',(-6.01,.3,.1),.52,ink,'Medium')
        art.text('2029/2030',(-6.01,-1.86,.1),.56,ink,'SemiBold')
        art.text('Planning report',(-6.01,-2.49,.1),.39,ink,'Regular')
        art.light('Window left',(-5,4,9),1300,5,(0,0,0))
        def motion(f,p):
            cover.location.y=.22+.11*ease(p);cover.rotation_euler.z=math.radians(-7+1.8*ease(p))
    elif name=='paper':
        art.paper();c=s.camera;tab=bpy.data.objects['Translucent peeled proof strip']
        def motion(f,p):
            c.location.y=-2.69+.12*ease(p);c.data.ortho_scale=13.38-.17*ease(p)
            tab.scale.x=.001+.999*ease((f-get_word_frame('deadline')+3)/12)
    elif name=='relief':
        art.relief();blocks=[bpy.data.objects['Delivery month '+str(i+1)] for i in range(12)]
        starting=[b.location.z for b in blocks]
        def motion(f,p):
            for i,(b,z) in enumerate(zip(blocks,starting)):
                b.location.z=z+.21*math.sin(math.pi*clamp((f-get_word_frame('june')-i*1.5)/16))
    elif name=='hidden':
        flatcam();photo=still_image('Dial glass, unretouched',MEDIA/'meter.png',19,(0,.75,0))
        label('Meter detail  /  Ewing, NJ')
        def motion(f,p):
            photo.location.y=.75-.24*ease(p);photo.location.x=.33*ease(p)
    elif name in ('fire','power','hydro','flyer','wide'):
        c=flatcam()
        caption={'fire':'Shaw Fire Department, SC','power':'Grid equipment  /  Fort Carson, CO','hydro':'Keystone Dam  /  Oklahoma','flyer':'Illustration  /  Flyer supercomputer','wide':'Illustration  /  Keystone Dam, OK'}[name]
        if name in ('power','hydro'):caption='Illustration  /  '+('Fort Carson, CO' if name=='power' else 'Keystone Dam, OK')
        label(caption)
        start_sec={'fire':10.3,'power':.15,'hydro':10.2,'flyer':71.5,'wide':47.8}[name]
        if name=='fire' and (last-first+1)/30>10:raise ValueError('Firehouse excerpt exceeds intended shot hold')
        frames_dir=Path(os.environ['PJM_OUTPUT'])/('src-'+name)
        frames_dir.mkdir(parents=True,exist_ok=True)
        # Decode only our assigned overlap, with PTS referenced to the original.
        source_pos=start_sec+(first-shot['start'])/30
        subprocess.run(['ffmpeg','-v','error','-threads','2','-ss',f'{source_pos:.9f}','-i',str(MEDIA/(('hydro' if name=='wide' else name)+'.mp4')),
           '-an','-vf','fps=30,scale=1920:1080','-frames:v',str(last-first+1),'-threads','2','-start_number',str(first),str(frames_dir/'%06d.jpg')],check=True)
        photo=still_image('Source movie frame',frames_dir/(f'{first:06d}.jpg'),14)
        texture=next(n for n in photo.active_material.node_tree.nodes if n.type=='TEX_IMAGE')
        def motion(f,p):
            texture.image.filepath=str(frames_dir/(f'{f:06d}.jpg'));texture.image.reload()
    elif name=='question':
        flatcam();s.world.node_tree.nodes['Background'].inputs[1].default_value=.45
        art.slab('Deep cobalt display',(0,0,-.36),(25,15,.5),art.mat('Mineral cobalt','244FE5',.66,.12),.04)
        # Two separately bounded extruded chambers give the final contrast a physical shape.
        white=art.mat('Cold white print','F0F5FF',.45)
        art.text('Energy',(-5.88,1.73,.02),1.27,white,extrude=.029)
        art.text('used at one meter',(-5.85,1.02,.02),.51,white,'Regular')
        art.line([(-5.82,.40,.03),(5.80,.40,.03)],art.mat('Cut seam','B4CCFF'),.018)
        word=art.text('Capacity',(-5.9,-1.25,.02),1.54,art.mat('Chartreuse print','lime'),extrude=.048)
        art.text('ready for everyone at peak demand',(-5.86,-2.22,.02),.57,white,'Medium')
        art.light('Oblique daylight',(-4.5,3,8),1040,5,(0,0,0));art.light('Return',(6,1,5),500,4,(0,0,0))
        def motion(f,p):
            word.location.z=.02+.08*ease(p)
    else:raise ValueError(name)
    if name in ('fire','hydro','power','flyer','wide','rack','hidden','street'):
        s.cycles.samples=1;s.cycles.use_denoising=False
    return s,motion

if __name__=='__main__':
    params=sys.argv[sys.argv.index('--')+1:]
    start,end=map(int,params[:2]);schedule=json.loads(Path(params[2]).read_text())
    output=Path(os.environ['PJM_OUTPUT']);output.mkdir(parents=True,exist_ok=True)
    for shot in schedule['shots']:
        first=max(start,shot['start']);last=min(end,shot['end']-1)
        if last<first:continue
        s,motion=build(shot,first,last)
        for f in range(first,last+1):
            progress=(f-shot['start'])/max(1,shot['end']-shot['start']-1)
            motion(f,progress);s.render.filepath=str(output/f'f{f:06d}.png')
            bpy.ops.render.render(write_still=True)
            if not Path(s.render.filepath).is_file():raise RuntimeError(s.render.filepath)
            print('PJM_FRAME',f,shot['id'],flush=True)
