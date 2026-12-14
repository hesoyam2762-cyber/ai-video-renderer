"""One read-only observer for a 20-range batch; never restarts work."""
import json
import os
from pathlib import Path
import subprocess as sp
import time

repo=os.environ['GITHUB_REPOSITORY']
run=os.environ['GITHUB_RUN_ID']
base=f'repos/{repo}/actions/runs/{run}'
root=Path('observer-logs')
root.mkdir(exist_ok=True)
log=root/'status.jsonl'
signature=None;last_change=time.monotonic();failures=0
while True:
    now=time.monotonic()
    try:
        job_data=json.loads(sp.check_output(['gh','api',base+'/jobs?per_page=100'],timeout=25))
        jobs=[j for j in job_data['jobs'] if j['name'].startswith('render')]
        view=[dict(id=j['id'],name=j['name'],status=j['status'],conclusion=j['conclusion'],
                   steps=[s['name'] for s in j.get('steps',[]) if s['status']=='in_progress'])
              for j in jobs]
        sig=json.dumps(sorted(view,key=lambda j:j['id']),sort_keys=True)
        if sig!=signature:
            signature=sig;last_change=now
        fail=[j['name'] for j in view if j['conclusion'] in ('failure','timed_out','cancelled','action_required')]
        done=sum(j['status']=='completed' for j in view)
        val=dict(ts=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
                 scheduled=20,visible=len(view),done=done,failed=fail,
                 unchanged_seconds=round(now-last_change),jobs=view)
        if now-last_change>960 and done<20:
            val['warning']='No job or step transition for more than 16 minutes; inspect queue/runner and last checkpoint. This is not proof of frame-level inactivity.'
            print('::warning::'+val['warning'],flush=True)
        failures=0
    except (ValueError,sp.SubprocessError) as e:
        failures+=1
        val=dict(ts=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),observer_error=type(e).__name__,
                 consecutive_failed_polls=failures)
        done=0
    with log.open('a') as f:print(json.dumps(val),file=f)
    print(json.dumps({k:v for k,v in val.items() if k!='jobs'}),flush=True)
    if done==20:break
    time.sleep(max(1,120-(time.monotonic()-now)))
