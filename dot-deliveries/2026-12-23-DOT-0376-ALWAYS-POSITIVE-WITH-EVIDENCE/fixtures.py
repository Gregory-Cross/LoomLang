"""Exact rational proof construction and independent integer/fraction verification."""
from checker import *
from fractions import Fraction as Q
from math import lcm
from itertools import combinations,product

def qform(A,x):return sum(x[i]*A[i][j]*x[j] for i in range(len(A)) for j in range(len(A)))
def norm(x):
 h=lcm(*(v.denominator for v in x));return tuple(int(h*v) for v in x)
def rec(A):
 """Construct rational LDL or explicit negative rational point, zero pivot handled."""
 n=len(A);p=A[0][0] if n else Q(0)
 if n==0:return [],[],None
 if p<0:return None,None,[Q(1)]+[Q(0)]*(n-1)
 if p==0:
  j=next((j for j in range(1,n) if A[0][j]),None)
  if j is not None:
   a=A[0][j];c=A[j][j];t=(abs(c)//(2*abs(a))+1)*(-1 if a>0 else 1);x=[Q(0)]*n;x[0]=Q(t);x[j]=Q(1);assert qform(A,x)<0;return None,None,x
  L,d,x=rec([r[1:] for r in A[1:]])
  if x is not None:return None,None,[Q(0)]+x
  return [[Q(1)]+[Q(0)]*(n-1)]+[[Q(0)]+r for r in L],[Q(0)]+d,None
 b=[A[i][0] for i in range(1,n)];S=[[A[i+1][j+1]-b[i]*b[j]/p for j in range(n-1)] for i in range(n-1)];L,d,x=rec(S)
 if x is not None:return None,None,[-sum(v*y for v,y in zip(b,x))/p]+x
 return [[Q(1)]+[Q(0)]*(n-1)]+[[b[i]/p]+r for i,r in enumerate(L)],[p]+d,None

def zmat(A):return tuple(tuple(z(a) for a in r) for r in A)
def zvec(x):return tuple(map(z,x))
def unmat(A):return [[iz(a) for a in r] for r in A]
def det(A):
 # Independent exact fraction row-reduction determinant, used on all principal minors small forms.
 A=[list(map(Q,r)) for r in A];n=len(A);d=Q(1)
 for j in range(n):
  k=next((i for i in range(j,n) if A[i][j]),None)
  if k is None:return 0
  if k!=j:A[j],A[k]=A[k],A[j];d=-d
  p=A[j][j];d*=p
  for i in range(j+1,n):
   a=A[i][j]/p
   for k in range(j,n):A[i][k]-=a*A[j][k]
 assert d.denominator==1;return int(d)
def minors(A):
 n=len(A);ds=[det([[A[i][j] for j in I] for i in I]) for k in range(n+1) for I in combinations(range(n),k)];return min(ds),det(A),len(ds)
def cert(A):
 n=len(A);L,d,x=rec([list(map(Q,r)) for r in A])
 if x is not None:
  a=norm(x);assert any(a) and qform(A,a)<0;return n,zmat(A),2,zvec(a)
 h=lcm(*(a.denominator for r in L for a in r));k=lcm(*(a.denominator for a in d));T=[[int(a*h) for a in r] for r in L];w=[int(a*k) for a in d];mode=int(any(a==0 for a in d));x=()
 if mode:
  j=next(j for j,a in enumerate(d) if not a);r=[Q(0)]*n
  # Solve L^T x=e_j by reverse substitution, clear common denominator.
  for i in range(n-1,-1,-1):r[i]=int(i==j)-sum(L[k][i]*r[k] for k in range(i+1,n))
  a=norm(r);assert any(a) and all(sum(v*y for v,y in zip(row,a))==0 for row in A);x=zvec(a)
 return n,zmat(A),mode,(h,k,zmat(T),zvec(w),x)

def independent(obj):
 try:
  n,A,mode,C=obj;assert type(n)==type(mode)==int and n>=0 and 0<=mode<=2 and type(A)==tuple and len(A)==n and all(type(r)==tuple and len(r)==n for r in A);A=unmat(A);assert A==[list(r) for r in zip(*A)] if n else A==[]
  if mode==2:
   assert type(C)==tuple and len(C)==n;x=tuple(map(iz,C));assert any(x) and qform(A,x)<0;return 2
  h,k,T,w,x=C;assert type(h)==type(k)==int and h>0 and k>0 and type(T)==tuple and len(T)==n and all(type(r)==tuple and len(r)==n for r in T) and type(w)==tuple and len(w)==n
  L=[[Q(iz(v),h) for v in r] for r in T];d=[Q(iz(v),k) for v in w];assert all(L[i][j]==0 if j>i else L[i][j]==1 if j==i else True for i in range(n) for j in range(n));assert all(v>0 if mode==0 else v>=0 for v in d)
  assert all(sum(L[i][l]*d[l]*L[j][l] for l in range(n))==A[i][j] for i in range(n) for j in range(n))
  if mode==0:assert x==()
  else:
   assert type(x)==tuple and len(x)==n;x=tuple(map(iz,x));assert any(x) and all(sum(a*b for a,b in zip(r,x))==0 for r in A)
  return mode
 except (AssertionError,ValueError,IndexError,TypeError,ZeroDivisionError,KeyError):return None

def cartan(n,edges):
 E=set(tuple(sorted(e)) for e in edges);return [[2 if i==j else -1 if tuple(sorted((i,j))) in E else 0 for j in range(n)]for i in range(n)]
def An(n):return cartan(n,[(i,i+1) for i in range(n-1)])
def Dn(n):return cartan(n,[(i,i+1) for i in range(n-2)]+[(n-3,n-1)])
def En(n):return cartan(n,[(i,j) for i,j in ((0,2),(1,3),(2,3),(3,4),(4,5),(5,6),(6,7)) if j<n])
def impostor(M):return [[M*M-1,-M],[-M,1]]
def checkbox(M):
 A=impostor(M);B=M-2;values=[qform(A,(i,j)) for i,j in product(range(-B,B+1),repeat=2) if i or j];assert min(values)>0 and qform(A,(1,M))==-1;return B,len(values),min(values)
def replace(x,i,y):return x[:i]+(y,)+x[i+1:]
def main():
 panel=[];forms={};seen=set();objects={};boxes=[]
 def add(key,x,expected,cohort):
  assert independent(x)==expected,(key,independent(x),expected);q=pack(x);s=sha(encode(q));assert s not in seen,key;seen.add(s);panel.append(dict(key=key,input=q,expected=expected,cohort=cohort))
 def form(key,A,expected,cohort='form'):
  x=cert(A);assert independent(x)==expected;ds= minors(A)
  assert (expected==0 and ds[0]>0 or expected==1 and ds[0]==0 and ds[1]==0 or expected==2 and ds[0]<0),(key,ds)
  objects[key]=x;forms[key]=dict(A=A,n=len(A),mode=expected,det=ds[1],minPrincipal=ds[0],minors=ds[2],certificate=pack(x));add(key,x,expected,cohort);print(key,len(A),expected,ds,flush=True)
 for k,A in [('A2',An(2)),('A4',An(4)),('D4',Dn(4)),('D6',Dn(6)),('E6',En(6)),('E7',En(7)),('E8',En(8))]:form(k,A,0)
 form('rank-one',[[1,-1],[-1,1]],1);form('zero-scalar',[[0]],1);form('zero-pivot-negative',[[0,1],[1,0]],2)
 form('empty',[],0,'control');form('negative-scalar',[[-1]],2,'control');form('impostor-M7',impostor(7),2,'control');boxes.append((7,*checkbox(7)))
 # First school inequality is literally rank-one; other two distinct roots.
 form('school-CS3',[[2,-1,-1],[-1,2,-1],[-1,-1,2]],1,'inequality');form('school-strict',[[2,1],[1,2]],0,'inequality')
 # 12×20 distinct wrong roots, no re-use of true positives. Each impostor checked exhaustively on own box.
 for j in range(20):
  M=j+3;A=impostor(M);p=M*M-1;T=((z(p),z(0)),(z(-M),z(p)));boxes.append((M,*checkbox(M)))
  badPD=(2,zmat(A),0,(p,p,T,zvec((p*p,1)),()))
  badPSD=(2,zmat(A),1,(p,p,T,zvec((p*p,0)),zvec((1,M))))
  u=j+1;A1=[[u]];good=cert(A1);proof=good[3];AZ=cert([[0]]);badmat=((z(u),z(1)),(z(0),z(1)))
  B=cert([[u,0],[0,1]]);h,k,TT,w,x=B[3];upper=replace(TT,0,replace(TT[0],1,z(1)))
  rows=[('impostor-PD',badPD),('impostor-PSD',badPSD),('false-negative', (1,zmat(A1),2,zvec((1,)))),('zero-point',(1,zmat([[-u]]),2,zvec((0,)))),('nonsymmetric',replace(B,1,badmat)),('negative-weight',replace(good,3,replace(proof,3,zvec((-u,))))),('zero-h',replace(good,3,replace(proof,0,0))),('zero-k',replace(good,3,replace(proof,1,0))),('bad-diagonal',replace(good,3,replace(proof,2,((z(2),),)))),('upper-entry',replace(B,3,replace(B[3],2,upper))),('identity-mismatch',replace(good,1,zmat([[u+1]]))),('zero-kernel',(1,zmat([[0]]),1,(u,1,((z(u),),),(z(0),),(z(0),))))]
  for key,obj in rows:add(f'bad-{key}-{j:02}',obj,None,'wrong')
 (P/'FORMS.json').write_bytes(encode(forms));(P/'PANEL.json').write_bytes(encode(panel));(P/'LATTICE-BOXES.json').write_bytes(encode([dict(M=M,B=B,nonzero=count,min_q=least,witness=[1,M],negative=-1) for M,B,count,least in boxes]));print('panel',len(panel),'wrong',240,flush=True)
if __name__=='__main__':main()
