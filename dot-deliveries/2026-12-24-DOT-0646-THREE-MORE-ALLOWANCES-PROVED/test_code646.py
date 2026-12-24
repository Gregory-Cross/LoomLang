"""Benign mathematical domain and price checks; use exact bound adapter and kernel output logs."""
import hashlib, importlib.util, json, re, sys
from pathlib import Path
from allow_code646 import allowance,entry,grant,valid,GRAPH_SHA256
d=Path(__file__).resolve().parent
adapter=Path(sys.argv[1]); assert hashlib.sha256(adapter.read_bytes()).hexdigest()=='9957e20845b8999de95f43db3a4253e60fcd5790a583cd86791898f0a90ae64c'
spec=importlib.util.spec_from_file_location('bound_run',adapter)
r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
def panel(m,n):
    G=[[1,1,1]] if m==1 else [[int(i==j) for j in range(n)]for i in range(m)]
    d=3 if m==1 else 1
    W=[[sum(G[i][j]for i in range(m)if s>>i&1)%2 for j in range(n)]for s in range(1<<m)]
    return dict(question=dict(n=n,G=G,d=d,claim='plain'),evidence=dict(witness=[[1]+[0]*(m-1),W[1]],lower=W))
def pairs(log):
    return [tuple(map(int,x))for x in re.findall(r'W := (\d+), C := (\d+)',Path(log).read_text())]
old=json.loads(Path(sys.argv[2]).read_text())[:5]
observed=pairs(sys.argv[3])
assert len(observed)==12 # two named samples and ten size controls
observed=observed[2:]
lean_grants=pairs(sys.argv[4])
assert len(lean_grants)==11
print('m n d actualW actualC grantW grantC ratioW ratioC oldW oldC')
for i,(m,n) in enumerate(((1,3),(2,3),(3,3),(4,4),(5,5))):
    data=panel(m,n)
    x,_=r.adapt('code',data); assert valid(x)
    for wrong in (0,1):
        if wrong:
            data['question']['d']+=1;x,_=r.adapt('code',data)
        assert valid(x)
        g=allowance(x)
        assert g==entry('13-code-distance',GRAPH_SHA256,x)==lean_grants[2*i+wrong]
        p=observed[2*i+wrong]; assert all(a<=b for a,b in zip(p,g))
        if not wrong: assert list(p)==old[i]['exact_model']
        print(m,n,x[2],*p,*g,f'{g[0]/p[0]:.4f}',f'{g[1]/p[1]:.4f}',*old[i]['formula'])
assert grant(0,0,0)==lean_grants[-1]
base,_=r.adapt('code',panel(1,3));assert valid(base)
n,G,d_,mode,wit,W=base
# All-shape false evidence admitted independently of verdict.
assert valid((n,G,d_,mode,((0,),wit[1]),W))
assert valid((n,G,d_,mode,wit,(W[0],(1,1,0))))
assert valid((n,G,0,mode,wit,W))  # model domain; base host adapter refuses d=0
assert valid((0,(),0,0,((),()),((),)))
# No formula outside its proof domain.
neg=[(n,G,d_,1,wit,W),(n,G,d_,False,wit,W),(n,G,d_,0,wit,W[:-1]),
     (n,G,d_,0,((0,0),wit[1]),W),(n,G,d_,0,wit,(W[0],(2,1,1))),
     (n,((2,1,1),),d_,0,wit,W),(n,G,-1,0,wit,W),(n,G,d_,0,((True,),wit[1]),W)]
for x in neg: assert entry('13-code-distance',GRAPH_SHA256,x) is None
assert entry('13-code-distance','0'*64,base) is None
assert entry('other',GRAPH_SHA256,base) is None
print('10/10 paired grant equality with Lean; 4/4 shape-preserving controls eligible; 10/10 out-of-domain/wrong-source controls no proved number')
