import json,sys
from collections import Counter
E={r['name']:r for r in map(json.loads,open(sys.argv[1]))}
c=Counter()
for r in map(json.loads,open(sys.argv[2])):
    if 'not_run' in r: c['not run: '+r['not_run'][:60]]+=1; print('NOTRUN',r['name'],r['not_run'][:150]) if r['not_run'] !='rules' else 0
    for o in('ordinary','linked-exact'):
        if o not in r: continue
        a,b=E[r['name']][o],r[o]; same=a['ending']==b['ending'] and a['sha']==b['sha']; c['same' if same else 'differs']+=1
        if not same: print(r['name'],o,'| E:',a['ending'],a['words'][:60],'| C:',b['ending'],b['words'][:160])
print(dict(c))
