"""Always sample critical states on each side of the edit, not just cue onset."""
critical={
 '01-09','01-14','01-17','01-19',
 '02-04','02-05','02-06','02-07',
 '03-03','03-04','03-09','03-10','03-14','03-15','03-17','03-18','04-01','05-13','06-14'
}
def samples(s,i):
 f=set()
 lo,hi,c=s['lo'],s['end'],s['cue_frame']
 if i%5==1 or s['kind']=='motion': f.add(min(hi-1,c+4))
 if s['id'] in critical:
  f.update((lo+2, max(lo,hi-8)))
 if s['id']=='03-18': f.update((int(400.87*30),int(401.91*30)))
 return sorted(k for k in f if lo<=k<hi)
