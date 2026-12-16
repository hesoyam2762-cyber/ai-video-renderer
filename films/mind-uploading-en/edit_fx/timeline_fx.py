"""Non-destructive editorial transition track keyed to locked cut frames."""
from PIL import Image,ImageDraw,ImageFilter,ImageEnhance
import math
# index names are shot IDs of the incoming shot; blend lives only within its first few frames.
TRANSITIONS={
 'b003':('warm_reveal',8,'First visual material-to-brass cut shifts from Portland to the stated price.'),
 'b009':('plane_match',7,'Transparent simulation boundary continues into the monitor plane.'),
 'b014':('focus_match',7,'An anatomical shape matches the object prop on the power-use workbench.'),
 'b019':('aperture_zoom',9,'Neural tissue idea resolves into an actual microscope image.'),
 'b026':('line_wipe',7,'Technical model feed line becomes a branching wiring map.'),
 'b032':('clean_match_cut',6,'Actual worm movement gives way to the intentionally simplified model.'),
 'b039':('practical_light',7,'A real lamp reflection conceals the shift between microscopy angles, no subject blur.'),
 'b048':('object_wipe',8,'Separate company demo and our own behavior illustration with its different physical plane.'),
 'b060':('graphical_match',7,'Model hardware geometry becomes the simplified routing link.'),
 'b069':('focus_match',8,'View of the tissue boundary becomes a tangible scale prop.'),
 'b073':('line_wipe',8,'Printed layers land on the microscope field, not on a substitute image.'),
 'b076':('plane_match',8,'The vessel map is followed by the stated optical comparison with the source preserved.'),
 'b081':('soft_luma',8,'Abstract storage scale gives way to a familiar photo-gallery gesture.'),
 'b087':('graphical_match',8,'Original male-fly diagram cleanly becomes the labelled brain and nerve-cord illustration.'),
 'b098':('practical_light',8,'Change from illustrative lab context to hypothetical diagram; keep labels readable.'),
 'b103':('aperture_zoom',10,'Behavioral observation resolves into the highlighted physical cells, not a medical demonstration.'),
 'b115':('plane_match',7,'Preservation claim moves into a visibly schematic structure comparison.'),
 'b120':('soft_luma',7,'Location context shifts to the preservation versus revival distinction.'),
 'b133':('clean_match_cut',8,'Real hypothetical-person illustration moves to clearly stylized matched silhouettes.'),
 'b144':('graphical_match',7,'Physical rack geometry hands off to the proposed copy-tree metaphor.'),
 'b147':('outgoing_whip',7,'Move the speculative advertisement away without smearing the real scientist.'),
 'b150':('soft_luma',8,'An explicitly hypothetical photonic arc resolves to actual observing hardware.'),
 'b158':('aperture_zoom',8,'Keyhole oval leads eye into a human conversation without changing the filmed performance.'),
 'b166':('object_wipe',6,'The in-frame last text crosses to the actual friendship moment.'),
}
RETIMES={'b051':('gentle_speed_ramp',.22,'Carry the lab actuator motion into the model reveal, preserving length and first and last frame.'),
          'b084':('gentle_speed_ramp',.13,'Make the heat-shimmer motion read before settling; no sustained hold or duplicate.'),
          'b150':('native_timelapse',0,'Actual observatory timelapse; no artificial speed change.')}
def ease(t): t=min(1.,max(0.,t));return t*t*(3-2*t)
def source_fraction(k,q):
 typ,amount,_=RETIMES.get(k,('ordinary',0,''))
 if typ=='gentle_speed_ramp':
  return q+amount/(2*math.pi)*math.sin(math.tau*q)
 return q
def local_bg(im,side,q):
 if q<=0:return im.copy()
 a=im.copy();w,h=im.size
 a=a.resize((round(w*(1+q)),round(h*(1+q))),Image.Resampling.BICUBIC)
 cx=(a.width-w)//2;cy=(a.height-h)//2
 return a.crop((cx,cy,cx+w,cy+h))
def composite(incoming,outgoing,code,q):
 """incoming/outgoing RGB pictures of the same size, q advances strictly over the incoming range."""
 a=incoming.convert('RGB');b=outgoing.convert('RGB');w,h=a.size;s=ease(q)
 if code in ('plane_match','soft_luma','graphical_match'):return Image.blend(b,a,s)
 if code in ('focus_match','aperture_zoom'):
  b=local_bg(b,'center',q*.065)
  if code=='focus_match':return Image.blend(b,a,s)
  mask=Image.new('L',(w,h));dr=ImageDraw.Draw(mask)
  radius=math.hypot(w*.53,h*.55)*max(.004,s)
  dr.ellipse((w*.51-radius,h*.52-radius,w*.51+radius,h*.52+radius),fill=255)
  mask=mask.filter(ImageFilter.GaussianBlur(radius=max(5,w*.018)))
  return Image.composite(a,b,mask)
 if code in ('line_wipe','object_wipe'):
  mask=Image.new('L',(w,h));dr=ImageDraw.Draw(mask);off=(w+100)*s-50
  dr.polygon([(0,0),(off-35,0),(off+56,h),(0,h)],fill=255);mask=mask.filter(ImageFilter.GaussianBlur(max(4,w*.012)))
  return Image.composite(a,b,mask)
 if code in ('warm_reveal','practical_light'):
  canvas=Image.blend(b,a,s);amt=math.sin(math.pi*q)*(.12 if code=='practical_light' else .095)
  hue=(255,225,171) if code=='warm_reveal' else (181,225,218)
  return Image.blend(canvas,Image.new('RGB',(w,h),hue),amt)
 if code=='outgoing_whip':
  # Movement only on outgoing graphic; incoming named or stock subjects never artificially blurred.
  o=Image.new('RGB',(w,h),'#1c3551');o.paste(b,(round(w*.8*s),0));return Image.blend(o,a,s)
 return a
