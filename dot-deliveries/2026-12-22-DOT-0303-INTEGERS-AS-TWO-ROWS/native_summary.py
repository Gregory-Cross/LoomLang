"""Independently reconcile native ledger keys, result, debit and stop counts."""
import json
from pathlib import Path
from collections import Counter,defaultdict
from native import result_ok
D=Path(__file__).resolve().parent
frozen=[json.loads(x) for p in sorted(D.glob('PREDICTIONS-*.jsonl')) for x in p.read_text().splitlines()]
frozen += [json.loads(x) for x in (D/'CONTROL-PREDICTIONS.jsonl').read_text().splitlines()]
spec={(r['key'],r.get('observer','ordinary')):r for r in frozen};assert len(spec)==len(frozen)
rows=[json.loads(x) for p in sorted(D.glob('NATIVE-*.jsonl')) for x in p.read_text().splitlines()]
seen=set();by=defaultdict(Counter);faults=[]
for a in rows:
    k=(a['key'],a['observer']);assert k in spec and k not in seen
    seen.add(k);b=spec[k];good=True
    expected=b.get('outcome','return')
    expected_paid=b.get('paid',[b['W'],b['C']] if 'W' in b else None)
    good=good and a['outcome']==expected and a['stdout']['paid']==expected_paid and a['stdout']['cumulative']==expected_paid and a['stdout']['E']==b['E']
    good=good and a['exit']==0 and a['incomplete'] is None and a['stdout']['parse_error'] is None and a['stdout']['pre']==0 and a['projection_count']==1 and not a['stderr']['bytes']
    if expected=='return':good=good and result_ok(a['result'],b)
    if b.get('observer')=='linked-exact':good=good and a['linked']==b['linked']
    assert bool(good)==a['pass'],k
    k1=b['cohort']+' / '+b['op']
    by[k1]['attempted']+=1;by[k1]['pass']+=int(good)
    if not good:faults.append({'key':k,'outcome':a['outcome'],'incomplete':a['incomplete'],'exit':a['exit']})
pending=sorted(set(spec)-seen)
for k in pending:by[spec[k]['cohort']+' / '+spec[k]['op']]['not_run']+=1
status={'required':len(spec),'attempted':len(rows),'passes':len(rows)-len(faults),'faults':faults,'pending':pending,'by_cohort_op':by,
        'native_emitted_bytes':sum(a['stdout']['bytes'] for a in rows),'largest_capture_bytes':max((a['stdout']['bytes'] for a in rows),default=0),'paid_commits':sum(a['stdout']['E'] for a in rows),'child_elapsed_s':round(sum(a['wall_s'] for a in rows),3)}
(D/'NATIVE-SUMMARY.json').write_text(json.dumps(status,indent=2)+'\n')
print(json.dumps(status,indent=2))
