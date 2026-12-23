"""Checks of my own root counter against products with known roots; plant: count without taking the square free part's place (multiplicity)"""
from common import *
import common
def mul(a,b):
    c=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b): c[i+j]+=x*y
    return c
rng=random.Random(1);bad=[0,0];n=2000
for _ in range(n):
    p=[rng.choice((-2,-1,1,3))];rs=[]
    for _ in range(rng.randrange(4)): r=Q(rng.randrange(-4,5),rng.randrange(1,4));rs.append(r);p=mul(p,[-r.numerator,r.denominator])
    for _ in range(rng.randrange(2)): b=rng.randrange(-2,3);p=mul(p,[b*b+rng.randrange(1,4),2*b,1])
    x,y=sorted((Q(rng.randrange(-9,10),2),Q(rng.randrange(-9,10),2)))
    if rng.random()<.3: x=None
    if rng.random()<.3: y=None
    inn=[r for r in rs if (x is None or r>x) and (y is None or r<=y)]
    bad[0]+=roots(tuple(p),x,y)!=len(set(inn));bad[1]+=roots(tuple(p),x,y)!=len(inn)
print(n,'products of known factors; my counter differs from the known number of distinct roots:',bad[0],'; from the number with multiplicity (planted):',bad[1])
