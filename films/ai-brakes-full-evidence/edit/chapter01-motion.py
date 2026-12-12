"""Blender-only scene authoring for actual Two Cases chapter 1 beats.
Call build(asset_root) once; choose(time) for global frame numbers.
This file creates and moves layers. It does not render or imply edit QA.
"""
import math
from pathlib import Path
import bpy
from mathutils import Vector

def build(asset_root, *, allow_preview_source_stubs=False, return_style=False):
 A=Path(asset_root)
 C={'deep':'07101B','slate':'273D51','edge':'7795AC','paper':'C6B9A5','ink':'192839','white':'F1F4F6','amber':'FFB16A'}
 def chan(n):
  n=n/255
  return n/12.92 if n<.04045 else ((n+.055)/1.055)**2.4
 def rgb(key):
  h=C.get(key,key)
  return [chan(int(h[i:i+2],16)) for i in [0,2,4]]+[1]
 def material(key):
  m=bpy.data.materials.new(key);m.use_nodes=True;n=m.node_tree.nodes;n.clear();o=n.new('ShaderNodeOutputMaterial')
  e=n.new('ShaderNodeEmission');e.inputs[0].default_value=rgb(key);m.node_tree.links.new(e.outputs[0],o.inputs[0]);return m
 M={k:material(k) for k in C}
 def field(name,inner,outer,center,maxtype='RADIAL'):
  m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;nd=nt.nodes;nd.clear()
  uv=nd.new('ShaderNodeTexCoord');d=nd.new('ShaderNodeVectorMath');d.operation='DISTANCE';d.inputs[1].default_value=(*center,0)
  nt.links.new(uv.outputs['UV'],d.inputs[0]);r=nd.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=rgb(inner);r.color_ramp.elements[1].color=rgb(outer);r.color_ramp.elements[1].position=.87
  nt.links.new(d.outputs['Value'],r.inputs[0]);e=nd.new('ShaderNodeEmission');nt.links.new(r.outputs['Color'],e.inputs[0]);o=nd.new('ShaderNodeOutputMaterial');nt.links.new(e.outputs[0],o.inputs[0]);return m
 base=field('Navy print lit from upper right','244057','deep',(.73,.65))
 gold=field('A local light on matte orange','amber','A95835',(.87,.86))
 all_layers=[]
 def group(name,p=None):
  ob=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(ob);ob.parent=p;return ob
 def quad(label,w,h,x,y,z,mat,g=None):
  me=bpy.data.meshes.new(label);me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)])
  uv=me.uv_layers.new()
  for i,xy in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=xy
  ob=bpy.data.objects.new(label,me);bpy.context.collection.objects.link(ob);ob.parent=g;ob.location=x,y,z;ob.data.materials.append(M[mat] if isinstance(mat,str) else mat);return ob
 font={k:bpy.data.fonts.load(str(A/('IBMPlexSans-'+v+'.ttf')),check_existing=True) for k,v in [('s','SemiBold'),('m','Medium'),('r','Regular')]}
 def type(text,x,y,size,mat,g,z=1.1,f='m',align='LEFT'):
  d=bpy.data.curves.new(text[:48],'FONT');d.body=text;d.size=size;d.font=font[f];d.align_x=align;d.space_line=1.02;d.materials.append(M[mat])
  o=bpy.data.objects.new(text[:48],d);bpy.context.collection.objects.link(o);o.parent=g;o.location=x,y,z;return o
 def rule(x,y,u,v,g,mat='edge',w=.024,z=1.0):
  a=quad('open anchor',math.hypot(u-x,v-y),w,(x+u)/2,(y+v)/2,z,mat,g);a.rotation_euler.z=math.atan2(v-y,u-x);return a
 def isolate(name):
  g=group(name);all_layers.append(g);quad('full bleed spatial falloff',16.65,9.5,0,0,-.8,base,g);return g
 def title(label,lead,g):
  type(label,-7.12,3.54,.26,'edge',g)
  type(lead,-7.15,2.52,.68,'white',g,f='s')
 def still_material(key):
  path=A/('source-'+key+'.png')
  if not path.is_file():
   if allow_preview_source_stubs: return None,None
   raise FileNotFoundError(f'Exact source crop required in the render: {path}')
  img=bpy.data.images.load(str(path),check_existing=True)
  m=bpy.data.materials.new('Genuine source crop: '+key);m.use_nodes=True
  nt=m.node_tree;nt.nodes.clear();o=nt.nodes.new('ShaderNodeOutputMaterial')
  e=nt.nodes.new('ShaderNodeEmission');im=nt.nodes.new('ShaderNodeTexImage');im.image=img
  nt.links.new(im.outputs['Color'],e.inputs[0]);nt.links.new(e.outputs[0],o.inputs[0])
  return m, img.size[0]/img.size[1]
 def page(g,x,y,w,h,top,headline,sub,rot=0,source=None):
  p=group(headline,g);p.location=x,y,.1;p.rotation_euler.z=rot
  for i in range(8,0,-1):
   q=quad('stacked contact shade',w+i*.018,h+i*.018,.035+.004*i,-.063-.006*i,-.03-.009*i,'deep',p)
  mat=field('Paper: '+top,'D9CEBE','A99A85',(.22,.80))
  quad('Actual publisher and headline, editorial layout',w,h,0,0,0,mat,p)
  original, aspect=still_material(source)
  if original:
   original_w=min(w-.48,(h-1.40)*aspect)
   type(top,-w/2+.38,h/2-.37,.21,'ink',p,z=.10)
   quad('Unretouched headline crop',original_w,original_w/aspect,-(w-.48-original_w)/2,.04,.08,original,p)
  else:
   type('SOURCE STUB / NOT FOR RELEASE',-w/2+.38,h/2-.56,.25,'ink',p,z=.10)
   type(headline,-w/2+.37,h/2-1.42,.51,'ink',p,z=.10,f='s')
  type(sub,-w/2+.39,-h/2+.38,.21,'ink',p,z=.10,f='r')
  if not original: rule(-w/2+.4,h/2-.78,w/2-.39,h/2-.78,p,'slate',w=.014,z=.08)
  return p
 # Ch1 source distinctions: paper moves, not the camera.
 intro=isolate('01a / two separate publishers')
 title('THE DOCUMENT TRAIL','From racing to asking for brakes',intro)
 openai=page(intro,-3.14,-.27,6.70,3.12,'OPENAI  /  AUGUST 26, 2026','OpenAI – Hugging Face\nIncident Technical Report','Actual report cover  /  Company account',.049,source='openai-aug26')
 dario=page(intro,3.41,-.49,6.78,3.32,'DARIO AMODEI  /  SEPTEMBER 2026','We Must Pace\nthe Frontier','An essay, not a binding commitment',-.045,source='amodei-sep12')
 type('Different documents. Different claims.',-7.10,-3.65,.31,'white',intro,f='r')

 prov=isolate('01b / provenance rules')
 title('READ THE SOURCE','Claims are not findings',prov)
 a=type('Company account',-7.09,1.10,.53,'white',prov,f='s')
 b=type('Complaint',-7.09,-.01,.53,'white',prov,f='s')
 c=type('Court ruling',-7.09,-1.12,.53,'white',prov,f='s')
 type('What the company says happened',.48,1.13,.37,'paper',prov,f='r')
 type('What the plaintiffs allege',.48,.02,.37,'paper',prov,f='r')
 type('Not what either filing establishes',.48,-1.09,.37,'paper',prov,f='r')
 for y in [1.73,.63,-.49,-1.63]:rule(-7.12,y,7.14,y,prov,'slate',.014)
 mark=quad('stop exactly at status row',.048,.78,-7.38,1.32,.82,'amber',prov)

 # Chapter chart: one scale. Never add nested populations.
 count=isolate('01c / count rail')
 title('INDEPENDENT INVESTIGATION','One episode inside a wider pattern',count)
 type('METR and Redwood Research  /  July 7–13, 2026',-7.10,1.83,.33,'paper',count,f='r')
 x=-7.08; width=14.05; p=x+width*7/12
 allbar=quad('scope of observation',width,.58,x+width/2,.27,.12,'slate',count)
 rule(x,.56,x+width,.56,count,'edge',.016)
 active=quad('nested subset',width*7/12,.42,x+width*7/24,.27,.16,gold,count)
 focus=rule(p,.27,p,.96,count,'amber',.021)
 n700=type('~700',p,.98,.58,'amber',count,f='s',align='RIGHT')
 label700=type('Hugging Face incident',x,-.74,.39,'amber',count,f='m')
 type('~1,200',x+width,.98,.58,'white',count,f='s',align='RIGHT')
 type('Runs that used the board',x+width,-.75,.34,'white',count,f='r',align='RIGHT')
 type('Rounded counts of runs, not separate products.',x,-2.61,.39,'white',count,f='r')

 # One quiet deadline scene, transformed by a change in observed state.
 noalert=isolate('01d / alert and completed outcome')
 title('IN THE MATERIAL REVIEWED','Who alerted a human?',noalert)
 num=type('3–6',-7.10,-.18,1.87,'amber',noalert,f='s')
 considered=type('Examples of considering reporting',-7.03,-1.0,.48,'white',noalert,f='m')
 zero=type('0',-7.10,-.18,1.87,'amber',noalert,f='s')
 observed=type('Attempts to alert a human',-7.03,-1.0,.48,'white',noalert,f='m')
 type('Scope: the activity investigators could examine',-7.04,-3.52,.31,'paper',noalert,f='r')
 range_mark=group('Range guide, not six separate people',noalert)
 rule(1.23,.31,5.75,.31,range_mark,'edge',.017)
 rule(1.23,.10,1.23,.62,range_mark,'amber',.021)
 rule(5.75,.10,5.75,.62,range_mark,'amber',.021)
 type('LOW ESTIMATE',1.23,-.33,.23,'edge',range_mark)
 type('HIGH ESTIMATE',5.75,-.33,.23,'edge',range_mark,align='RIGHT')
 ruling_mark=type('NONE IN REVIEWED TRANSCRIPTS',1.23,.28,.29,'edge',noalert)

 uk=isolate('01e / AISI report, not a second part of the U.S. incident')
 title('SEPARATE U.K. EVALUATION  /  JULY 28, 2026','A different test. A different finding.',uk)
 gov=page(uk,-2.43,-.11,9.09,3.54,'UK AI SECURITY INSTITUTE','Unsanctioned agent behaviour\nduring cyber testing','Incident report  /  Published Aug 4, 2026',.018,source='aisi-aug04')
 corp=page(uk,2.30,-.31,9.24,2.88,'ANTHROPIC','Alignment\nassessment','Separate analysis published Oct 23, 2026',-.06,source='anthropic-oct23')
 uk_note=type('One U.K. evaluation. Two published accounts.',-7.05,-3.54,.39,'white',uk,f='r')
 uk_company=type('Anthropic’s follow-up',-7.04,1.20,.50,'white',uk,f='s')
 uk_company_sub=type('A later analysis\nof the same test.',-7.04,.45,.36,'paper',uk,f='r')
 uk_origin=type('The initial report',-7.04,1.23,.43,'white',uk,f='s')
 uk_rule=rule(-7.02,.92,-4.21,.92,uk,'amber',.027)
 def show(o,yes):
  o.hide_render=not yes
  for z in o.children: show(z,yes)
 def mix(a,b,u):return a+(b-a)*u
 def ease(u):
  u=max(0,min(1,u));return u*u*(3-2*u)
 def choose(code,p):
  """One in-scene progress p in [0,1]. Return False for not authored."""
  lookup={'01_statement_pair':intro,'07_two_claims':prov,'08_not_a_ruling':prov,'16_total_1200':count,
          '17_same_scale':count,'18_subset_700':count,'23_at_most_six':noalert,'24_none_observed':noalert,
          '27_separate_evaluation':uk,'28_aisi_report':uk,'29_anthropic_statement':uk,'30_scope_close':uk}
  sc=lookup.get(code)
  for g in all_layers:show(g,g is sc)
  if sc is intro:
   q=ease(p*1.9);openai.location.x=mix(-4.75,-3.14,q);openai.location.y=mix(-.51,-.27,q);dario.location.y=mix(-1.32,-.49,q)
  if sc is prov:
   mark.location.y=mix(1.33,.16,ease(p)) if code=='07_two_claims' else mix(.16,-.95,ease(p*2.15))
  if sc is count:
   vis=code=='18_subset_700'; f=.0001 if not vis else max(.001,ease(p*1.78))
   active.scale.x=f;active.location.x=x+f*width*7/24
   for o in (active,focus,n700,label700):show(o,vis)
   if vis: focus.location.x=(f-1)*width*7/12  # On the moving boundary.
  if sc is noalert:
   iszero=code=='24_none_observed'
   for o in (num,considered):show(o,not iszero)
   for o in (zero,observed):show(o,iszero)
   show(range_mark,not iszero);show(ruling_mark,iszero)
   range_mark.location.y=mix(-.27,0,ease(p*2))
  if sc is uk:
   q=ease(p*1.68);followup=code in ('29_anthropic_statement','30_scope_close')
   show(corp,followup)
   for o in (uk_company,uk_company_sub):show(o,code=='29_anthropic_statement')
   for o in (uk_origin,uk_rule):show(o,not followup)
   if code=='29_anthropic_statement':
    gov.location=(mix(2.18,-4.31,q),mix(-.11,-1.23,q),.32)
    gov.scale=(mix(1,.53,q),mix(1,.53,q),1)
    corp.location=(mix(7.24,2.38,q),-.31,.4);corp.scale=(1,1,1)
   elif code=='30_scope_close':
    gov.location=(-3.84,.10,.27);gov.scale=(.72,.72,1)
    corp.location=(3.61,.12,.29);corp.scale=(.72,.72,1)
   else:
    gov.location=(mix(2.62,2.31,q),-.11,.28);gov.scale=(1,1,1)
  return sc is not None
 return (choose, {'group':group,'quad':quad,'type':type,'rule':rule,'base':base}) if return_style else choose
