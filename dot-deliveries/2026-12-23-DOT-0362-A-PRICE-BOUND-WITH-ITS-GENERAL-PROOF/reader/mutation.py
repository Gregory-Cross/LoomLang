from reader import check
import json,random,copy
from collections import Counter
r=random.Random(362);cases=json.load(open("cases.json"))+json.load(open("extra_cases.json"))
values=[None,True,False,-1,0,1,1.5,"",[],{},["n"],"\ud800"]
def paths(x,p=()):
    yield p
    if isinstance(x,dict):
        for k,v in x.items():yield from paths(v,p+(k,))
    elif isinstance(x,list):
        for i,v in enumerate(x):yield from paths(v,p+(i,))
counts=Counter()
for _ in range(2000):
    d=copy.deepcopy(r.choice(cases)["input"]);p=r.choice(list(paths(d)));v=r.choice(values)
    if p:
        target=d
        for k in p[:-1]:target=target[k]
        target[p[-1]]=v
    else:d=v
    s,why=check(json.dumps(d).encode());counts[s]+=1
print("seed 362; 2000 arbitrary single JSON value replacements; status-only, no oracle",dict(counts))
