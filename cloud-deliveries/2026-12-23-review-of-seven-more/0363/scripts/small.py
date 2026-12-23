import json,collections
from lib import *
from spec import *
for w in 'px':
    P=PR[w]['definitions'];r={'check'};q=['check']
    while q:
        for s in P[q.pop()]['sites'].values():
            if s[0]=='call' and s[1] not in r:r.add(s[1]);q.append(s[1])
    print(w,'definitions never called:',sorted(set(P)-r),'sites in them',sum(len(P[k]['sites']) for k in set(P)-r))
c=collections.Counter()
for r in map(json.loads,open(B+'/arch/PREDICTIONS.jsonl')):
    o=frz(r['input'])
    if r['expected'] is None and type(o)==tuple and len(o)==6 and truth(o,o[3] if type(o[3])==int else 0) is False:
        dm=mind([msk(g) for g in o[1]]);c[r['cohort'],'mode',o[3],'code',(o[0],len(span([msk(g) for g in o[1]])),dm),'claimed',o[2],'q,t',o[5][1:3] if o[3]==2 else '-']+=1
for k,v in sorted(c.items(),key=str):print(v,*k)
