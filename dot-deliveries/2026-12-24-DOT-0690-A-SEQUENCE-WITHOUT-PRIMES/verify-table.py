"""Independent exact arithmetic check of the finite, named demonstration table."""
import json,math,sys
from pathlib import Path
j=json.loads(Path(sys.argv[1]).read_text())
a,b,M=j['a'],j['b'],j['M']
rows=j['rows']
assert M>0 and math.gcd(a,b)==1
assert len({row[0] for row in rows})==len(rows)
def step(x,y,k,p):
    for _ in range(k):x,y=y,(x+y)%p
    return x,y
A=B=0;P=1
for p,r,s,y,v in rows:
    assert p>1 and p<min(a,b) and not any(p%d==0 for d in range(2,math.isqrt(p)+1))
    assert 0<=r<s and M%s==0
    assert step(a%p,b%p,r,p)==(0,y)
    assert step(0,y,s,p)==(0,v)
    assert step(0,1,s,p)[0]==0
    u,w=0,1
    for _ in range(r):u,w=(w-u)%p,u
    A+=P*((u-A)*pow(P,-1,p)%p);B+=P*((w-B)*pow(P,-1,p)%p);P*=p
assert A==a and (b-B)%P==0
assert all(any(i%s==r for p,r,s,_,_ in rows) for i in range(M))
x,y=a,b
for _ in range(9):x,y=y,x+y
divs=[p for p,r,s,_,_ in rows if 9%s==r]
assert all(x%p==0 for p in divs)
print('PASS',len(rows),'prime rows,',M,'positions, gcd1, both starts exceed max p; CRT modulus',P)
print('T10',x,'divisors',divs)
