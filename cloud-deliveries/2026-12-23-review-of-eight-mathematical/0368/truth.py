"""Decides the eight identities and any submitted certificate without the checker: exact sums and exact term values."""
from lib import *
from fractions import Fraction as Q
def C(a,b): return comb(a,b) if 0<=b<=a else 0
def ff(k,j):
    r=1
    for i in range(j): r*=k-i
    return r
# n = the real row number; par = further parameters
TERM={'row':lambda n,k:C(n,k),'squares':lambda n,k:C(n,k)**2,'vandermonde':lambda n,k,m,r:C(n,k)*C(m,r-k),
 'alternating':lambda n,k:(-1)**k*C(n,k),'first-moment':lambda n,k:k*C(n,k),'second-factorial':lambda n,k:k*(k-1)*C(n,k),
 'hockey-stick':lambda k,r:C(k,r),'partial-alternating':lambda n,k:(-1)**k*C(n,k)}
RHS={'row':lambda n:2**n,'squares':lambda n:C(2*n,n),'vandermonde':lambda n,m,r:C(n+m,r),'first-moment':lambda n:n*2**(n-1) if n else 0,'second-factorial':lambda n:n*(n-1)*2**(n-2) if n>1 else 0}
N0={'row':lambda:0,'squares':lambda:0,'vandermonde':lambda m,r:max(0,r-m),'first-moment':lambda:1,'second-factorial':lambda:2}
def params(name,B): return [(m,r) for m in range(B+1) for r in range(2*B+1)] if name=='vandermonde' else [()]
def ev(p,x): return sum(v*x[0]**e[0]*x[1]**e[1]*x[2]**e[2]*x[3]**e[3] for e,v in p.d.items())
def points(name,B):
    """(x, V(k), V(k+1), T(k)): x=(N,k,m,r); k from -2 to beyond the upper edge; each exact"""
    if name in N0:
        for par in params(name,B):
            for n in range(N0[name](*par),N0[name](*par)+B+1):
                H1=RHS[name](n+1,*par); H0=RHS[name](n,*par); V=lambda k:Q(TERM[name](n+1,k,*par),H1) if k>=0 else Q(0)
                for k in range(-2,n+4):
                    m,r=par or (0,0); yield (n+1,k,m,r),V(k),V(k+1),V(k)-(Q(TERM[name](n,k,*par),H0) if k>=0 else 0)
    elif name=='hockey-stick':
        for r in range(B+1):
            for k in range(r,r+B+2): yield (0,k,0,r),Q(C(k,r)),Q(C(k+1,r)),Q(C(k,r))
    else:
        for n in range(1,B+1):
            for k in range(-2,n+3): V=lambda k:Q((-1)**k*C(n,k)) if k>=0 else Q(0); yield (n,k,0,0),V(k),V(k+1),V(k)
class Truth:
    """true(values): D' never 0, G(k+1)-G(k)=T(k) at every point, tag, base and claimed right side right"""
    def __init__(s,f,B=None):
        s.f=f; name=f[0]; vs,Z,A_,B_,dl,D,base,norm=DESC[name]; s.norm=norm; s.base=base
        s.den,basis,_,_,_=expected(f); s.nd=len(s.den); s.nb=len(basis); B=B or (3 if name=='vandermonde' else 8)
        ds=[full(e,vs) for e,_ in s.den]; bs=[Z*full(e,vs) for e in basis]; s.pts=[]
        seen=set()
        for x,v,v1,t in points(name,B):
            y=(x[0],x[1]+1,*x[2:]); row=([ev(d,x) for d in ds],[ev(b,y)*v1-ev(b,x)*v for b in bs],t)
            key=(tuple(row[0]),tuple(row[1]),t)
            if key not in seen: seen.add(key); s.pts.append(row)
        s.L=3+2*(s.nd+s.nb)+(2*(f[2]+1) if norm else 0)
    def why(s,a):
        if type(a) is not tuple or len(a)!=s.L or any(type(x) is not int for x in a): return 'shape'
        if a[0]!=IDX[s.f[0]]: return 'tag'
        if a[1:3]!=s.base: return 'base'
        w=[a[i]-a[i+1] for i in range(3,s.L,2)]; d,c,q=w[:s.nd],w[s.nd:s.nd+s.nb],w[s.nd+s.nb:]
        for u,v,t in s.pts:
            z=sum(map(int.__mul__,d,u))
            if z==0: return 'zero denominator'
            if sum(x*y for x,y in zip(c,v))!=z*t: return 'terms'
        if s.norm:
            for x in range(len(q)+1):
                if sum(b*ff(x,j) for j,b in enumerate(q))!=1: return 'right side'
        return 'true'
if __name__=='__main__':
    # the paper: sums, lemma, bases, edges, with every zero case, in stated boxes
    c={}
    for f in FAM:
        name=f[0]; vs,Z,A_,B_,dl,D,base,norm=DESC[name]; bad=0; n_=0; B=6 if name=='vandermonde' else 30
        core=sum((x*full(e,vs) for x,e in zip(SOL[name],monos(len(vs),f[1]))),P({}))*Z
        for x,v,v1,t in points(name,B):
            y=(x[0],x[1]+1,*x[2:]); d=ev(D,x); n_+=1
            bad+= d<=0 or ev(core,y)*v1-ev(core,x)*v!=d*t
            if v: b=ev(B_,x); bad+= b<=0 or (v1*b!=ev(A_,x)*v) or t*d!=ev(dl,x)*v
        print(name,'points',n_,'faults in ratio, difference, D>0, B>0, telescope:',bad)
    s=0; bad=0
    for name in RHS:
        for par in params(name,8):
            for n in range(0,31 if not par else 12): s+=1; bad+=sum(TERM[name](n,k,*par) for k in range(n+1))!=RHS[name](n,*par)
            if N0[name](*par)>=0: n=N0[name](*par); bad+= sum(TERM[name](n,k,*par) for k in range(n+1))!=RHS[name](n,*par) or (RHS[name](n,*par)==0)
    print('normalised sums against right side',s,'bad',bad)
    s=bad=0
    for n in range(0,25):
        for h in range(0,30):
            v=sum((-1)**k*C(n,k) for k in range(h+1)); s+=1
            bad+= v!=(1 if n==0 else (-1)**h*C(n-1,h))
        for r in range(0,30): s+=1; bad+= sum(C(k,r) for k in range(r,n+1))!=C(n+1,r+1)
    print('direct sums (alternating with every cutoff, hockey stick)',s,'bad',bad,'; at n=0 the partial sum is 1 for every cutoff h, not 0')
    # planted: a wrong certificate and a right one with D = 0
    for f in FAM:
        T=Truth(f); a=list(valid(f)); assert T.why(tuple(a))=='true'
        k=3+2*T.nd; a[k]+=1; w1=T.why(tuple(a)); z=list(valid(f)); z[3:k+2*T.nb]=[0]*(k+2*T.nb-3); print(name:=f[0],'valid true; numerator+1 ->',w1,'; all D and P zero ->',T.why(tuple(z)))
