from itertools import permutations
from collections import defaultdict
import json
from count import trace
def check_syntax(program,pool):
    names=program['definitions']; measured=defaultdict(int)
    for d,f in names.items():
        sites=f['sites']; params=f['parameters']
        assert len(params)==len(set(params)) and not set(params)&set(sites)
        visited=set()
        start={d+'.'+p for p in params}
        def walk(s,env):
            assert s in sites and s not in visited
            visited.add(s); node=sites[s];op,*a=node;measured[op]+=1
            if op=='local': assert a[0] in env; return
            if op=='literal': assert a[0] in pool; return
            if op=='let':
                walk(a[0],env);walk(a[1],env|{d+'.'+s});return
            if op=='case_of':
                walk(a[0],env); k={'order':3,'list':2}[a[1]]
                assert len(a[2])==k and {j for j,b in a[2]}==set(range(k)) and a[3] is None
                for i,(j,b) in enumerate(a[2]):walk(b,env|{d+'.'+s+'.b'+str(i)})
                return
            if op=='call':
                assert len(a[1])==len(names[a[0]]['parameters'])>0
                children=a[1]
                for ch in children:
                    while sites[ch][0]=='let':ch=sites[ch][2]
                    assert sites[ch][0] in ('literal','local','call','tuple','case','prim','get')
                measured['call-positions']+=len(children)
            elif op=='tuple':children=a[0]
            elif op=='case':
                assert a[0]=='list' and a[1] in (0,1);children=[a[2]]
            elif op=='get':children=a
            elif op=='prim':
                assert a[0] in ('add','sub','compare') and len(a[1])==2;children=a[1]
            else: raise AssertionError(op)
            if op in ('prim','get'):
                for c in children:
                    while sites[c][0]=='let':c=sites[c][2]
                    assert sites[c][0]!='case_of'
            for ch in children:walk(ch,env)
        walk(f['root'],start)
        assert visited==set(sites)
    assert len(names[program['entry']]['parameters'])==1
    print('static program audit PASS',len(names),'definitions',dict(measured))
def sep():
    cells=0
    for n in range(1,8):
        g={}
        for p in permutations(range(n)):
            cells+=1
            if cells>10000:raise RuntimeError('CAP separator')
            d=tuple(k for k in range(1,n) if p[k-1]>p[k])
            i=sum(p[a]>p[b] for a in range(n) for b in range(a+1,n))
            key=(trace(p),d)
            eq=i==sum(d)
            if key in g and g[key][0]!=eq:
                print('same type/desc predicate separator',n,key,g[key],(eq,p,i), 'visits',cells)
                return
            g.setdefault(key,(eq,p,i))
    print('no separator within bound')
def marginals():
    # F(n,i) Laurent polynomial in z, weight z^(inv-maj); append last letter
    F=[{0:1}];rows=[1];updates=0
    for n in range(2,10):
        out=[]
        for i in range(n):
            r=defaultdict(int)
            for j,d in enumerate(F):
                shift=n-1-i-((n-1) if j>=i else 0)
                for x,c in d.items():
                    updates+=1
                    if updates>2_000_000:raise RuntimeError('CAP margins')
                    r[x+shift]+=c
            out.append(r)
        F=out;rows.append(sum(f.get(0,0) for f in F))
    target=[t['total'] for t in json.load(open('COUNTS.json'))]
    assert rows==target
    print('independent standardized Laurent marginal PASS',rows,'updates',updates)
if __name__=='__main__':
    doc=json.load(open('PROGRAM.json'));check_syntax(doc['program'],doc['pool']);sep();marginals()
