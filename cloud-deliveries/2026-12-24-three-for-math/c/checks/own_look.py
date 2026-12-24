"""My own look at the two formulas of C, with inputs of the right form and nonsense inside; exactly the formula as allowance."""
import random
from common import *
bits=lambda x:max(1,x.bit_length())
P9=json.load(open(S+'/base/examples/09-shortest-walk/program.json'));P13=json.load(open(S+'/base/examples/13-code-distance/program.json'))
def f9(n,m,p,M): B=bits(max(6,m,(p+3)*M));k=9*m+3*n+2*p+10;return k*(25*B+18*bits(4*B+4)+55),k*(2*B+6)
def f13(n,m,d): B=bits(max(6,n,m,2**m,d));k=(n+2)*(2**m+2*m+4);return k*(25*B+20*bits(4*B+4)+62),k*(2*B+7)
def run3(value,prog,g):
    old=R.adapt;R.adapt=lambda k,x:(value,None)
    try:doc,b,_=R.make_start(prog,'value',{'data':0,'grant':{'W':g[0],'C':g[1]}},'a3b-pair')
    finally:R.adapt=old
    return go(doc,b)
rnd=random.Random(650);left=[1,1];n9=n13=0;bad=[]
def big(v):
    if type(v) is int:return v
    if len(v)==4 and v[0]=='case':return big(v[3])
    return max([0,*map(big,v)])
for t in range(150):
    n=rnd.randint(1,6);m=rnd.randint(0,9);top=rnd.choice([1,3,9,999,10**12]);r=lambda:rnd.randint(0,top)
    c=lambda:(lambda v:(v,0) if rnd.random()<.6 else (0,v))(r());V=lambda k:tuple(rnd.choice([0,1,r()]) for _ in range(k));ids=lambda:tuple(rnd.choice([rnd.randint(1,max(m,1)),rnd.randint(1,max(m,1)),r()]) for _ in range(rnd.randint(0,2*n+2)))
    G=tuple((rnd.randint(1,n),rnd.randint(1,n),c()) for _ in range(m));kind=t%3
    # half of them nearly right: all marks 1 and potentials 0 with costs from 0 on
    if t%2:G=tuple((u,v,(a,0)) for u,v,(a,b) in G)
    if kind==0:path=ids();e=(0,V(n) if t%4<2 else (1,)*n,V(n) if t%4<2 else (1,)*n,tuple(c() if t%4<2 else (0,0) for _ in range(n)),path);p=len(path)
    elif kind==1:e=(1,V(n));p=0
    else:a,b,d=ids(),ids(),ids();e=(2,r(),a,b,d);p=len(a+b+d)
    x=(n,rnd.randint(1,n),rnd.randint(1,n),G,e);M=max(n,big(x));g=f9(n,m,p,M);a,paid,_=run3(x,P9,g)
    # M: no number of the input is larger, and the tag of the kind counts as one of them
    if type(a) is tuple:bad.append((x,a))
    elif paid:left=[max(paid[0]/g[0],0) if i==0 else paid[1]/g[1] for i in(0,1)];n9+=1
for t in range(60):
    n,m=rnd.randint(1,7),rnd.randint(1,4);d=rnd.randint(0,9);bit=lambda k:tuple(rnd.randint(0,1) for _ in range(k));G=tuple(bit(n) for _ in range(m))
    W=[(0,)*n]
    for g_ in G:W+=[tuple(a^b for a,b in zip(w,g_)) for w in W]
    if t%2:W=[bit(n) for _ in W]
    w=bit(m);x=(n,G,d,0,(w,bit(n)),tuple(W));g=f13(n,m,d);a,paid,_=run3(x,P13,g);n13+=1
    if type(a) is tuple:bad.append((x,a))
print('150 runs of 09 (paid pair read in',n9,') and',n13,'of 13 with exactly the formula:',len(bad),'without an answer');print(bad[:2])
