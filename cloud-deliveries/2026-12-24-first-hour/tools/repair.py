"""Does delivery B's converter ever turn a wrong solution into a right one? The answer of the real checker is compared with
the definition, worked out here from the owner's file and solution. usage: repair.py B_FOLDER EVALUATOR [plant]"""
import itertools,json,pathlib,random,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
B=pathlib.Path(sys.argv[1]).resolve();EV=str(pathlib.Path(sys.argv[2]).resolve());sys.path.insert(0,str(B))
import convert
if 'plant' in sys.argv:                     # a planted fault: a mate that is taken twice is dropped, as a "helpful" converter might
    old=convert.parse
    def bad(k,p,s):
        v=old(k,p,s)
        if k=='matching':
            seen=set()
            for i,m in enumerate(v[3]):
                if m in seen:v[3][i]=v[1]
                seen.add(m)
        return v
    convert.parse=bad
def ask(d):
    b=json.dumps(d).encode()
    p=subprocess.run([EV,d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],input=b,capture_output=True,timeout=60)
    return json.loads(p.stdout.splitlines()[-1])['projection'].get('result')
def matching():
    for bits in range(16):
        E=[(i,j) for n,(i,j) in enumerate(itertools.product((1,2),(1,2))) if bits>>n&1]
        for mates in itertools.product(range(4),repeat=2):
            for l,r in itertools.product(([],[1],[2],[1,2]),repeat=2):
                used=[(i+1,m) for i,m in enumerate(mates) if m]
                ok=all(e in E for e in used) and len({m for _,m in used})==len(used) and all(i in l or j in r for i,j in E) and len(l)+len(r)==len(used)
                yield 'matching',f'p bipartite 2 2 {len(E)}\n'+''.join(f'e {i} {j}\n' for i,j in E),{'mates':mates,'left':l,'right':r},1 if ok else 0
def flow():
    r=random.Random(610)
    for _ in range(1500):
        n=r.randint(2,4);A=[(r.randint(1,n),r.randint(1,n),r.randint(0,2)) for _ in range(r.randint(0,4))];s,t=r.sample(range(1,n+1),2)
        # half of the time a flow of value 0 to 2 is drawn that respects capacities, so that a yes occurs often enough
        f=[r.randint(0,c if r.random()<.9 else 3) for *_,c in A];cut=[i for i in range(1,n+1) if i==s and r.random()<.95 or i!=s and i!=t and r.random()<.5 or i==t and r.random()<.05]
        out=lambda v:sum(x for (a,b,_),x in zip(A,f) if a==v)-sum(x for (a,b,_),x in zip(A,f) if b==v)
        val=out(s) if out(s)>=0 and r.random()<.9 else r.randint(0,3)
        ok=all(x<=c for x,(*_,c) in zip(f,A)) and all(out(v)==0 for v in range(1,n+1) if v not in (s,t)) and out(s)==val and s in cut and t not in cut and sum(c for a,b,c in A if a in cut and b not in cut)==val
        yield 'flow',f'p max {n} {len(A)}\nn {s} s\nn {t} t\n'+''.join('a %d %d %d\n'%a for a in A),{'flows':f,'cut':cut,'value':val},1 if ok else 0
def sorting():
    r=random.Random(611)
    for _ in range(500):
        n=r.randint(1,4);C=[(r.randint(1,n),r.randint(1,n)) if r.random()<.04 else tuple(sorted(r.sample(range(1,n+1),2))) for _ in range(r.randint(0,7) if n>1 else 0)]
        def runs(x):
            x=list(x)
            for i,j in C:x[i-1],x[j-1]=sorted((x[i-1],x[j-1]))
            return x==sorted(x)
        want='truth.0(⟨⟩)' if any(i>=j for i,j in C) else 'yes' if all(map(runs,itertools.product((0,1),repeat=n))) else 'no'
        yield 'sorting',f'p comparators {n} {len(C)}\n'+''.join('c %d %d\n'%c for c in C),{},want
def one(c):
    k,text,sol,want=c
    with tempfile.TemporaryDirectory() as t:
        t=pathlib.Path(t);(t/'p').write_text(text);(t/'s').write_text(json.dumps(sol))
        got=ask(convert.start(k,convert.parse(k,t/'p',t/'s')))
    if k=='sorting':got={'sorting.0(⟨⟩)':'yes'}.get(got,'no' if str(got).startswith('sorting.1') else got)
    return k,want,got,text,sol
count={};bad=[]
with ThreadPoolExecutor(4) as pool:
    for k,want,got,text,sol in pool.map(one,itertools.chain(matching(),flow(),sorting())):
        count[k,want,got]=count.get((k,want,got),0)+1
        if want!=got:bad.append((k,want,got,text,sol))
for k in sorted(count,key=str):print('kind %s, by the definition %s, by the checker %s: %d'%(*k,count[k]))
print('differences:',len(bad),bad[:1] or '')
