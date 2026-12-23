import json,collections
from pathlib import Path
def signed(x): 
    assert isinstance(x,list) and len(x)==2 and all(type(y)==int and y>=0 for y in x) and min(x)==0
    return x[0]-x[1]
def solve(root):
    n,s,t,edges,c=root
    assert type(n)==int and n>=1 and type(s)==type(t)==int and 1<=s<=n and 1<=t<=n and type(edges)==list
    es=[]
    for u,v,a in edges:
        assert type(u)==type(v)==int and 1<=u<=n and 1<=v<=n
        es.append((u,v,signed(a)))
    back={t}
    for _ in range(n):
        back|={u for u,v,w in es if v in back}
    d={s:0}
    for k in range(n):
        old=d.copy()
        for u,v,w in es:
            if u in old and (v not in d or old[u]+w<d[v]):d[v]=old[u]+w
        if k==n-1:
            if any(v in back and (v not in old or d[v]<old[v]) for v in d): return ['unbounded',None]
            return ['finite',d[t]] if t in d else ['no-path',None]
p=json.loads((Path(__file__).resolve().parent.parent/'PANEL.json').read_text())
for key,rows in p.items():
 counts=collections.Counter();bad=[]
 for x in rows:
    try: actual=solve(x['root'])
    except (ValueError,TypeError,AssertionError):counts['malformed']+=1;continue
    counts[str(actual[0])]+=1
    if x.get('truth')!=actual:bad.append((x['name'],x.get('truth'),actual))
 print(key,len(rows),dict(counts),'truth mismatches',bad)
