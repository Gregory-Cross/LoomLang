"""CODES.json: dimension, minimum, weight counts by own mask enumeration of the code AND by MacWilliams from the dual's enumeration (dual enumerated when 2^(n-k)<=2^20)."""
import json
from math import comb
from collections import Counter
from lib import *
from spec import msk,pc
def kraw(n,j,i):return sum((-1)**s*comb(i,s)*comb(n-i,j-s) for s in range(j+1))
for c in json.load(open(A+'/CODES.json')):
    n=c['n'];M=[msk(g) for g in c['G']];W=Counter(pc(x) for x in set(span(M)));size=sum(W.values());k=size.bit_length()-1;d=min(w for w in W if w)
    D=dual(M,n);assert all(pc(a&b)%2==0 for a in M for b in D) and len(D)==n-k
    mw='dual too large'
    if n-k<=20:
        V=Counter(pc(x) for x in span(D));mw={j:x for j in range(n+1) if (x:=sum(V[i]*kraw(n,j,i) for i in V)//2**(n-k))};mw='same' if mw==dict(W) else 'DIFFERENT'
    HA=sorted(span([msk(h) for h in c['H']]))==sorted(span(D)) if n-k<=20 else None
    print(c['name'],[n,k,d],'weights same:',{int(a):b for a,b in c['weights'].items()}==dict(W),'MacWilliams:',mw,'printed [k,d] same:',(c['dimension'],c['minimum'])==(k,d),'author H spans the dual:',HA)
