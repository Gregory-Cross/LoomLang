import json,sys; S=sys.argv[1]; sys.path[:0]=[S+'/w']
from cover import cover
p=[json.loads(l) for l in open(S+'/w/all.jsonl')]; k=json.load(open(S+'/w/keysall.json'))
best={}
for i,((t,d),q) in enumerate(zip(p,k)):
    if not q: continue
    s=frozenset(q)
    if s not in best or len(d)<len(p[best[s]][1]): best[s]=i
rows={i:set(s) for s,i in best.items()}
# drop rows inside another row
R=sorted(rows,key=lambda i:-len(rows[i])); keep=[]
for i in R:
    if not any(rows[i]<=rows[j] for j in keep): keep.append(i)
rows={i:rows[i] for i in keep}; print(len(keep),'candidates that no other one contains')
got,lb,st=cover(rows,{i:len(p[i][1])/1e8 for i in rows},50); print('chosen',len(got),'lower bound',lb,'status',st)
from collections import Counter; print(Counter(p[i][0] for i in got)); json.dump(got,open(S+'/w/small1.json','w'))
print([json.loads(p[i][1])['start'] for i in got])
