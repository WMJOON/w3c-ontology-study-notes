import sys; sys.path.insert(0,'.')
from workflow_lib import *
from collections import Counter
runs=load()
c=Counter(); falsealarm=Counter()
for r in runs:
    ss=sorted(r['_steps'],key=lambda s:s['started_at'])
    for a,b in zip(ss,ss[1:]):
        if a['step_id']=='verify' and b['step_id']!='deliver':
            c[(r['workflow_version'],r['task_type'],b['step_id'])]+=1
for k in sorted(c): print(k,c[k])
# extract origin failure table
for v in ('v1','v2'):
    ev=[r for r in evaluated(runs) if r['workflow_version']==v and r['task_type']=='table_extraction']
    print(v,'table extract origin',sum(r['first_error_step']=='extract' for r in ev),len(ev))
# v2 failures by task, silent
print(Counter((r['workflow_version'],r['task_type']) for r in runs if r['eval_status']=='failure'))
# v1 restart gather outcomes by context
d=Counter()
for r in evaluated(runs):
    for x in r['recovery']:
        d[(r['workflow_version'],x['restart_from'],r['context'],r['eval_status'])]+=1
for k in sorted(d): print(k,d[k])
# gather origin failures v1/v2 among missing
print(Counter((r['workflow_version'],r['context'],r['first_error_step']) for r in evaluated(runs) if r['eval_status']=='failure'))
# who has human rather than failing; intervention counts
print(Counter((r['workflow_version'],r['intervention_type']) for r in runs))
# human drafts avg dur per version
