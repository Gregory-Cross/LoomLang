"""Find linear rational telescopers and emit exact coefficient equations for fixed families."""
import sympy as s, json, itertools, math
from pathlib import Path
PTH=Path(__file__).resolve().parent
N,k,m,r=s.symbols('N k m r')
cases=[
 ('row',(N,k), k,0, N-k,k+1,2*k-N,N,True,[1,0]),
 ('squares',(N,k), k*k,1,(N-k)**2,(k+1)**2,N**3-2*(2*N-1)*(N-k)**2,N**3,True,[1,0]),
 ('vandermonde',(N,k,m,r),k*(m-r+k),0,(N-k)*(r-k),(k+1)*(m-r+k+1),(N+m)*k-N*r,N*(N+m-r),True,[1,0]),
 ('alternating',(N,k),k,0,-(N-k),k+1,N,N,False,[0,1]),
 ('first-moment',(N,k),k-1,0,N-k,k,2*k-N-1,N-1,True,[1,0]),
 ('second-factorial',(N,k),k-2,0,N-k,k-1,2*k-N-2,N-2,True,[1,0]),
 ('hockey-stick',(k,r),k-r,0,k+1,k+1-r,r+1,r+1,False,[0,1]),
 ('partial-alternating',(N,k),k,0,-(N-k),k+1,N,N,False,[0,1]),
]
def mons(v,d):
 return sorted([i for i in itertools.product(range(d+1),repeat=len(v)) if sum(i)<=d],key=lambda i:(sum(i),i))
def mono(v,e):
 return s.prod(a**b for a,b in zip(v,e))
def pd(expr,v):
 return {tuple(e):int(c) for e,c in s.Poly(s.expand(expr),*v).terms() if c}
# Independently implemented integer sparse dictionary polynomial operations.
def plus(a,b,sign=1):
 c=a.copy()
 for e,v in b.items():c[e]=c.get(e,0)+sign*v
 return {e:v for e,v in c.items() if v}
def mul(a,b):
 c={}
 for e,x in a.items():
  for f,y in b.items():
   g=tuple(i+j for i,j in zip(e,f));c[g]=c.get(g,0)+x*y
 return {e:v for e,v in c.items() if v}
def shift(a,j):
 z={}
 for e,x in a.items():
  for t in range(e[j]+1):
   f=list(e);f[j]=t;f=tuple(f);z[f]=z.get(f,0)+x*math.comb(e[j],t)
 return {e:v for e,v in z.items() if v}
def family(i,degree=None,claimdegree=None):
 name,v,L,d,A,B,delta,D,norm,base=cases[i];d=d if degree is None else degree; qdeg=(10 if norm else -1) if claimdegree is None else claimdegree
 es=mons(v,d);bs=[s.expand(L*mono(v,e)) for e in es]; unknown=s.symbols('c:'+str(len(bs)))
 formula=s.expand(A*sum(a*b.subs(k,k+1) for a,b in zip(unknown,bs))-B*sum(a*b for a,b in zip(unknown,bs))-B*delta)
 eq=s.Poly(formula,*v).coeffs(); sol=list(s.linsolve(eq,unknown))
 assert len(sol)==1 and all(x.is_Integer for x in sol[0]),(name,d,sol)
 actual=[int(x) for x in sol[0]]
 # Construct matrix through separate sparse operations; each column independent of solution.
 ad,bd,ld,dd=pd(A,v),pd(B,v),pd(L,v),pd(delta,v)
 cols=[plus(mul(ad,shift(mul(ld,{e:1}),v.index(k))),mul(bd,mul(ld,{e:1})),-1) for e in es]
 rhs=mul(bd,dd);allkeys=sorted(set(rhs).union(*(set(c) for c in cols)))
 rows=[{'exp':e,'weights':[col.get(e,0) for col in cols],'rhs':rhs.get(e,0)} for e in allkeys]
 assert all(sum(a*b for a,b in zip(x['weights'],actual))==x['rhs'] for x in rows)
 # Independent exact symbolic cross-check of each sparse column.
 for b,c in zip(bs,cols):
  assert c==pd(A*b.subs(k,k+1)-B*b,v)
 return {'id':i,'name':name,'variables':[str(x) for x in v],'degree':d,'claimdegree':qdeg,'factor':str(L),'alpha':str(A),'beta':str(B),'delta':str(delta),'denominator':str(D),'denominator_coeffs':[list(e)+[val] for e,val in sorted(pd(D,v).items())],'basis':es,'coefficients':actual,'numerator':str(s.expand(sum(a*b for a,b in zip(actual,bs)))),'rows':rows,'base':base,'normalized':norm}
if __name__=='__main__':
 out=[family(i) for i in range(8)]
 price=[family(0,d,0) for d in range(4)]
 (PTH/'CERTIFICATES.json').write_text(json.dumps(out,indent=2)+'\n')
 (PTH/'PRICE-FAMILIES.json').write_text(json.dumps(price,indent=2)+'\n')
 for a in out:print(a['name'],a['numerator'],'/',a['denominator'],'rows',len(a['rows']),'basis',len(a['basis']),a['coefficients'])
