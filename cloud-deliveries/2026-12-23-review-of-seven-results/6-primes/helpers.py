"""usage: helpers.py DELIVERY JUDGED.jsonl SECOND.jsonl. For faults in the arithmetic helpers without a difference so far: is the helper still right?
pow(g,e,n) for 3 <= n <= 26, 1 < g < n, 0 < e < n; mul(a,b) for 1 <= a,b <= 40; prod(lim,acc,q,k) for lim <= 30, acc <= lim, 2 <= q <= lim, k <= lim
(over the bound: any answer that is no positive number). Those that are wrong somewhere are listed: these need an argument or a search."""
import json,sys,collections
from interp import *;from quick import *;import faults
p=json.load(open(sys.argv[1]+'/PROGRAM-E3.json'));J={}
for f in sys.argv[2:]:
    for j in map(json.loads,open(f)): J[tuple(j[:4])]=j[4]
q=Quick(p);c=collections.Counter()
def pows(ns):
    for n in range(3,27):
        for g in range(2,n):
            for e in range(1,n):
                if ns['f_pow'](g,e,n)!=pow(g,e,n): return (g,e,n),ns['f_pow'](g,e,n)
def muls(ns):
    for a in range(1,41):
        for b in range(1,41):
            if ns['f_mul'](a,b)!=a*b: return (a,b),ns['f_mul'](a,b)
def prods(ns):
    for l in range(2,31):
        for a in range(1,l+1):
            for x in range(2,l+1):
                for k in range(0,l+1):
                    t=a*x**k;v=ns['f_prod'](l,a,x,k)
                    if t<=l and v!=t or t>l and type(v) is int and 0<v<=l: return (l,a,x,k),v
q.left[0]=10**9;assert not pows(q.ns) and not muls(q.ns) and not prods(q.ns)
for d,s,k,t,df in faults.faults(p):
    if J.get((d,s,k,t))!='none' or d in('rows','prime','check'): continue
    m=q.damaged(d,df);m.left[0]=10**8
    f=(muls if d in('mul','mulstep') else prods if d=='prod' else pows)
    try: r=f(m.ns)
    except (Stop,RecursionError): r='no end'
    c[d,'right' if r is None else 'wrong somewhere']+=1
    if r: print(d,s,k,t,r)
print(dict(c))
