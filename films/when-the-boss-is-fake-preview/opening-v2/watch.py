import os, urllib.request,json,time
repo=os.environ['GITHUB_REPOSITORY']; run=os.environ['GITHUB_RUN_ID']
target=f'https://api.github.com/repos/{repo}/actions/runs/{run}/jobs?per_page=100'
for n in range(19):
    r=urllib.request.Request(target,headers={'Accept':'application/vnd.github+json','Authorization':'Bearer '+os.environ['GH_TOKEN'],'User-Agent':'AVERO-render-watch'})
    try:
        with urllib.request.urlopen(r,timeout=10) as f: jobs=json.load(f)['jobs']
        rows=[(x['name'],x['status'],x['conclusion']) for x in jobs if x['name']!='watchdog']
        print(rows,flush=True)
        if rows and (any(x[2] in ('failure','cancelled','timed_out') for x in rows) or all(x[1]=='completed' for x in rows) and any(x[0]=='assemble' for x in rows)):break
    except OSError as err: print(type(err).__name__,flush=True)
    time.sleep(120)
