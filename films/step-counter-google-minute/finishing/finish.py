import os,json,pathlib,shutil,subprocess,concurrent.futures as cf
root=pathlib.Path('.')
d=root/'native'/'inputs'
plan=json.load(open(d/'shot-plan.json'))
s=next(s for s in plan['shots'] if s['tag']=='slow')
assert s['asset']=='40260111'
s['asset']='41087740'
s['action']='Visible feet take shorter careful steps through the gate. Illustrative stock, no claim of an actual phone test.'
(d/'shot-plan.json').write_text(json.dumps(plan))
t=json.load(open(d/'asset-lock.json'));t['slow']=3.32;(d/'asset-lock.json').write_text(json.dumps(t))
c=root/'native'/'composite.py'
q=c.read_text().replace("D=Path('native/inputs');st=json.load(open(D/", "INPUTS=Path('native/inputs');st=json.load(open(INPUTS/").replace('open(D/', 'open(INPUTS/')
c.write_text(q)
ranges=json.load(open('finishing/ranges.json'))
all_existing={p.name:p for p in pathlib.Path('prior').rglob('part-[0-9][0-9].mp4')}
out=pathlib.Path('released-ranges');out.mkdir(exist_ok=True)
want=[x for x in ranges if (x['a']<s['end'] and x['b']>s['start']) or f'part-{x["i"]}.mp4' not in all_existing]
for item in ranges:
 p=f'part-{item["i"]}.mp4'
 if item not in want:(out/p).hardlink_to(all_existing[p])
# Only fetch the source types needed by the small affected cluster, then render the necessary ranges.
subprocess.run(['python','native/ingest.py',str(min(x['a'] for x in want)),str(max(x['b'] for x in want))],check=True)
def r(x):
 subprocess.run(['python','native/raster.py',str(x['a']),str(x['b']),str(out/f'part-{x["i"]}.mp4')],check=True)
 print('rerendered', x,flush=True)
with cf.ThreadPoolExecutor(max_workers=2) as ex:list(ex.map(r,want))
# Make join use only the correct copy(s).
shutil.rmtree('prior')
subprocess.run(['python','native/join.py'],check=True)
