"""Reconcile native ledger against pre-frozen source-model predictions."""
from pathlib import Path
import json
from collections import defaultdict,Counter
D=Path(__file__).resolve().parent
pred=[json.loads(s) for p in sorted(D.glob('PREDICTIONS-*.jsonl')) for s in p.read_text().splitlines()]
pred += [json.loads(s) for s in (D/'CONTROL-PREDICTIONS.jsonl').read_text().splitlines()]
plan={(r['key'],r.get('observer','ordinary')):r for r in pred};assert len(plan)==len(pred)==676
rows=[json.loads(s) for p in sorted(D.glob('NATIVE-RUNS-*.jsonl')) for s in p.read_text().splitlines()]
seen=set();co=defaultdict(Counter);nonpass=[];harm=[]
for v in rows:
    k=(v['key'],v['observer']);assert k in plan and k not in seen;seen.add(k);r=plan[k]
    if v['outcome']=='NOT RUN-resource-frontier':
        assert r['cohort']=='harmonic' and not v['passed'];co[r['cohort']]['skipped']+=1;nonpass.append(v)
    else:
        assert v['doc_sha256']==r['sha256']
        expected=r.get('outcome','return');paid=r.get('paid',[r['W'],r['C']] if 'W' in r else None)
        p=(v['outcome']==expected and v['exit']==0 and v['incomplete'] is None and v['stdout']['parse_error'] is None and not v['stdout']['pre'] and v['projection_count']==1 and v['stderr']['bytes']==0 and v['stdout']['paid']==v['stdout']['cumulative']==paid and v['stdout']['E']==r['E'])
        if expected=='return':p=p and v['result']==r['shown']
        if r.get('observer')=='linked-exact':p=p and v['linked']==r['linked']
        assert p==v['passed'],k
        co[r['cohort']]['attempted']+=1;co[r['cohort']]['pass']+=int(p)
        if not p:nonpass.append(v)
    if r['cohort']=='harmonic':
        harm.append({'n':r['payload'],'op':r['op'],'key':r['key'],'native':v['outcome'],'pass':v['passed'],'incomplete':v.get('incomplete'),'W':r['W'],'C':r['C'],'E':r['E'],'actual_prefix':v.get('stdout',{}).get('paid'),'earlier':v.get('earlier')})
pending=sorted(set(plan)-seen)
summary={'required':len(plan),'ledger_rows':len(rows),'pass':sum(x['passed'] for x in rows),'attempted':sum('exit' in x for x in rows),'not_run':sum(x['outcome']=='NOT RUN-resource-frontier' for x in rows),'pending':pending,'cohorts':co,'nonpass':nonpass,
   'stdout_obtained_bytes':sum(r.get('stdout',{}).get('bytes',0) for r in rows),'largest_obtained_capture':max(r.get('stdout',{}).get('bytes',0) for r in rows),
   'paid_commits_successes':sum(r['stdout']['E'] for r in rows if r['passed']),'child_elapsed_s':round(sum(r.get('wall_s',0) for r in rows),3),'harmonic_native':harm}
(D/'NATIVE-SUMMARY.json').write_text(json.dumps(summary,ensure_ascii=False,indent=1)+'\n')
print({k:v for k,v in summary.items() if k not in ('nonpass','harmonic_native')})
for r in nonpass:
    print('nonpass',r['key'],r['outcome'],r.get('exit'),r.get('incomplete'),r.get('stdout',{}).get('bytes'))
