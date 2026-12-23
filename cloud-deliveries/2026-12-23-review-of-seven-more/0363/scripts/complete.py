"""Which small codes have an accepted certificate in each arm? All distinct codes (as sets of words) with n<=5 (any k), one basis each."""
import itertools,collections
from lib import *
from spec import *
def codes(n):
    seen={frozenset([0]):()};fr=[frozenset([0])]
    while fr:
        nx=[]
        for c in fr:
            for v in range(1,1<<n):
                if v not in c:
                    e=c|{x^v for x in c}
                    if e not in seen:seen[e]=seen[c]+(v,);nx.append(e)
        fr=nx
    return seen
for n in range(0,6):
    C=codes(n);t=collections.Counter();ob=[];ox=[];small=None
    for s,M in C.items():
        M=list(M);d=mind(M);G=tuple(vec(g,n) for g in M)
        if d is None:ob.append(((n,G,0,3,(),()),3,'rank0'));continue
        t['codes with a nonzero word']+=1;ob.append((plain(M,n,d),0,'plain'));ob.append(((n,G,d+1,1,wit(M,n,d),()),1,'too large'))
        D=dual(M,n);ok=False
        for q in(1,2,4):
            if d>=q and (d-q)%2==0 and (d-q)//2<=n:
                o=(n,G,d,2,wit(M,n,d),strong(D,n,q,(d-q)//2));g=spec(o);ok|=g==2;ob.append((o,g,'strong q=%d'%q))
        t['strong certificate exists' if ok else 'NO strong certificate']+=1
        odd=any(pc(x)&1 for x in s);t[('strong' if ok else 'no strong')+'; d '+('even' if d%2==0 else 'odd')+('; has odd word' if odd else '; all even')]+=1
        if not ok and small is None:small=(n,[format(g,'0%db'%n)[::-1] for g in M],d)
        X=extm(M,n);DX=dual(X,n+1);okx=False
        for q in(1,2,4):
            if d+1>=q and (d+1-q)%2==0:
                e=(tuple(vec(x,n+1) for x in X),strong(DX,n+1,q,(d+1-q)//2));o=(n,G,d,4,wit(M,n,d),e);g=spec(o,'x');okx|=g==4;ox.append((o,g,'extension'))
        t['extension %s, d %s'%('yes' if okx else 'no','even' if d%2==0 else 'odd')]+=1
    for L,w in((ob,'p'),(ox,'x')):
        if L:
            for (o,g,k),a in zip(L,fast([x[0] for x in L],w)):
                c=int(a[0][4:]) if a[0].startswith('code') else None;t['run %s: %s'%(k,('accepted' if g is not None else 'refused')+' as specified' if c==g else 'DIFFERS')]+=1
    print('n=%d: %d codes; %s; first without strong certificate: %s'%(n,len(C),dict(sorted(t.items())),small),flush=True)
