# merge.py PASS... : one row for each fault (the last pass wins), written to faults-result.jsonl; and which fault each proposed document fails with
import json,sys
R={}
for p in sys.argv[1:]:
    for r in map(json.loads,open(p)): R[r['fault']]=r
print('errors',[ (k,v['error']) for k,v in R.items() if 'error' in v]); print(len(R),'faults; set sees',[k for k,v in R.items() if v['set_failed']]); print('my list blind',[k for k,v in R.items() if not v['mine']])
seen={}
for k,v in R.items():
    for n,e in v['mine']:
        if n.startswith('new.'): seen.setdefault(n[4:],[]).append(k)
P=[json.loads(l) for l in open('proposed.jsonl')]
print('proposed without a fault',[p['name'] for p in P if p['name'] not in seen])
only=[k for k,v in R.items() if not v['set_failed'] and any(n.startswith('new.') for n,_ in v['mine'])]; print(len(only),'missed by the set, seen by a proposed document'); print('missed by the set, not seen by a proposed one:',[k for k,v in R.items() if not v['set_failed'] and k not in only])
for p in P: p['fails_with']=seen.get(p['name'],[])
open('proposed.jsonl','w').write(''.join(json.dumps(p,ensure_ascii=False)+'\n' for p in P))
open('faults-result.jsonl','w').write(''.join(json.dumps(dict(fault=k,title=v['title'],set_failed=v['set_failed'],set_exit=v['set_exit'],proposed=[n[4:] for n,_ in v['mine'] if n.startswith('new.')],reasons=[n for n,_ in v['mine'] if not n.startswith('new.')]),ensure_ascii=False)+'\n' for k,v in R.items()))
