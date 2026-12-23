import sys,json;sys.path.insert(0,'shared');import refrun
from math import gcd,factorial
from fractions import Fraction
from collections import Counter
def parts(n,m=None):
    m=m or n
    if n==0: yield [];return
    for k in range(min(n,m),0,-1):
        for r in parts(n-k,k): yield [k]+r
def q(n):
    t=Fraction(0)
    for p in parts(n) if n else [[]]:
        z=1
        for k,c in Counter(p).items(): z*=k**c*factorial(c)
        t+=Fraction(2**(sum(a//2 for a in p)+sum(gcd(p[i],p[j]) for i in range(len(p)) for j in range(i))),z)
    return t
print([str(q(n)) for n in range(8)])
S=sys.argv[1]
d=json.load(open(S+'/src/0278/START-burnside.json'));h=d['admissions'][d['offered'][0]];root=d['pool'][h];print('root arity',len(root[1]))
def t(name,f):
    e=json.loads(json.dumps(d));f(e['pool'],e['pool'][h][1]);r=refrun.run(S+'/ref/ref',e);print(name,r.get('ending'),r.get('result'),r['W'],r.get('error'))
def dup(p,x):
    a=p[x[1]][1]; a[1]=a[0]
def swap(p,x):
    a=p[x[1]][1]; b=p[x[2]][1]; a[1],a[2]=a[2],a[1]; b[1],b[2]=b[2],b[1]
def swapR(p,x):
    b=p[x[2]][1]; b[1],b[2]=b[2],b[1]
t('duplicate P row',dup);t('rows swapped in P and R',swap);t('R rows swapped',swapR);t('missing row both',lambda p,x:(p[x[1]][1].pop(),p[x[2]][1].pop()))
