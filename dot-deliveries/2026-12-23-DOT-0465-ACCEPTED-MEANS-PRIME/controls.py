"""Independent arithmetic controls, no Loom or Lean evaluator claims."""
from math import gcd, isqrt

def isprime(n):
    return n >= 2 and all(n % i for i in range(2,isqrt(n)+1))

def step(q,row,plant=False):
    n,k,a = row
    return (q>1 and k>0 and n==k*q+1 and (n>q*q if plant else n<q*q)
            and 1<a<n and pow(a,n-1,n)==1
            and gcd(pow(a,k,n)-1,n)==1)

def check(rows,target,plant=False):
    q=2
    for row in rows:
        if not step(q,row,plant): return False
        q=row[0]
    return q==target

tests=[
    (0,[],False), (1,[],False), (2,[],True), (3,[],False),
    (3,[(3,1,2)],True), (5,[(5,2,2)],False), (9,[(9,4,8)],False),
    (561,[(561,280,2)],False),
    (13,[(4,1,3),(13,3,2)],False),
    (31,[(15,7,14),(31,2,3)],False),
    (7,[(3,1,2),(7,2,3)],True),
]
for n,rows,want in tests:
    got=check(rows,n)
    assert got==want
    print(n,rows,got)
assert step(15,(31,2,3))
print('inner 15 rejected; standalone final step 31 passes')
print('plant 15', check([(15,7,14)],15,True), 'original',check([(15,7,14)],15), 'prime',isprime(15))
assert check([(15,7,14)],15,True) and not check([(15,7,14)],15) and not isprime(15)
# Exact bounded reachability and a separate prime sieve, no assumption that 
# all primes are reachable. n increasing since k>=1.
limit=500
witnesses={2:[]}
for n in range(3,limit+1):
    for q in list(witnesses):
        if (n-1)%q or n>=q*q: continue
        k=(n-1)//q
        for a in range(2,n):
            if step(q,(n,k,a)):
                witnesses[n]=witnesses[q]+[(n,k,a)]
                assert check(witnesses[n],n)
                assert isprime(n)
                break
        if n in witnesses: break
prime=[n for n in range(2,limit+1) if isprime(n)]
print('bound',limit,'primes',len(prime),'reachable',len(witnesses))
print('reachable',list(witnesses))
print('unreachable',[n for n in prime if n not in witnesses])
assert next(n for n in prime if n not in witnesses)==5
