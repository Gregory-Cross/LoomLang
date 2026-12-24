import sys; sys.path.insert(0,sys.argv[1]); import allow_code650 as A
from fractions import Fraction
import itertools
def g(n,m,B,q,ax):
    c=[]
    def bits(x): c.append(1); return B if len(c)==1 else q
    A.bits=bits; return A.grant(n,m,0)[ax]
mon=[lambda n,m:n*2**m,lambda n,m:2**m,lambda n,m:n*m,lambda n,m:m,lambda n,m:n,lambda n,m:1]
names=['n2^m','2^m','nm','m','n','1']
def solve(f):
    pts=list(itertools.product((0,1),(0,1,2))); M=[[Fraction(t(n,m)) for t in mon]+[Fraction(f(n,m))] for n,m in pts]
    for i in range(6):
        p=next(r for r in range(i,6) if M[r][i]); M[i],M[p]=M[p],M[i]; M[i]=[x/M[i][i] for x in M[i]]
        for r in range(6):
            if r!=i: M[r]=[x-M[r][i]*y for x,y in zip(M[r],M[i])]
    return [int(r[6]) for r in M]
for ax in (0,1):
    z=solve(lambda n,m:g(n,m,0,0,ax)); b=[x-y for x,y in zip(solve(lambda n,m:g(n,m,1,0,ax)),z)]; q=[x-y for x,y in zip(solve(lambda n,m:g(n,m,0,1,ax)),z)]
    for nm,*t in zip(names,b,q,z): print('WC'[ax],nm,t)
    for n,m in((7,5),(3,8)): assert g(n,m,9,6,ax)==sum((9*x+6*y+w)*t(n,m) for x,y,w,t in zip(b,q,z,mon))
