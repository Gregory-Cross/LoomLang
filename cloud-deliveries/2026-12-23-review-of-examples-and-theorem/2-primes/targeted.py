"""usage: targeted.py PROGRAM.json LABEL. Larger composites (Carmichael numbers, prime powers, squares, base-2 pseudoprimes, all composites <= 400):
all g in 0..n+3, q and t from the divisors of n-1 (and 0, n), e in 0..6, child: accepted certificate of any number met so far, or malformed."""
import json,sys,search,spec,time
p=json.load(open(sys.argv[1]));t0=time.time()
C=[561,1105,1729,2465,2821,341,645,1387,2047,625,729,961,1024,1331]+[n for n in range(4,401)]
C=sorted(n for n in set(C) if not spec.is_prime(n))
from interp import *
full=Fast(p);PR=CONST['prime'];tried=bad=0;near=0
def divs(m): return [d for d in range(1,m+1) if m%d==0]
import itertools
for n in C:
    # the strongest candidates: true factor list of n-1 with real child certificates (for composite q: every wrong child)
    f=spec.factor(n-1); 
    alt=[f,[(n-1,1)]]+[[(q*q,e//2)]+[x for x in f if x[0]!=q] for q,e in f if e%2==0]+[[x for x in f if x[0]!=q] for q,_ in f]+[[(q,e+d) if q==z else (q,e) for q,e in f] for z,_ in f for d in(-1,1)]
    alt+=[[(q,e),(q,0)] for q,e in f]+[[(1,1)]+f,f+[f[-1]]]
    for a in alt:
        if not a: continue
        rowsl=[]
        for q,e in a:
            chs=[spec.cert(q)] if spec.is_prime(q) else [K('pcert',0,()),spec.cert(3),spec.cert(7)]
            rowsl.append([(q,e,(n-1)//q if q else 0,c) for c in chs])
        for rs in itertools.product(*rowsl):
            for g in ([2,3,5,7,n-2,n-1,n,n+1,n+2] if n>700 else range(0,n+4)):
                tried+=1
                near+= pow(g,n-1,n)==1
                if full((n,K('claim',0,K('pcert',1,(g,tuple(sorted(rs,key=lambda r:r[0])))))))==PR: bad+=1;print('HOLE',n,g,rs)
print(sys.argv[2],'composites',len(C),'certificates',tried,'of them with g^(n-1)=1 mod n:',near,'accepted:',bad,'s',round(time.time()-t0,1))
