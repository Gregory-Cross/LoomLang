"""Exact independent verifier for the independently rediscovered table."""
import sys,json,math
from pathlib import Path
j=json.loads(Path(sys.argv[1]).read_text())
a,b,M,rows=j["a"],j["b"],j["M"],j["rows"]
assert math.gcd(a,b)==1 and len({p for p,r,s in rows})==len(rows)
for p,r,s in rows:
    assert 1<p<min(a,b) and not any(p%d==0 for d in range(2,math.isqrt(p)+1))
    assert 0<=r<s and M%s==0
    x,y=a%p,b%p
    for _ in range(r):x,y=y,(x+y)%p
    assert x==0
    x,y=0,1
    for _ in range(s):x,y=y,(x+y)%p
    assert x==0
assert all(any(i%s==r for p,r,s in rows) for i in range(M))
print("PASS",len(rows),"distinct prime rows, all",M,"remainders, two recurrence-zero checks per row, starts larger than divisors, gcd1")
