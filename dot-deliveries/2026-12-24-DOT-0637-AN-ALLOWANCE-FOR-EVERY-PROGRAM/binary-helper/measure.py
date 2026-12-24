"""Tiny direct mathematical reference model of the graph, E3 common rows.
Only well-defined synthetic binary certificates are evaluated."""
import json, pathlib, collections, hashlib
from bound import C,bits,allowance,formula,right,counts
P=pathlib.Path(__file__).resolve().parents[2]/'inputs/examples/13-code-distance/program.json'
assert hashlib.sha256(P.read_bytes()).hexdigest()=='239d4474990a1c6f1a7ae1bf42a051deead64f00053a3be404195f21d862c0b6'
raw=json.loads(P.read_text())
defs=raw['program']['definitions']; pool=raw['pool']
def tag(name,j,payload=()): return ('case',name,j,payload)
def is_case(x): return type(x) is tuple and len(x)==4 and x[0]=='case'
def tup(x): return type(x) is tuple and not is_case(x)
none=tag('option',0)
def val(k):
    v=pool[k]
    if type(v) is int: return v
    if v[0]=='tuple': return tuple(map(val,v[1]))
    if v[0]=='case': return tag(v[1],v[3],val(v[4]))
    raise ValueError(v)
def head(x): return bits(x) if type(x) is int else 1
def walk(inp):
    W=1; K=0; acts=collections.Counter(); events=collections.Counter()
    def pay(t,w,c=0):
        nonlocal W,K
        W+=w;K+=c; events[t]+=1
    def call(name,args):
        d=defs[name]; acts[name]+=1
        env={name+'.'+p:a for p,a in zip(d['parameters'],args)}
        def site(key,env):
            e=d['sites'][key]; t=e[0]
            if t=='local': pay(t,1);return env[e[1]]
            if t=='literal': pay(t,1);return val(e[1])
            if t=='call':
                xs=[site(s,env) for s in e[2]];pay(t,1);return call(e[1],xs)
            if t=='let':
                v=site(e[1],env);return site(e[2],{**env,name+'.'+key:v})
            if t=='case_of':
                v=site(e[1],env)
                if not is_case(v) or v[1]!=e[2]: return none
                for j,ss in e[3]:
                    if j==v[2]: return site(ss,env)
                return none if e[4] is None else site(e[4],env)
            if t=='case':
                v=site(e[3],env);pay(t,head(v)+2,2);return tag(e[1],e[2],v)
            if t=='length':
                v=site(e[1],env)
                if not tup(v):pay(t,head(v)+1);return none
                pay(t,bits(len(v))+1,bits(len(v)));return len(v)
            if t=='get':
                v=site(e[1],env);i=site(e[2],env)
                if not tup(v) or type(i) is not int or i>=len(v):pay(t,head(v)+head(i)+1);return none
                pay(t,2+bits(i));return v[i]
            assert t=='prim'
            x,y=[site(s,env) for s in e[2]];op=e[1]
            if type(x) is not int or type(y) is not int:pay(op,head(x)+head(y)+1);return none
            a,b=bits(x),bits(y);m=max(a,b);p=bits(2*(a+b+2))
            if op=='compare':
                pay(op,a+b+4+4*p+(2*m if a==b else 0),2)
                return tag('order',0 if x<y else 1 if x==y else 2)
            if op=='add':
                v=x+y;pay(op,a+b+3*(m+1)+4*p,bits(v));return v
            raise AssertionError(op)
        return site(d['root'],env)
    r=call('check',(inp,))
    return r,W,K,dict(acts),dict(events)

def mk(m,n):
    if m==1 and n==3: G=((1,1,1),);d=3
    else: G=tuple(tuple(int(i==j) for j in range(n)) for i in range(m));d=1
    W=tuple(tuple(sum(G[i][j] for i in range(m) if s>>i&1)%2 for j in range(n)) for s in range(1<<m))
    co=(1,)+(0,)*(m-1);return n,G,d,0,(co,W[1]),W
out=[]
for m,n in [(1,3),(2,3),(3,3),(4,4),(5,5),(6,6),(7,7)]:
    x=mk(m,n);assert right(x)
    r,W,K,acts,events=walk(x);assert r==tag('code',0)
    uw,uc=formula(x);assert W<=uw and K<=uc
    pcut=allowance(n,m,x[2],P_override=m);bcut=allowance(n,m,x[2],B_override=1)
    out.append(dict(m=m,n=n,d=x[2],answer=r,exact_model=[W,K],formula=[uw,uc],ratio=[uw/W,uc/K],P_cut=pcut,B_cut=bcut,P_cut_fails=pcut[0]<W or pcut[1]<K,B_cut_fails=bcut[0]<W or bcut[1]<K,activations=acts,events=events))
for o in out: print(o['m'],o['n'],o['exact_model'],o['formula'],o['ratio'],o['P_cut'],o['P_cut_fails'],o['B_cut'],o['B_cut_fails'])
(pathlib.Path(__file__).parent/'MEASURE.json').write_text(json.dumps(out,indent=2)+'\n')
