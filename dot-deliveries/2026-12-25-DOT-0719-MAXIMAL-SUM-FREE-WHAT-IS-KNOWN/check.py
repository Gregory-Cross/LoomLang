"""Exact bounded mathematical enumeration of the frozen nine tiny abelian groups."""
from itertools import product
import json
from pathlib import Path

panel = [('1',(1,),1,1), ('C2',(2,),1,1), ('C3',(3,),2,3), ('C4',(4,),2,3), ('C2^2',(2,2),3,3), ('C5',(5,),2,6), ('C6',(6,),5,12), ('C2^3',(2,2,2),7,7), ('C3^2',(3,3),8,14)]
results=[]
for name, mods, E, D in panel:
    elements=list(product(*(range(m) for m in mods)))
    n=len(elements); assert n<=12
    universe=set(elements)
    def add(a,b):
        return tuple((x+y)%m for x,y,m in zip(a,b,mods))
    def valid(S,distinct):
        return all(c not in S or (distinct and len({a,b,c})!=3)
                   for a in S for b in S for c in [add(a,b)])
    allsets=[frozenset(elements[i] for i in range(n) if mask>>i&1) for mask in range(1<<n)]
    # A: exact set predicates and explicit one-point extensions.
    direct={}
    for distinct in (False,True):
        direct[distinct]={s for s in allsets if valid(s,distinct) and all(not valid(s|{x},distinct) for x in universe-s)}
    # B: explicitly materialize each possible forbidden support, via precomputed indices.
    idx={a:i for i,a in enumerate(elements)}
    for distinct in (False,True):
        edges=set()
        for i,a in enumerate(elements):
            for j,b in enumerate(elements):
                k=idx[add(a,b)]
                support=(1<<i)|(1<<j)|(1<<k)
                if not distinct or support.bit_count()==3: edges.add(support)
        okay={s for s in range(1<<n) if all(s&e!=e for e in edges)}
        facets={allsets[s] for s in okay if not any(s|1<<j in okay for j in range(n) if not s>>j&1)}
        assert facets==direct[distinct],(name, distinct)
    def generate(S):
        C={elements[0]}
        while True:
            C2=C|{add(x,s) for x in C for s in S}
            if C2==C: return C==universe
            C=C2
    noinv=[]; with_inv=[]
    for s in direct[False]:
        if len(s)!=2 or not generate(s): continue
        row=sorted(s)
        if any(add(x,x)==elements[0] for x in s): with_inv.append(row)
        else: noinv.append(row)
    row={'group':name,'n':n, 'expected':[E,D], 'counts':[len(direct[False]),len(direct[True])],
         'ordinary_max_cardinality':max(map(len,direct[False])),
         'generating_size2_no_involution':sorted(noinv), 'generating_size2_with_involution':sorted(with_inv),
         'facets':{str(k):[sorted(s) for s in sorted(direct[k],key=lambda t:sorted(t))] for k in [False,True]}}
    row['forecast_match']=row['counts']==row['expected']
    results.append(row)
    print(name,row['counts'],'expected',row['expected'],'match',row['forecast_match'])
by={r['group']:r for r in results}
for name,k,want in [('C4','generating_size2_no_involution',1),('C5','generating_size2_no_involution',2),('C6','generating_size2_no_involution',2),('C2^2','generating_size2_with_involution',3),('C6','generating_size2_with_involution',2)]:
    got=len(by[name][k]); assert got==want
    print('source-table',name,k,got,'PASS')
for name,want in [('C4',2),('C5',2),('C6',3)]:
    got=by[name]['ordinary_max_cardinality']; assert got==want
    print('OEIS A211316 maximum size, not count',name,got,'PASS')
Path(__file__).with_name('RESULTS.json').write_text(json.dumps(results,indent=2)+'\n')
