import datetime as dt,json,os,time,urllib.request
url=f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}/jobs?per_page=100&filter=latest"
headers={"Authorization":"Bearer "+os.environ["GH_TOKEN"],"Accept":"application/vnd.github+json","User-Agent":"avero-render-watch"}
last_stamp=None;last_change=time.monotonic();warned=set()
while True:
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=25) as f: jobs=json.load(f)["jobs"]
        prep=next((x for x in jobs if x['name']=='prepare_media'),None)
        if prep and prep['status']=='completed' and prep['conclusion']!='success':
            raise SystemExit('Media/geometry preparation failed; no render should proceed')
        main=[j for j in jobs if j['name'].startswith('render (')]
        assemble=next((j for j in jobs if j['name']=='assemble'),None)
        counts={t:sum(j['status']==t for j in main) for t in ("queued","in_progress","completed")}
        progress=tuple(sorted((j['id'],j['status'],j['conclusion'],tuple((s['number'],s['status'],s['conclusion']) for s in j.get('steps',[]))) for j in main))
        if last_stamp!=progress:
            last_stamp=progress;last_change=time.monotonic()
        failures=[j['name'] for j in main if j['conclusion'] in ('failure','cancelled','timed_out')]
        for failure in set(failures)-warned: print(f"::warning::{failure} failed; preserve completed ranges and check log",flush=True)
        warned.update(failures)
        if time.monotonic()-last_change>25*60 and len(main)>counts['completed']:
            print("::warning::No public job or step milestone for over 25 minutes; inspect Blender progress and runner timeouts",flush=True)
        print(dt.datetime.now(dt.timezone.utc).isoformat(),counts,"failures=",failures,flush=True)
        if assemble and assemble['status']=='completed': break
        if len(main)==20 and counts['completed']==20 and failures: break
    except Exception as e:
        print("::warning::Status check failed:",str(e)[:250],flush=True)
    time.sleep(120)
