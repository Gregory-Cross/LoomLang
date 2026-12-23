from math import isqrt
from time import monotonic
def step(d,a0,m,z,a,p,q,r,s):
    M=z*a-m
    assert 0<=M<=a0 and 0<d-M*M
    Z,rem=divmod(d-M*M,z)
    assert not rem and 0<Z<=a0+M
    A=(a0+M)//Z
    P,Q=A*p+r,A*q+s
    assert A>=1 and P>p and Q>=q and (Q>q or s==0)
    assert P*q-p*Q==-(p*s-r*q)
    assert M*p-d*q==-Z*r and p-M*q==Z*s
    return M,Z,A,P,Q,p,q
def search(d,x=None,y=None,k=10000):
    a0=isqrt(d)
    assert a0*a0<d<(a0+1)**2
    state=(0,1,a0,a0,1,1,0)
    for i in range(k+1):
        m,z,a,p,q,r,s=state
        if p*p-d*q*q==1:
            return i,p,q, (x is None or (p,q)==(x,y))
        if i==k: return None
        state=step(d,a0,*state)
N=checks=steps=complete=max_q=0
for d in range(2,201):
    if isqrt(d)**2==d: continue
    i,p,q,ok=search(d)
    assert ok
    steps+=i; N+=1
    max_q=max(q,max_q)
    if q<=10001: complete+=1
    for y in range(1,min(q,10001)):
        x=isqrt(d*y*y+1)
        assert x*x!=d*y*y+1
        checks+=1
assert search(2,3,2,0) is None
assert search(2,3,2,1)==(1,3,2,True)
assert search(2,17,12,100)==(1,3,2,False)
print(f'd={N}; advances={steps}; exhaustive smaller-y tests={checks}; fully brute-checked radicands={complete}; max_q={max_q}; three budget/nonminimal controls passed')
