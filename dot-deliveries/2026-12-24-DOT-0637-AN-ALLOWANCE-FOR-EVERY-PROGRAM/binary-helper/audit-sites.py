import collections, pathlib, json, hashlib
from bound import C
P=pathlib.Path(__file__).resolve().parents[2]/'inputs/examples/13-code-distance/program.json'
assert hashlib.sha256(P.read_bytes()).hexdigest()=='239d4474990a1c6f1a7ae1bf42a051deead64f00053a3be404195f21d862c0b6'
d=json.loads(P.read_text())['program']['definitions']
for name in [x for x in C if x!='eq-le-lt']+['eq','le','lt']:
    row=d[name]; sites=row['sites']; refs=collections.Counter(); counts=[0]*6
    def visit(k):
        refs[k]+=1
        e=sites[k]; t=e[0]
        if t in ('literal','local'): counts[0]+=1;return
        if t=='prim':
            counts[{'compare':1,'add':2}[e[1]]]+=1;children=e[2]
        elif t=='call': counts[0]+=1;children=e[2]
        elif t=='get': counts[3]+=1;children=e[1:]
        elif t=='length': counts[4]+=1;children=e[1:]
        elif t=='case': counts[5]+=1;children=[e[3]]
        elif t=='let': children=e[1:]
        elif t=='case_of': children=[e[1]]+[v for j,v in e[3]]+([e[4]] if e[4] is not None else [])
        else: raise AssertionError(t)
        for child in children: visit(child)
    visit(row['root'])
    assert len(refs)==len(sites) and all(v==1 for v in refs.values()),name
    expected=C['eq-le-lt' if name in ('eq','le','lt') else name]
    assert tuple(counts)==expected,(name,counts,expected)
    print(name,tuple(counts),'tree occurrences',sum(refs.values()))
