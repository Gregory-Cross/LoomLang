"""What checking costs beside solving. The rival is a simplex method in whole numbers with exact division (Edmonds): each entry one 2x2 determinant over the last pivot.
Only its products, differences and quotients are priced, by edition 4's rows, and nothing else: no reads, no calls, no comparisons. Every Loom program that solves this way pays more."""
import random
from common import *
from fractions import Fraction as F
from math import lcm
sys.path.insert(0,S+'/wA/examples/24-linear-inequalities'); import find
P23=json.load(open('p23.json'))
from theirs import conv,D7
bits=lambda x:max(1,abs(x).bit_length()); pw=lambda a,b:bits(2*(a+b+2))
def mul(x,y): a,b=bits(x),bits(y);R=a+b;return a+b+R+R+8*pw(a,b)+a*b+2*R
def add(x,y): a,b=bits(x),bits(y);R=max(a,b)+1;return a+b+3*R+4*pw(a,b)          # at most the row's price less its header
def div(x,y):
    a,b=bits(x),bits(y)
    if a<b:return a+b+(a+4)+8*pw(a,b)+a+4
    B,K=b+1,a-b+1;return a+b+(a+4)+B+K+8*pw(a,b)+B+K*(B+1)+b+a+4
class Rival:
    def __init__(s): s.w=0
    def solve(s,M,b,c):
        """largest c.z, M z<=b, z>=0, b>=0 whole numbers; dictionary form, Dantzig's rule"""
        m,n=len(M),len(c);T=[[*r,v] for r,v in zip(M,b)]+[[-x for x in c]+[0]];q=1;base=[n+i for i in range(m)];non=list(range(n));k=0
        while True:
            j=min(range(n),key=lambda j:T[-1][j])
            if T[-1][j]>=0:return F(T[-1][-1],q),k
            rs=[i for i in range(m) if T[i][j]>0]
            if not rs:return None,k
            r=min(rs,key=lambda i:(F(T[i][-1],T[i][j]),base[i]));p=T[r][j];k+=1
            for i in range(m+1):
                if i==r:continue
                f=T[i][j]
                for h in range(n+1):
                    if h==j:continue
                    x,y=p*T[i][h],f*T[r][h];s.w+=mul(p,T[i][h])+mul(f,T[r][h])+add(x,y);z=x-y
                    if q!=1:s.w+=div(z,q)
                    assert z%q==0;T[i][h]=z//q
                T[i][j]=-f
            T[r][j]=q;q=p;base[r],non[j]=non[j],base[r]
def family(n,rnd):
    """n products, n materials: largest gain; whole numbers 1..9, stocks 50..99"""
    A=[[rnd.randint(1,9) for _ in range(n)] for _ in range(n)];b=[rnd.randint(50,99) for _ in range(n)];c=[rnd.randint(1,9) for _ in range(n)];return A,b,c
if __name__=='__main__':
    print('largest gain with n products and n materials, 2n rows; work/construction')
    for n in (2,3,6,12):
        rnd=random.Random(n);A,b,c=family(n,rnd)
        rows=[[a,'<=',v] for a,v in zip(A,b)]+[[[int(i==j) for j in range(n)],'>=',0] for i in range(n)]
        R_=[([F(x) for x in a],s,F(v)) for a,s,v in rows];w,x,y=find.solve(n,R_,[F(v) for v in c]);v=sum(p*q for p,q in zip(map(F,c),x))
        d={'question':{'unknowns':n,'rows':rows,'claim':'largest','of':c,'value':str(v)},'evidence':{'point':[str(t) for t in x],'multipliers':[str(t) for t in y]}}
        a,p,by,_=mine(d);assert a=='system.2(⟨⟩)',a
        val,_=R.adapt('inequalities',d);th=[raw(t,prog=D7) for t,_ in conv(val)];tw=[sum(t[1][i] for t in th) if all(t[1] for t in th) else None for i in(0,1)]
        riv=Rival();got,k=riv.solve(A,b,c);assert got==v
        print(n,'here',p,'%.1f MiB'%(by/2**20),'| 0657, two runs',tw,'| rival, arithmetic only',riv.w,'in',k,'steps')
    print('equations only: a solution; none')
    z=lambda v:R.tag('signed',int(v<0),abs(v))
    for n in (3,6,12):
        rnd=random.Random(n);A=[[rnd.randint(-9,9) for _ in range(n)] for _ in range(n)];w=[rnd.randint(-9,9) for _ in range(n)]
        B=tuple(tuple(map(z,[*r,sum(p*q for p,q in zip(r,w))])) for r in A);eq=R.tag('relation',2)
        a,p,_=raw((n,B,(eq,)*n,R.tag('evidence',0,(tuple(map(z,w)),1))));e=raw((n,B,R.tag('evidence',0,(tuple(map(z,w)),1))),prog=P23);print(n,a,p,'program 23 of algebra-read',e[0],e[1])
