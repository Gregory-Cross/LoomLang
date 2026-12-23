"""Independent small incremental scheduling controls; imports only our toy model."""
from model import Model,roots_of,reach
from random import Random
import json
rng=Random(2832027)
stats={k:dict(cases=0,max_unreachable=0,cases_with_pending=0,slots=0,expired=0) for k in ('current','deferred','fifo')}
for _ in range(200):
    n=rng.randint(1,15)
    edges=tuple(tuple(rng.randrange(i) for j in range(rng.randint(0,4))) if i else () for i in range(n))
    root=roots_of(edges)+[rng.randrange(n) for _ in range(6)]
    order=root.copy(); rng.shuffle(order)
    for arm,rec in stats.items():
        m=Model(edges,root,arm); peak=0; pending=False
        for v in order:
            m.remove(v)
            m.drain_slice(1000 if arm=='current' else 3)
            if arm=='current': m.quiescent()
            retained={i for i,s in enumerate(m.state) if s!='freed'}-reach(edges,m.roots)
            peak=max(peak,len(retained));pending|=bool(m.pending)
        while m.pending: m.drain_slice(3)
        m.quiescent();m.done()
        rec['max_unreachable']=max(rec['max_unreachable'],peak)
        rec['cases_with_pending']+=pending
        rec['cases']+=1;rec['slots']+=m.slot_steps;rec['expired']+=m.expiries
assert stats['current']['max_unreachable']==0
assert all(stats[k]['slots']==stats['current']['slots'] and stats[k]['expired']==stats['current']['expired'] for k in stats)
assert all(stats[k]['cases_with_pending']>0 for k in ('deferred','fifo'))
with open('SUPPLEMENT.json','w') as f:json.dump(stats,f,indent=2);f.write('\n')
print(json.dumps(stats,indent=2))
print("PASS supplemental interleaved ordinary ownership ledger")
