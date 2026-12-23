"""usage: prices2.py DELIVERY JUDGED.jsonl SECOND.jsonl. The unnoticed damaged programs: would the frozen W, C, events of the 17 fresh rows show them?"""
import sys,json,collections,time
from interp import *;from quick import *;import faults
b=sys.argv[1];p=json.load(open(b+'/PROGRAM-E3.json'));t0=time.time();c=collections.Counter()
T={r['id']:val(r['input']) for r in map(json.loads,open(b+'/TESTS.jsonl'))};X=[(T[a['id']],(*a['paid'],a['events'])) for a in map(json.loads,open(b+'/ACTUAL.jsonl')) if a['id'] not in('p7','p17')]
X+=[(T[a['id']],(*a['paid'],a['events'])) for a in map(json.loads,open(b+'/ACTUAL.jsonl')) if a['id'] in('p7','p17')]
J={tuple(j[:4]):j[4] for j in map(json.loads,open(sys.argv[2]))};J.update({tuple(j[:4]):j[4] for j in map(json.loads,open(sys.argv[3]))})
for d,s,k,t,df in faults.faults(p):
    if (d,s,k,t) not in J: continue
    pr=dict(p,definitions={**p['definitions'],d:df});seen=any(priced(pr,x)[1:]!=w for x,w in X)
    c[J[d,s,k,t],'price differs on the 17 rows' if seen else 'same price on the 17 rows']+=1
for k,v in sorted(c.items()): print(*k,v)
print('s',round(time.time()-t0))
