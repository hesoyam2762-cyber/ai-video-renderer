"""Write selected picture timings; private words input is read locally, not uploaded."""
import json, sys, hashlib
from pathlib import Path
wpath=Path(sys.argv[1]);out=Path(sys.argv[2])
data=json.loads(wpath.read_text());w=data['words']
assert data['voice_sha256']=='37d54d5466303b64ba92d2b749547bb5ea5cd7378fa8d9aaa0ff709f5f77aa54'
def t(i):return round(w[i]['start']*30)
# Locked absolute frame ranges; image choices not marked releasable until media is checked.
rows=[
(3219,3346,'motion','survey tail','survey-takeaway',[(290,'97%'),(293,'14%')], 'Both survey results remain visible, then a short history of the first rail recedes to make the lower rail the immediate comparison.'),
(3346,3478,'motion','same ratio separate cue','one-in-seven',[(304,'ABOUT 1 IN 7')], 'Seven equally spaced measuring teeth with one bright; a separately labeled approximation of 14%, not an exact redefinition of it.'),
(3478,3556,'live','domestic dog','dog-threshold',[], 'Verified household dog entering or looking around a threshold; visual context for a joke, not affected household.'),
(3556,3596,'still','golden retriever','real-retriever',[(327,'GOLDEN RETRIEVER')], 'Exact breed full silhouette as second reaction; brief insert opens on the word.'),
(3596,3656,'illustration','raccoon joke','raccoon-portrait',[(331,'ILLUSTRATION')], 'Actual raccoon head on deliberately drawn coat silhouette with cutout collar; the joke is not passed off as a real animal wearing a coat.'),
(3656,3711,'live','toaster interior','toaster-inside',[], 'Hot bread drops into a real toaster mechanism; source separate from conclusion.'),
(3711,3741,'still','air fryer not deep fryer','air-fryer-commons',[], 'Exact air fryer example, do not use the probe’s deep fryer.'),
(3741,3814,'live','floor-level actual cleaner','real-vacuum-wide',[], 'Wheel clears a domestic floor reflecting a window, subject remains visible through handover to information.'),
(3814,3883,'motion','separate gross revenue cue','price-receipt',[(354,'AFTER THE SALE')], 'Receipt length changes only at money line; not an invented model cost or profit percentage.'),
(3883,4060,'live','viewer and television','remote-room',[], 'Actual person using an ordinary television. Defocus or mask any protected program or identifiable account information.'),
(4060,4246,'motion','television behind diffuser','data-routes',[(378,'VIEWING HISTORY'),(388,'AD TARGETING'),(393,'PARTNERS')], 'Hardware is physically separate from information. One etched visible path splits only when the two possible uses are spoken.'),
(4246,4369,'still','TV and price','direct-tv-example',[], 'Real smart-TV product image plus designed empty price tag; no real figure because the script does not name one.'),
(4369,4489,'live','television reveal','screen-remote',[(415,'THE TELEVISION')], 'Center-screen TV view; use own placeholder if its content is protected. Visible silhouette differs from prior viewer close-up.'),
(4489,4601,'still','named source exhibit','ftc-vizio-complaint',[(418,'2017'),(421,'FTC + NEW JERSEY')], 'One public document insert; cite cover and switch to product at Vizio, not another successive document.'),
(4601,4708,'still','brand subject','vizio-remote',[(432,'VIZIO PRODUCT EXAMPLE')], 'Actual brand remote; do not identify it as an affected unit.'),
(4708,4983,'motion','screen samples','screen-sampling',[(452,'SECOND-BY-SECOND'),(463,'11 MILLION TVS')], 'Three visible successive samples extracted from an illustrative display, then FTC allegation scope appears in a separate dial. Not a real product UI.'),
(4983,5223,'motion','set data linkage','ip-zip-association',[(470,'FTC COMPLAINT'),(479,'IP ADDRESS'),(482,'ZIP CODE'),(485,'SHARED WITH COMPANIES')], 'Visible neutral pseudonymous tokens pair; no real household identifiers or implication data was always paired with names.'),
(5223,5361,'motion','settlement conditions','settlement-vizio',[(492,'$2.2 MILLION'),(501,'CLEARER CONSENT')], 'Bright settlement amount separated from earlier allegation, then consent condition physically locks into place; do not show as admission.'),
(5361,5554,'still','company response','vizio-product-second-angle',[(506,'NO ADMISSION OF WRONGDOING'),(518,'NO NAMES OR CONTACT INFO, VIZIO SAID')], 'Use a distinct product image and attribute both claims in title. This is not a second legal insert.'),
(5554,5769,'motion','why ACR','acr-name',[(530,'AUTOMATIC CONTENT RECOGNITION'),(539,'ACR')], 'Camera passes through side relief of a generic screen to isolate content matching instead of a static title.'),
(5769,5949,'motion','identify screen sample','acr-inputs',[(544,'MATCH AT THE TV'),(555,'CABLE BOX'),(557,'GAME CONSOLE'),(560,'STREAMING STICK')], 'Accumulating split on real inputs when each is named, so previous identification remains visible. Generic diagram only for continuous matching at the screen.'),
]
items=[]
for a,b,kind,subject,key,cues,action in rows:
 assert not items or items[-1]['stop']==a
 cues=[{'index':i,'word':w[i]['word'],'at':t(i),'label':label} for i,label in cues]
 for q in cues: assert a<=q['at']<b,(subject,a,q,b)
 items.append({'id':f'tv-{len(items)+1:02}', 'start':a,'stop':b,'kind':kind,'asset':key,'subject':subject,'cues':cues,'action':action,
               'cost_per_frame':{'live':.52,'still':.7,'motion':1.68,'illustration':1.4}[kind]})
out.write_text(json.dumps({'status':'authored frame-exact first body section; individual source/animation and art preflight gates still pending','frame_rate':30,'in':3219,'out':5949,'voice_sha256':data['voice_sha256'],'word_data_sha256':hashlib.sha256(wpath.read_bytes()).hexdigest(),'scenes':items},ensure_ascii=False,indent=2)+'\n')
print(f'{len(items)} aligned slots, {items[-1]["stop"]-items[0]["start"]} contiguous frames')
