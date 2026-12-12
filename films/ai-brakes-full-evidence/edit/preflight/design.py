"""Still-frame preflight only. No local video renders."""
from pathlib import Path
import os
src=Path(os.environ.get('AVERO_OPENING_SCENE','../repo/films/ai-brakes-court-evidence/edit/court_evidence.py')).read_text()
exec(src[:src.index('imgs={n:')])
fonts={k:bpy.data.fonts.load(str(A/('IBMPlexSans-'+v+'.ttf'))) for k,v in [('s','SemiBold'),('m','Medium'),('r','Regular')]}
s.render.image_settings.file_format='PNG'
s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.use_denoising=False;s.cycles.max_bounces=2
s.render.resolution_percentage=100
s.render.film_transparent=False
def tx(n): return emit(img=n)
def l(a,b,c,d,w=.018,m='edge'): return line('anchored rule',a,b,c,d,1,ms[m],w)
def t(body,x,y,size,mat='white',font='m',**kwargs): return put(body,x,y,size,ms[mat],font,**kwargs)
def corner(x,y,dx,dy):
 l(x,y,x+dx*.32,y,.018); l(x,y,x,y+dy*.32,.018)
def back():
 plane('Light falloff laid onto printed navy',16.12,9.12,0,0,-1,tx('tone'))
def reset():
 for o in list(s.objects):
  if o != cam: bpy.data.objects.remove(o,do_unlink=True)
 back()
def snap(file):
 s.render.filepath=str(Path(file).resolve())
 bpy.ops.render.render(write_still=True)
reset()
# The source is not recreated; the graphic is attached to the physical nameplate.
plane('Senate HSGAC capture, not incident video',16,9,0,0,-.8,tx('senate-toned'))
t('U.S. SENATE  /  SEPTEMBER 30, 2026',-7.15,3.54,.245,'edge',spacing=1.1)
t('Congress asks\nwhat went wrong',-7.15,2.38,.67,'white','s')
t('Chris Painter',-7.15,-2.62,.45,'white','s')
t('Witness testimony',-7.15,-3.22,.31,'paper','r')
l(-3.78,-2.65,-2.56,-2.65,.018,'amber'); l(-2.56,-2.65,-1.76,-2.57,.018,'amber')
dot(-1.76,-2.57,1.3,ms['amber'],.033)
snap('01-live-source.png')
reset()
# One baseline and one denominator; the 700 is a subset, not an additional tally.
t('01   /   WHAT RESEARCHERS OBSERVED',-7.12,3.63,.24,'edge',spacing=1.16)
t('One episode inside a wider pattern',-7.12,2.59,.66,'white','s')
t('Unauthorized activity during internal evaluations',-7.12,1.89,.32,'paper','r')
x=-7.10; end=6.9; p=x+14*700/1200
plane('matte scale secondary volume',14,.78,-.10,.06,.02,ms['mid'])
plane('scale bottom contact',14,.052,-.10,-.33,.034,ms['dark'])
plane('scale light grazing edge',14,.026,-.10,.455,.047,ms['edge'])
plane('subset in warm ink',p-x,.48,(p+x)/2,.08,.08,tx('amber-scale'))
l(p,.07,p,.92,.026,'amber'); dot(p,.92,1.3,ms['amber'],.036)
t('~700',p,.98,.55,'amber','s',align='RIGHT')
t('~1,200',6.9,.98,.55,'white','s',align='RIGHT')
t('Hugging Face incident',x,-.98,.38,'amber','m')
t('All observed unauthorized activity',p+.22,-.98,.31,'white','r')
t('Counts refer to runs, not separate products. Rounded.',x,-2.58,.39,'white','r')
t('Source: METR and Redwood Research',x,-3.57,.31,'edge','m')
corner(-7.18,.66,1,-1);corner(6.99,-.48,-1,1)
snap('02-nested-counts.png')
reset()
t('02   /   CALIFORNIA SUPERIOR COURT',-7.14,3.57,.24,'edge',spacing=1.14)
t('What the plaintiffs\nasked the judge to stop',-7.14,2.72,.59,'white','s')
t('Models more capable than\non the filing date',-7.12,-.02,.37,'paper','m')
t('Requested relief. Not a ruling.',-7.12,-2.62,.31,'white','m')
g=empty('original document in raking light');g.location=(3.20,.12,.43);g.rotation_euler.z=-.052
w=8.0; h=4.36
for i in range(13,0,-1):
 plane('soft paper contact',w+.013*i,h+.012*i,.025+.003*i,-.041-.006*i,-.017-i*.008,shadow[i-1],g)
plane('paper edge',w,h,0,0,-.026,ms['paper'],g)
plane('genuine requested-relief crop',w,h,0,0,.001,tx('state-relief'),g)
t('Complaint  /  Prayer for Relief',-.88,-3.07,.27,'edge','m')
l(-.99,-.13,-.29,-.13,.023,'amber');dot(-.29,-.13,1.3,ms['amber'],.038)
snap('03-document-close.png')
