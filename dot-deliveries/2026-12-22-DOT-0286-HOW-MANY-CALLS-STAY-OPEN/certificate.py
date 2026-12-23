"""Finite author flow grammar, not E3 reader or compiler. Logical rank certificates."""
import hashlib,json
from pathlib import Path
# Flow tree expression constructors. Semantics: branch n>=k; choice arbitrary
# selected continuation; let evaluates init then body; form consumes child
# results; call evaluates argument child trees before transfer. Each transfer
# bounds the designated rank of the callee; source interpretation is separately
# proved for these reconstructed terms, not assumed for arbitrary E3.
def leaf():return ["leaf"]
def call(g,t="same",*args):return ["call",g,t,list(args)]
def let(a,b):return ["let",a,b]
def form(*xs):return ["form",list(xs)]
def guard(k,yes,no=None):return ["guard",k,yes,no or leaf()]
def choice(*xs):return ["choice",list(xs)]
def prog(entry,defs):return {"entry":entry,"defs":defs}

def scan(f,t,lower=0,tail=True):
    """Verify closed flow grammar, derive EVERY edge incl argument calls."""
    if not isinstance(t,list) or not t:raise ValueError("shape")
    k=t[0]
    if k=="leaf" and len(t)==1:return []
    if k=="call" and len(t)==4 and isinstance(t[1],str) and isinstance(t[3],list):
        g,x,children=t[1:]
        if x not in ("same","dec","tail","child","dec2","half","zero","any"):
            raise ValueError("unrecognized rank transfer")
        need={"dec":1,"tail":1,"child":1,"dec2":2,"half":2}.get(x,0)
        if lower<need:raise ValueError("unguarded rank transfer")
        e=[]
        for c in children:e+=scan(f,c,lower,False)
        return e+[(f,g,0 if tail and f==g else 1,x,lower)]
    if k=="let" and len(t)==3:
        return scan(f,t[1],lower,False)+scan(f,t[2],lower,tail)
    if k in ("form","choice") and len(t)==2 and isinstance(t[1],list) and (k=="form" or t[1]):
        return [e for c in t[1] for e in scan(f,c,lower,tail if k=="choice" else False)]
    if k=="guard" and len(t)==4 and type(t[1]) is int and t[1]>=0:
        return scan(f,t[2],max(t[1],lower),tail)+scan(f,t[3],lower,tail)
    raise ValueError("unknown expression")
def graph(p):
    if set(p)!={"entry","defs"} or not p["defs"] or p["entry"] not in p["defs"]:raise ValueError("program")
    e=[x for f,t in p["defs"].items() for x in scan(f,t)]
    if any(g not in p["defs"] for _,g,_,_,_ in e):raise ValueError("unknown callee")
    return e
def digest(p):
    return hashlib.sha256(json.dumps(p,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
def bound(h,n):
    if type(n)!=int or n<0:raise ValueError("rank")
    return h[1]*n+h[2] if h[0]=="A" else (max(1,n)-1).bit_length()+h[1]
def legal(h):
    return (
      isinstance(h,list) and ((len(h)==3 and h[0]=="A" and type(h[1]) is int and h[1]>=0 and type(h[2]) is int and h[2]>=1) or
      (len(h)==2 and h[0]=="L" and type(h[1]) is int and h[1]>=1)))
def sufficient(a,b,delta,t,lo):
    """Decision by sufficient inequalities for all natural n >= lo.
    transfer relation is an UPPER bound on m, not a mere sample.
    All potentials monotone, so check against maximal allowed m.
    """
    if b[0]=="A" and b[1]==0:return bound(a,lo)>=delta+b[2]
    if t=="any":return False
    if t=="zero":return bound(a,lo)>=delta+bound(b,0)
    d={"same":0,"dec":1,"tail":1,"child":1,"dec2":2,"half":1}[t]
    if a[0]==b[0]=="A":
        # for n>=2, ceil(n/2)<=n-1
        return lo>=d and a[1]>=b[1] and bound(a,lo)>=delta+bound(b,lo-d)
    if a[0]==b[0]=="L":
        if t=="half" and lo>=2:return a[1]+1>=delta+b[1]
        # log monotonicity; no guaranteed strict log gain for pred
        return a[1]>=delta+b[1]
    return False
def check(p,c):
    try:
        if set(c)!={"digest","pot"} or c["digest"]!=digest(p):return False
        h=c["pot"];es=graph(p)
        if set(h)!=set(p["defs"]) or not all(legal(x) for x in h.values()):return False
        return all(sufficient(h[f],h[g],w,t,lo) for f,g,w,t,lo in es)
    except (ValueError,TypeError,KeyError,IndexError,AttributeError):return False

def infer(p):
    """Restricted search: topologically schedule non-self edges, then try
    small fixed template family. Cannot prove mutual recursion; unknown.
    No inference search on checker path. More templates can be added later.
    """
    try:es=graph(p)
    except (ValueError,TypeError,KeyError,IndexError):return None
    done={};remaining=set(p["defs"])
    while remaining:
        cand=sorted(f for f in remaining if all(g==f or g in done for u,g,_,_,_ in es if u==f))
        if not cand:return None
        f=cand[0];remaining.remove(f)
        templates=([["A",0,b] for b in range(1,17)]
                   +[["L",b] for b in range(1,17)]
                   +[["A",a,b] for a in range(1,5) for b in range(1,17)])
        for h in templates:
            if all(sufficient(h,h if g==f else done[g],w,t,lo) for u,g,w,t,lo in es if u==f):
                done[f]=h;break
        else:return None
    c={"digest":digest(p),"pot":done}
    return c if check(p,c) else None
