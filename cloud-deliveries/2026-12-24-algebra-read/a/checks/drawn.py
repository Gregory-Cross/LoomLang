"""Drawn systems, right and damaged evidence: the answer must be what fractions in Python say about this evidence."""
import sys;sys.path.insert(0,'.')
from common import *;from size import *
import random
t=json.load(open(sys.argv[3]));g=random.Random(int(sys.argv[1]));N=int(sys.argv[2]);kinds={};wrong=0
def elim(n,A):
    M=[[F(a) for a in r]+[F(i==k) for k in range(len(A))] for i,r in enumerate(A)];k=0;piv=[]
    for j in range(n):
        p=next((i for i in range(k,len(M)) if M[i][j]),None)
        if p is None:continue
        M[k],M[p]=M[p],M[k];q=M[k][j];M[k]=[a/q for a in M[k]]
        for i in range(len(M)):
            if i!=k and M[i][j]:
                c=M[i][j];M[i]=[a-c*b for a,b in zip(M[i],M[k])]
        piv.append(j);k+=1
    for r in M[k:]:
        if r[n]:y=r[n+1:];return 'none',y
    x=[F(0)]*n
    for i,j in enumerate(piv):x[j]=M[i][n]
    return 'solution',x
for _ in range(N):
    n,m=g.randint(0,4),g.randint(0,4);b=g.choice([1,2,9,10**12]);A=[[g.randint(-b,b) for _ in range(n+1)] for _ in range(m)]
    if m>1 and g.random()<.4:
        c=g.randint(-3,3);A[-1]=[c*a for a in A[0]];A[-1][n]+=g.choice([0,1])
    kind,v=elim(n,A);d=lcm(*(q.denominator for q in v));v=[int(q*d) for q in v];how='right'
    if g.random()<.5:
        how=g.choice(['number','sign','d','length','kind','row'])
        if how=='number' and v:v[g.randrange(len(v))]+=g.choice([-1,1])
        elif how=='sign' and v:i=g.randrange(len(v));v[i]=-v[i]
        elif how=='d':d=g.choice([0,1,d+1])
        elif how=='length':v=v[:-1] if g.random()<.5 else v+[0]
        elif how=='kind':kind={'none':'solution','solution':'none'}[kind]
        elif how=='row' and A:A[g.randrange(m)][g.randrange(n+1)]+=1
    if kind=='solution':ok=d>0 and len(v)==n and all(sum(a*w for a,w in zip(r,v))==r[n]*d for r in A)
    else:ok=len(v)==m and all(sum(A[i][j]*v[i] for i in range(m))==0 for j in range(n)) and sum(A[i][n]*v[i] for i in range(m))!=0
    due=('linear.%d(⟨⟩)'%(kind=='none')) if ok else 'truth.0(⟨⟩)'
    r=run(start(t,value(n,A,kind,(v,d) if kind=='solution' else v)))[0]
    k=(how=='right',due);kinds[k]=kinds.get(k,0)+1
    if r!=due:wrong+=1;print('WRONG',n,A,kind,v,d,r,due)
print(N,'drawn, wrong',wrong,kinds)
