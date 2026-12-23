"""Seeded input generator: 5 kinds. small, mid, huge, edge, bad."""
import random
from oracle import *
from interp import K,NONE
EDGE=[0,1,-1,2,-2,3,-3,4,-4,7,8,-7,-8,-9,15,16,17,-15,-16,-17,255,256,-255,-256,-257]
BAD=[0,1,5,(),(0,),(Z(1),),(Z(1),0),(Z(1),1),(Z(2),4),(Z(0),2),(Z(0),1,0),(Z(1),2,3),(1,2),(Z(1),Z(2)),(2,Z(1)),NONE,K('option',1,3),
 K('zrow',0,()),K('zrow',1,()),K('zrow',0,Z(1)),K('zrow',1,(1,)),K('zrow',1,NONE),K('zrow',0,(3,)),K('truth',1,()),K('truth',0,()),K('order',1,()),K('order',2,()),K('order',0,()),
 K('qout',0,(Z(1),2)),K('qout',0,Z(1)),K('qout',1,()),K('qout',2,()),K('qout',3,()),(K('zrow',0,()),1),(K('zrow',1,()),1),(Z(1),()),(Z(1),NONE),(Z(-1),0),(Z(0),0),(Z(-6),4),(NONE,1),((Z(1),2),(Z(1),2)),(Z(1),K('zrow',0,2))]
class G:
    def __init__(s,seed): s.r=random.Random(seed)
    def n(s,k):
        r=s.r
        if k=='edge': return r.choice(EDGE)
        if k=='small' or k=='bad': return r.randint(-40,40)
        if k=='mid': b=r.randint(1,70)
        else: b=r.randint(330,1000)
        v=r.getrandbits(b)|(1<<(b-1)) if r.random()<.8 else (1<<b)-r.randint(0,2)
        return -v if r.random()<.5 else v
    def f(s,k):
        n,d=s.n(k),abs(s.n(k)) or 1
        if s.r.random()<.1: n=0
        return fr(F(n,d))
    def args(s,op,k):
        r=s.r;o=op[5:] if op[:5]=='frac_' else op
        if o=='fromnat': x=[abs(s.n(k))]
        elif op in('neg','size','frac_fromint'): x=[Z(s.n(k))]
        elif o in('add','sub','cmp','mul','div') and op[:5]!='frac_':
            a,b=s.n(k),s.n(k);t=r.random()
            if t<.12: b=a
            elif t<.2: b=-a
            elif t<.3: a=b*r.randint(-9,9)
            elif t<.36: a=b*r.randint(-9,9)+r.choice([1,-1])
            elif t<.42: b=s.n('small')
            x=[Z(a),Z(b)]
        elif o=='check':
            a,b=s.n(k),s.n(k)
            if r.random()<.15:b=0
            if r.random()<.2:a=b*r.randint(-5,5)
            q,rr=euclid(a,b);t=r.random()
            if t<.12:q+=r.choice([1,-1])
            elif t<.24:rr+=r.choice([1,-1])
            elif t<.4:q-=1;rr+=b      # same relation a=qb+r, wrong remainder range
            elif t<.5:q+=1;rr-=b
            x=[Z(a),Z(b),Z(q),Z(rr)]
        elif o=='read':
            g=abs(s.n('small')) if r.random()<.7 else 1
            x=[(Z(s.n(k)*g),abs(s.n(k))*g)]
        elif o=='gcdpublic':
            g=abs(s.n('small'));x=[abs(s.n(k))*g,abs(s.n(k))*g]
            if r.random()<.1:x[r.randint(0,1)]=0
        elif o[:4]=='harm': x=[r.randint(0,30)]
        elif o in('neg','inv'): x=[s.f(k)]
        elif o=='solve':
            x=[s.f(k) for _ in range(6)]
            if r.random()<.25: q=val(s.f('small'));x[2]=fr(val(x[0])*q);x[3]=fr(val(x[1])*q)
        elif o[:5]=='check':
            a,b=s.f(k),s.f(k);c=val(a)+val(b) if o=='checkadd' else val(a)*val(b);C=fr(c)
            u,v=bez(c.numerator,c.denominator);t=r.random()
            if t<.15: u+=c.denominator;v-=c.numerator
            elif t<.25: u+=1
            elif t<.35: C=(C[0],C[1]+1);u,v=bez(zi(C[0]),C[1])
            elif t<.45: g=r.randint(2,5);C=(Z(zi(C[0])*g),C[1]*g)
            elif t<.5: C=(Z(-zi(C[0])),C[1]);u=-u
            x=[a,b,C,Z(u),Z(v)]
        else:
            a,b=s.f(k),s.f(k);t=r.random()
            if t<.12:b=a
            elif t<.24:b=fr(-val(a))
            x=[a,b]
        if k=='bad':
            for _ in range(r.choice([1,1,1,2])): x[r.randrange(len(x))]=r.choice(BAD)
        return x
