"""Public frame/label plan from private local word timings. No private audio emitted."""
import json,sys,hashlib
from pathlib import Path
src=Path(sys.argv[1]);out=Path(sys.argv[2]); data=json.loads(src.read_text());w=data['words']
assert data['voice_sha256']=='37d54d5466303b64ba92d2b749547bb5ea5cd7378fa8d9aaa0ff709f5f77aa54'
rows=[
(5949,6086,'live','tv-room-bridge','Glide along TV glass reflection; do not show protected program. Continue the previous technical explanation into an ordinary living room.',[]),
(6086,6183,'motion','texas-orient','Geographically actual Texas border rises from USA outline only at named state; public boundary data, no caricature.',[(577,'TEXAS / DECEMBER 2025'),(581,'FIVE LAWSUITS')]),
(6183,6308,'still','five-brands-separate','Five real product examples or official wordmarks, sourced separately, accumulate on dates; never imply they are the sets specified in complaints.',[(584,'Samsung'),(585,'LG'),(587,'Sony'),(588,'Hisense'),(590,'TCL')]),
(6308,6460,'live','texas-ordinary-screen','Real screen with protected content removed. Anchor ALLEGED to separate shallow plane not in actual app interface; sufficient hold to read.',[(594,'TEXAS ALLEGATION'),(602,'CONSENT DISPUTED')]),
(6460,6593,'still','two-temporary-orders','Exact Texas AG named activity shown as concise plain attribution using official image if rights checked. Keep company names and temporary scope.',[(605,'TEMPORARY LIMITS'),(611,'Samsung'),(613,'Hisense')]),
(6593,6812,'motion','texas-agreement-different','Two distinct settlement dates from the state, with guide stable and calibrated. Show Samsung and LG as agreements only for Texas consumers; no generic US result.',[(618,'SEPARATE AGREEMENTS'),(621,'Samsung / Feb. 2026'),(623,'LG / May 2026')]),
(6812,6906,'still','hisense-complaint-page14','Real Texas petition page 14 crop. Lower third reads State of Texas allegation. One document insert only.',[(639,'TEXAS v. HISENSE / p. 14')]),
(6906,7052,'motion','menu-depth','Reconstructed navigation pages at four visibly separated depth levels. Find opt-out choice without depicting the claimed read count as changing the toggle.',[(646,'TEXAS ALLEGES'),(655,'4+ SEPARATE MENUS')]),
(7052,7263,'motion','reading-effort','Under visible 200+ show TO READ DISCLOSURES. A falling paper stack accumulates reading effort, not opt-out presses; keep same disclosure at spoken repeat.',[(661,'TO READ DISCLOSURES'),(670,'200+ CLICKS'),(673,'TEXAS ALLEGATION')]),
(7263,7380,'live','remote-escalation','Falling cadence over observed thumb on a controller. Mount no simulated 200-click counter on actual TV.',[]),
(7380,7462,'live','actual-cheese-sample','Hands serve real cheese, brief cutaway gag. Cannot substitute an unrelated food plate.',[]),
(7462,7630,'still','texas-defined-scope','Legible case name over genuine Hisense product example, no document repeat. Case allegation, not every TV.',[(704,'ALLEGATION, NOT A FINDING')]),
(7630,7786,'motion','agreement-lanes','Samsung and LG marked as own lanes meeting a line; other case lanes left neutral, not preemptively decided.',[(717,'TEXAS AGREEMENTS'),(719,'Samsung'),(721,'LG')]),
(7786,7928,'live','quiet-living-room','Empty room glance falls behind nearby TV control; visual subject is choice at home, not a fictional victim.',[(736,'INFORMED CONSENT?')]),
(7928,8077,'live','tv-off-closer','Natural TV remote idle close. Distinct from earlier thumb action and no brand claim.',[]),
(8077,8268,'motion','lens-edge-match','A display edge becomes doorway frame rather than suggesting one physical device does both. Brief dark occlusion, practical cream fills at reveal.',[(752,'WHAT YOU WATCH'),(762,'WHAT YOU DO')]),
(8268,8331,'live','true-doorbell-press','Real separate doorbell actuation as short category cue. No implication this device participated in case.',[(767,'DOORBELL')]),
(8331,8451,'still','ring-real-product','Actual Ring exterior product shot with title and Amazon ownership. Not an affected indoor unit.',[(768,'RING'),(771,'OWNED BY AMAZON')]),
(8451,8565,'live','home-door-close-safe','Normal hand closes door on true footage, avoiding identification. Contemporary footage only neutral category context.',[]),
(8565,8745,'still','ring-ftc-public-source','Use verified FTC primary case notice as sparse source insert. Allegation, not agency footage of a home.',[(786,'2023'),(790,'FTC COMPLAINT')]),
(8745,8919,'motion','ring-broad-access','In original cutaway one intended ring of access widens into employee and contractor lanes, not a technical surveillance method.',[(798,'FTC ALLEGATION'),(801,'EMPLOYEES'),(803,'CONTRACTORS'),(804,'BROAD ACCESS')]),
(8919,9058,'motion','ring-one-employee','One abstract generic access token and separate group of opaque windows; privacy-preserving, never reconstruct victim faces.',[(816,'ONE EMPLOYEE'),(823,'MORE THAN 80 WOMEN / FTC ALLEGATION')]),
(9058,9216,'live','empty-threshold','True stock empty hallway/bedroom threshold only. Label ILLUSTRATION on frame one, no victim photos, no bathroom bodies or in-case implication.',[(826,'ILLUSTRATION')]),
(9216,9329,'motion','ring-penalty-and-deletion','Two independent object actions, namely settling amount displayed on plate and selected anonymous blocks removed only on deletion words.',[(838,'$5.8 MILLION'),(844,'DELETE CERTAIN DATA')]),
(9329,9579,'still','ring-company-response','Separate exact Ring indoor camera still if licensed; clearly name company position, model not alleged.',[(848,'AMAZON / RING RESPONSE'),(851,'DISAGREED WITH CLAIMS'),(865,'RING SAID IT HAD FIXED THE ISSUES')]),
(9579,9816,'live','ordinary-door-changing-light','Quiet transition footage into fair qualification; hold label not a finding, then distinctly cut to speaker case.',[(878,'EARLIER PRACTICES'),(885,'RING SAYS POLICIES CHANGED')]),
(9816,9953,'still','alexa-separate-order','Exact Amazon Echo product photo (not affected unit) and one visible case attribution, separate from Ring amount.',[(890,'SEPARATE ALEXA CASE'),(900,'FTC / JUSTICE DEPARTMENT')]),
(9953,10181,'motion','alexa-retention-order','A retention strip persists beyond a drawn deletion boundary; then separate monetary outcome, avoid simulated sensitive recordings or voices.',[(907,'CHILD VOICE RECORDINGS'),(913,'DELETION REQUESTS'),(919,'$25 MILLION')]),
(10181,10265,'live','ordinary-door-lights','Real closed doorway before spatial reconstruction.',[]),
(10265,10425,'motion','unauthorized-view-meaning','A foreground wall occludes part of a line indicating seeing through an inside camera; none of the people or identities rendered.',[(931,'INDOOR CAMERA'),(943,'UNINVITED ACCESS / FTC ALLEGATION')]),
(10425,10674,'live','home-private-threshold','Empty space close with slight aperture change, no real target footage. Keep visual caveat through regulator reference.',[(960,'DESCRIBED BY THE FTC')]),
(10674,10821,'still','official-search-party-image','Actually verified Ring campaign evidence if reusable; otherwise sourced title superimposed on neutral licensed dog-in-neighborhood context, not re-created ad.',[(966,'FEBRUARY 2026'),(973,'SUPER BOWL AD'),(976,'RING SEARCH PARTY')]),
(10821,10961,'live','lost-dog-context','Real dog crossing a porch in neutral footage, not captured by that feature; licensed illustration.',[(987,'ILLUSTRATION')]),
(10961,11160,'motion','neighborhood-view-perspective','Visualize discrete possible camera cones only from viewer perspective, not actual network deployment or people detection.',[(1000,'HOME CAMERAS'),(1008,'ILLUSTRATION')]),
(11160,11395,'still','flock-ring-announcement','Exact Ring statement anchored to date as independent event. Show party names as sourced labels and only their stated reason.',[(1010,'DAYS LATER'),(1016,'RING + FLOCK SAFETY'),(1021,'PLANNED PARTNERSHIP ENDED')]),
(11395,11479,'motion','no-causal-arrow','Ad and partnership announcement held as two dated physical notes with a clear empty space. Label no stated causal link.',[(1036,'NO STATED CAUSAL LINK')]),
(11479,11651,'live','look-through-empty-porch','True empty porch with casual camera movement; the script asks a question then answers no, no footage ever depicting actual tracking.',[(1054,'NO')]),
(11651,11765,'still','ring-search-party-scope','Second distinct exact supporting brand image only if reusable, with explicitly attributed limits. Reuse no ad footage.',[(1061,'NO HUMAN BIOMETRICS, RING SAYS'),(1064,'NO TRACKING PEOPLE, RING SAYS')]),
(11765,11904,'live','look-from-other-side','Real camera-facing doorbell housing or blank architectural sill, distinct shot, no real data consequences inferred.',[]),
(11904,12026,'live','dog-returns-lens','Another actual dog in a wide driveway view (no other case stock identity). Move attention from dog at doorway to floor-level transition.',[(1086,'ILLUSTRATION')]),
]
items=[]
for a,b,kind,key,action,cues in rows:
 assert not items or items[-1]['stop']==a
 assigned=[]
 for idx,label in cues:
  q=w[idx]
  f=round(q['start']*30)
  assert a<=f<b,(q,a,b)
  assigned.append(dict(index=idx,word=q['word'],at=f,label=label))
 items.append(dict(id=f'txr-{len(items)+1:02}',start=a,stop=b,kind=kind,asset=key,action=action,cues=assigned,cost_per_frame={'motion':1.68,'live':.52,'still':.7}[kind]))
out.write_text(json.dumps({'status':'frame-exact authored picture intentions; some assets and rendered looks pending','frame_rate':30,'in':5949,'out':12026,'voice_sha256':data['voice_sha256'],'word_data_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'scenes':items},ensure_ascii=False,indent=2)+'\n')
print(f'{len(items)} aligned slots, {items[-1]["stop"]-items[0]["start"]} contiguous frames')
