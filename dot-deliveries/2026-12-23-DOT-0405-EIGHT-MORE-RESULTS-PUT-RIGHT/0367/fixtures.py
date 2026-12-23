"""Construct exact certificates, independently verify full integer change matrices with sealed 0354 library."""
from checker import *
from fractions import Fraction
from itertools import combinations
import collections,importlib.util,random
p=P.parent/'inputs'/'dot-deliveries/2026-12-23-DOT-0354-INTEGER-MATRICES-IN-NORMAL-FORM/snf.py'
r=next(r for r in json.loads((P/'INPUT_BINDINGS.json').read_text())['files'] if r['path'].endswith('NORMAL-FORM/snf.py'));assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
spec=importlib.util.spec_from_file_location('bound_snf',p);snf=importlib.util.module_from_spec(spec);spec.loader.exec_module(snf)
eye=snf.eye;mul=snf.mul;diag=snf.diag

def inv(A):
 n=len(A);a=[[Fraction(x) for x in A[i]+eye(n)[i]] for i in range(n)]
 for j in range(n):
  k=next(i for i in range(j,n) if a[i][j]);a[j],a[k]=a[k],a[j];z=a[j][j];a[j]=[v/z for v in a[j]]
  for i in range(n):
   if i!=j:
    z=a[i][j];a[i]=[x-z*y for x,y in zip(a[i],a[j])]
 b=[row[n:] for row in a];assert all(v.denominator==1 for row in b for v in row);return [[int(v) for v in row] for row in b]
def cert(A,m,n,U,V,D):
 Ui,Vi=inv(U),inv(V);B=mul(U,A,m,m,n);ds=[D[i][i] for i in range(min(m,n))];q=[y//x if x else 0 for x,y in zip(ds,ds[1:])];C=dict(m=m,n=n,A=A,D=D,U=U,Ui=Ui,V=V,Vi=Vi,B=B,q=q);assert all(snf.checks(C).values()),C;return C

def smith(A,m,n):
 M=copy.deepcopy(A);U=eye(m);V=eye(n)
 def rs(i,j):M[i],M[j]=M[j],M[i];U[i],U[j]=U[j],U[i]
 def ra(i,j,t):M[i]=[a+t*b for a,b in zip(M[i],M[j])];U[i]=[a+t*b for a,b in zip(U[i],U[j])]
 def rn(i):M[i]=[-v for v in M[i]];U[i]=[-v for v in U[i]]
 def cs(i,j):
  for R in (M,V):
   for row in R:row[i],row[j]=row[j],row[i]
 def ca(i,j,t):
  for R in (M,V):
   for row in R:row[i]+=t*row[j]
 for k in range(min(m,n)):
  nz=next(((i,j) for i in range(k,m) for j in range(k,n) if M[i][j]),None)
  if nz is None:break
  rs(k,nz[0]);cs(k,nz[1]);count=0
  while True:
   count+=1;assert count<10000
   if M[k][k]<0:rn(k)
   p=M[k][k];assert p>0
   restart=False
   for i in range(k+1,m):
    if M[i][k]:
     ra(i,k,-(M[i][k]//p))
     if M[i][k]:rs(i,k);restart=True;break
   if restart:continue
   for j in range(k+1,n):
    if M[k][j]:
     ca(j,k,-(M[k][j]//p))
     if M[k][j]:cs(j,k);restart=True;break
   if restart:continue
   bad=next(((i,j) for i in range(k+1,m) for j in range(k+1,n) if M[i][j]%p),None)
   if bad is None:break
   ra(k,bad[0],1)
 return cert(A,m,n,U,V,M)
def zm(A):return tuple(tuple(z(x) for x in r) for r in A)
def sm(C):return C['m'],C['n'],*(zm(C[k]) for k in ('A','D','U','Ui','V','Vi','B')),tuple(z(x) for x in C['q'])
def unmat(A):return [[iz(x) for x in r] for r in A]
def unsm(S):return dict(m=S[0],n=S[1],**{k:unmat(a) for k,a in zip(('A','D','U','Ui','V','Vi','B'),S[2:9])},q=list(map(iz,S[9])))
def complex_(n,tri=(),edges=()):
 T=tuple(sorted(tuple(sorted(s)) for s in tri));assert len(set(T))==len(T) and all(len(set(t))==3 and all(0<=v<n for v in t) for t in T)
 E=tuple(sorted(set(tuple(sorted(s)) for s in edges)|{e for t in T for e in combinations(t,2)}));assert all(len(e)==2 and e[0]<e[1]<n for e in E)
 J={x:i for i,x in enumerate(E)};F=tuple(t+(J[t[:2]],J[(t[0],t[2])],J[t[1:]]) for t in T)
 return E,F

def boundary(n,E,T):
 B1=[[int(v==b)-int(v==a) for a,b in E] for v in range(n)];B2=[[int(i==ab)+int(i==bc)-int(i==ac) for a,b,c,ab,ac,bc in T] for i in range(len(E))];assert mul(B1,B2,n,len(E),len(T))==[[0]*len(T) for _ in range(n)]
 return B1,B2

def forest(n,E):
 adj=[[] for _ in range(n)]
 for j,(a,b) in enumerate(E):adj[a].append((b,j));adj[b].append((a,j))
 F=[None]*n
 for v in range(n):
  if F[v] is not None:continue
  F[v]=(v,0,len(E));queue=[v]
  for u in queue:
   for a,j in sorted(adj[u]):
    if F[a] is None:F[a]=(v,F[u][1]+1,j);queue.append(a)
 return tuple(F)
def forestcert(n,E,T,F,nt):
 e=len(E);non=[v for v in range(n) if F[v][1]];roots=[v for v in range(n) if not F[v][1]];tree=[F[v][2] for v in non];order=non+roots
 sign={v:1 if E[F[v][2]][1]==v else -1 for v in non};spans={v:set() for v in range(n)}
 for v in range(n):
  u=v
  while True:
   spans[u].add(v)
   if F[u][1]==0:break
   a,b=E[F[u][2]];u=b if a==u else a
 U=[[int(w in spans[v]) for w in range(n)] for v in order];A1,A2=boundary(n,E,T);UA=mul(U,A1,n,n,e)
 V=[[0]*e for _ in range(e)]
 for i,v in enumerate(non):V[tree[i]][i]=sign[v]
 for j,p in enumerate(nt):
  V[p][len(non)+j]=1
  for i,v in enumerate(non):V[tree[i]][len(non)+j]=-UA[i][p]*sign[v]
 D=diag(n,e,[1]*len(non)+[0]*(min(n,e)-len(non)));c1=cert(A1,n,e,U,V,D)
 transformed=mul(c1['Vi'],A2,e,e,len(T));assert transformed[:len(non)]==[[0]*len(T) for _ in non]
 return c1,A2,transformed[len(non):]
def pivots(A,r,c):
 steps=[];M=copy.deepcopy(A);m,n=r,c
 while m and n:
  q=next(((i,j) for i in range(m) for j in range(n) if abs(M[i][j])==1),None)
  if q is None:break
  u,w=q;p=M[u][w];M=[[M[i][j]-p*M[i][w]*M[u][j] for j in range(n) if j!=w] for i in range(m) if i!=u];m-=1;n-=1;steps.append((u,w,zm(M)))
 return tuple(steps),smith(M,m,n)
def make(n,E,T):
 F=forest(n,E);used={a[2] for a in F if a[1]};nt=tuple(i for i in range(len(E)) if i not in used);c1,A2,A=forestcert(n,E,T,F,nt);r,c=len(nt),len(T);full=smith(A,r,c);steps,res=pivots(A,r,c)
 ds=[full['D'][i][i] for i in range(min(r,c)) if full['D'][i][i]];rd=[res['D'][i][i] for i in range(min(res['m'],res['n'])) if res['D'][i][i]];assert ds==[1]*len(steps)+rd
 rr=len(ds);claim=(sum(d==0 for _,d,p in F),r-rr,c-rr,tuple(d for d in ds if d>1));obj=n,E,T,F,nt,zm(A),steps,sm(res),claim
 return obj,dict(d1=c1,d2=A2,kernelSmith=full,unitSteps=len(steps),residual=res,claim=claim)
def independent(obj):
 try:
  n,E,T,F,nt,A,steps,res,cl=obj;assert type(n)==int and n>=0;assert tuple(sorted(set(E)))==E and all(type(a)==type(b)==int and 0<=a<b<n for a,b in E)
  assert tuple(sorted(set(t[:3] for t in T)))==tuple(t[:3] for t in T)
  for a,b,c,ab,ac,bc in T:assert 0<=a<b<c<n and all(0<=s<len(E) for s in (ab,ac,bc)) and E[ab]==(a,b) and E[ac]==(a,c) and E[bc]==(b,c)
  assert len(F)==n
  for v,(rt,depth,p) in enumerate(F):
   assert 0<=rt<n and 0<=depth<n
   if depth==0:assert rt==v and p==len(E)
   else:
    assert 0<=p<len(E) and v in E[p];u=next(x for x in E[p] if x!=v);assert F[u][0]==rt and F[u][1]<depth
  assert all(F[a][0]==F[b][0] for a,b in E);assert nt==tuple(i for i,(a,b) in enumerate(E) if F[a][2]!=i and F[b][2]!=i)
  A1,A2=boundary(n,E,T);M=unmat(A);r,c=len(nt),len(T);assert M==[A2[i] for i in nt]
  for u,w,X in steps:
   assert 0<=u<r and 0<=w<c and abs(M[u][w])==1;z=M[u][w];B=[[M[i][j]-z*M[i][w]*M[u][j] for j in range(c) if j!=w] for i in range(r) if i!=u];assert unmat(X)==B;M=B;r-=1;c-=1
  S=unsm(res);assert (S['m'],S['n'],S['A'])==(r,c,M) and all(snf.checks(S).values());D=[S['D'][i][i] for i in range(min(r,c)) if S['D'][i][i]];ans=(sum(d==0 for _,d,_ in F),r-len(D),c-len(D),tuple(x for x in D if x>1));assert ans==cl;return ans
 except (AssertionError,IndexError,TypeError,ValueError,KeyError,StopIteration):return None

def grid(a,b,twist):
 def V(i,j):
  if j==b:j=0;i=-i if twist else i
  return j*a+i%a
 tri=[]
 for j in range(b):
  for i in range(a):
   p,q,r,s=V(i,j),V(i+1,j),V(i,j+1),V(i+1,j+1);tri.extend([(p,q,s),(p,s,r)])
 return complex_(a*b,tri)

def manifold(E,T,n):
 # Each edge two facets and vertex links connected 2-regular; Euler tally independent of labels.
 C=collections.Counter(s for t in T for s in t[3:]);assert C=={i:2 for i in range(len(E))}
 for v in range(n):
  l=[tuple(x for x in t[:3] if x!=v) for t in T if v in t[:3]];adj=collections.defaultdict(set)
  for a,b in l:adj[a].add(b);adj[b].add(a)
  assert adj and all(len(x)==2 for x in adj.values());seen=set();q=[next(iter(adj))]
  for a in q:
   if a in seen:continue
   seen.add(a);q.extend(adj[a]-seen)
  assert seen==set(adj)
 return n-len(E)+len(T)

def shapes():
 cyc=[(0,1),(0,2),(1,2)];rp=[tuple(int(x)-1 for x in t) for t in ('356','456','246','235','145','125','134','234','126','136')];E,T=grid(3,3,True);assert manifold(E,T,9)==0
 P=complex_(6,rp);assert manifold(*P,6)==1
 return [('empty',0,*complex_(0),(0,0,0,())),('point',1,*complex_(1),(1,0,0,())),('two-points',2,*complex_(2),(2,0,0,())),('segment',2,*complex_(2,(),[(0,1)]),(1,0,0,())),('ring',3,*complex_(3,(),cyc),(1,1,0,())),('filled-triangle',3,*complex_(3,[(0,1,2)]),(1,0,0,())),('sphere',4,*complex_(4,combinations(range(4),3)),(1,0,1,())),('ring-plus-point',4,*complex_(4,(),cyc),(2,1,0,())),('RP2',6,*P,(1,0,0,(2,))),('Klein',9,E,T,(1,1,0,(2,)))]
def replace(x,i,y):return x[:i]+(y,)+x[i+1:]
def main():
 panel=[];evidence={};objects={};seen=set()
 def add(key,obj,expected,cohort):
  ans=independent(obj);assert ans==expected,(key,ans,expected);p=pack(obj);h=hashlib.sha256(encode(p)).hexdigest();assert h not in seen,key;seen.add(h);panel.append(dict(key=key,input=p,expected=pack(expected) if expected is not None else None,cohort=cohort))
 for name,n,E,T,exp in shapes():
  obj,C=make(n,E,T);assert obj[-1]==exp;objects[name]=obj;evidence[name]=C;add(name,obj,exp,'shape');print(name,n,len(E),len(T),exp,len(obj[6]),flush=True)
 # 120 false claims on correct tiny evidence, four distinct claim fields and varying positive values.
 for j in range(30):
  for field in range(4):
   obj=objects['ring'];cl=obj[-1];bad=(j+3,) if field==3 else j+3;add(f'false-{field}-{j:02}',replace(obj,8,replace(cl,field,bad)),None,'false-claim')
 # 120 independently malformed or wrong mathematical certificate fields.
 for j in range(20):
  a=objects['ring'];f=objects['filled-triangle'];N=a[0];e=len(a[1]);u=j+10
  change=[('edge',replace(a,1,replace(a[1],0,(0,u)))),('triangle',replace(f,2,replace(f[2],0,replace(f[2][0],3,u)))),('forest',replace(a,3,replace(a[3],1,(0,1,u)))),('nonTree',replace(a,4,(u,))),('matrix',replace(f,5,((z(u),),))),('inverse',replace(a,7,replace(a[7],5,((z(u),),))))]
  for name,bad in change:add(f'bad-{name}-{j:02}',bad,None,'bad-evidence')
 (P/'PANEL.json').write_bytes(encode(panel));(P/'SHAPES.json').write_bytes(encode(evidence));print('panel',len(panel),flush=True)
if __name__=='__main__':main()
