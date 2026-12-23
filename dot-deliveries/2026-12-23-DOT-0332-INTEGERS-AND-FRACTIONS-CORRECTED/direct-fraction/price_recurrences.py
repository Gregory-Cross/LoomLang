"""Independent direct recurrence check of funded fraction paths; no AST execution."""
import integer_prices as zc
from panel import pgcd,pk,pa,ps,R,plus
from library import *
from math import gcd
from fractions import Fraction
def Bh(x):return (x+2,2)
def T2(a,b):return a+b+3,3
def width(x):return bt(x)
def natural_eq(x,y):return plus(R(4),pk(x,y))
def natural_ok(x):return plus(R(7),pk(x,x))
def int_ok(n):return plus(R(2),natural_ok(n if n>=0 else -n-1))
def rawstat(n,d):
    assert d>0
    # length 2, shape comparison, Gets, payload type checks, denominator-zero test.
    return plus(R(4),(3,2),natural_eq(2,2),pk(1,1),R(10),R(3),int_ok(n),pk(1,1),R(3),natural_ok(d),pk(1,1),R(3),pk(d,0))
def stat(n,d):return plus(R(18),rawstat(n,d),pk(0,0),zc.size(n),pgcd(abs(n),d),pk(1,1))
def qquot(n,d):return plus(R(8),zc.ladder(n,d,1))
def red(n,d):
    x=abs(n);p=plus(R(4),zc.size(n),pk(x,0))
    if not x:return plus(p,R(2),T2(1,1))
    p=plus(p,R(2),pk(d,1))
    if d==1:return plus(p,R(2),T2(1,1))
    g=gcd(x,d);p=plus(p,R(5),pgcd(x,d),pk(g,1))
    if g==1:return plus(p,R(2),T2(1,bt(d)))
    q=x//g;mag=plus(R(2),Bh(bt(q))) if n>=0 else plus(R(3),zc.pn(q))
    return plus(p,R(8),qquot(x,g),qquot(d,g),mag,T2(1,bt(d//g)))
def raw(op,a,b):
    n,d=a;m,e=b
    if op=='mul':
        N=n*m;D=d*e;p=plus(R(22),zc.mul(n,m),zc.nmul(d,e),T2(1,bt(D)))
    else:
        N=n*e+m*d if op=='add' else n*e-m*d;D=d*e
        p=plus(R(32),zc.fromnat(e),zc.mul(n,e),zc.fromnat(d),zc.mul(m,d),getattr(zc,op)(n*e,m*d),zc.nmul(d,e),T2(1,bt(D)))
    return p,(N,D)
def normal(a):return plus(R(11),red(*a))
def core(op,a,b):
    p,rr=raw(op,a,b);return plus(R(4),p,normal(rr))
def cmpcore(a,b):
    n,d=a;m,e=b
    return plus(R(25),zc.fromnat(e),zc.mul(n,e),zc.fromnat(d),zc.mul(m,d),zc.cmp(n*e,m*d))
def eqcore(a,b):return plus(R(5),cmpcore(a,b))
def negcore(a):n,d=a;return plus(R(11),zc.neg(n),T2(1,bt(d)))
def recip(a):
    n,d=a;assert n
    return plus(R(14),Bh(bt(d)),zc.size(n),T2(1,bt(abs(n)))) if n>0 else plus(R(15),ps(d,1),Bh(bt(d-1)),zc.size(n),T2(1,bt(abs(n))))
def invcore(a):
    n,d=a;C=plus(R(7),zc.size(n),pk(abs(n),0))
    return plus(C,R(),Bh(1)) if not n else plus(C,R(2),recip(a),Bh(1))
def divcore(a,b):
    n,d=b;C=plus(R(7),zc.size(n),pk(abs(n),0))
    return plus(C,R(),Bh(1)) if not n else plus(C,R(4),recip(b),core('mul',a,(d if n>0 else -d,abs(n))),Bh(1))
def reduced(t):
    f=Fraction(*t);return f.numerator,f.denominator
def entry(op,p):
    if op=='fromint':
        n=unz(p);return plus(R(9),int_ok(n),pk(1,1),T2(1,1),Bh(1))
    if op=='read':
        n,d=unz(p[0]),p[1];return plus(R(10),rawstat(n,d),pk(0,0),normal((n,d)),Bh(1))
    if op in ('neg','inv'):
        a=unz(p[0]),p[1]
        return plus(R(10),stat(*a),pk(0,0),negcore(a),Bh(1)) if op=='neg' else plus(R(10),stat(*a),pk(0,0),invcore(a))
    a,b=tuple((unz(v[0]),v[1]) for v in p[:2])
    if op in ('add','sub','mul','cmp','div'):
        price=plus(R(24),stat(*a),stat(*b),pk(0,0),pk(0,0))
        if op=='div':return plus(price,divcore(a,b))
        return plus(price,cmpcore(a,b) if op=='cmp' else core(op,a,b),Bh(1))
    c=(unz(p[2][0]),p[2][1]);u,v=map(unz,p[3:]);N,D=c
    bez=plus(R(20),zc.mul(u,N),zc.fromnat(D),zc.mul(v,D),zc.add(u*N,v*D),Bh(1),zc.cmp(u*N+v*D,1))
    p_raw,rr=raw('add' if op=='checkadd' else 'mul',a,b)
    return plus(R(57),stat(*a),stat(*b),rawstat(*c),pk(0,0),pk(0,0),pk(0,0),int_ok(u),int_ok(v),pk(1,1),pk(1,1),pk(1,1),bez,p_raw,eqcore(rr,c))
def harmonic(op,n):
    a=(0,1);cost=plus(R(12),natural_ok(n),pk(1,1),Bh(1),T2(1,1),Bh(1))
    for k in range(1,n+1):
        rr=k;rem=n-k+1
        rr_cost,rawv=raw('add',a,(1,k))
        selected=core('add',a,(1,k)) if op=='harmeach' else rr_cost
        cost=plus(cost,R(11),pk(rem,0),pa(k,1),ps(rem,1),Bh(1),T2(1,bt(k)),selected)
        a=reduced(rawv) if op=='harmeach' else rawv
    cost=plus(cost,R(3),pk(0,0))
    return cost if op=='harmeach' else plus(cost,R(),normal(a))
if __name__=='__main__':
    rs=[json.loads(x) for p in sorted(D.glob('PREDICTIONS-*.jsonl')) for x in p.read_text().splitlines()]
    n=0;counts=Counter()
    for r in rs:
        if r['cohort'] in ('pair','valid-check','unary','raw'):
            p=entry(r['op'],unpack(r['payload']))
        elif r['cohort']=='harmonic':p=harmonic(r['op'],r['payload'])
        else:continue
        assert p==(r['W'],r['C']),(r['key'],r['op'],r['payload'],p,(r['W'],r['C']))
        n+=1;counts[r['cohort']]+=1
    print('Direct mathematical price recurrences PASS',n,dict(counts))
