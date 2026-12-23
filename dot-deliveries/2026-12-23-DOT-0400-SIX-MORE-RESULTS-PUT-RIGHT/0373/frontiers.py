"""Exact bounded model on fixed mathematical families, not global maxima."""
import sys,json,math
from panel_r1 import load_checkers,load_lib,matrix,polyin,checker_cases,result
from model import *
from rewrites_r1 import rewrite
sys.set_int_max_str_digits(0);sys.setrecursionlimit(10000)
docs=load_checkers();new={k:rewrite(v,k)[0]for k,v in docs.items()}
# same old family plus new model using exact product/division prices.
def fam(k,b):
 a=1<<(b-1)
 if k=='snf':return matrix(dict(m=1,n=1,A=[[a]],B=[[a]],D=[[a]],U=[[1]],Ui=[[1]],V=[[1]],Vi=[[1]],q=[]))
 if k=='ob':return matrix(dict(m=1,n=1,A=[[a]],b=[1],y=[1],g=a,q=[1],t=0,r=1),True)
 if k=='poly':return polyin(dict(f=[0,a,1],kind='factor',a=[0,1],b=[a,1]))
 if k=='pell+':
  a=1<<b;return(a*a+1,2*a*a+1,2*a,0,a,((a,1,2*a),))
 if k=='pell-':
  a=1<<b;return(a*a-1,a,1,0,a-1,((a-1,2*(a-1),1),(a-1,1,2*(a-1))))
 raise ValueError(k)
def met(k,ed,b):
 d='pell' if k.startswith('pell') else k;out=result((docs if ed==3 else new)[d],fam(k,b))
 expected={'pell':'pell.0(⟨⟩)','snf':'1','ob':'1','poly':'answer.0(⟨⟩)'}[d]
 return {'family':k,'edition':ed,'parameter':b,'status':out['status'],'cost':out['cost'],'match':out.get('value')==expected}
for k,old in [('pell+',396),('pell-',315),('snf',212603),('ob',0),('poly',416392)]:
 for ed in (3,4):
  # Old full frontier proof source retained; old Pell full recursive model too expensive at large k,
  # use published sealed frontier and actual new light product helper.
  if ed==3 and k in ('pell+','pell-'):continue
  if ed==3 and k in ('snf','poly'):
   for b in (old,old+1):print(json.dumps(met(k,ed,b)),flush=True)
   continue
  lo=2;hi=2
  while hi<=2**21:
   z=met(k,ed,hi);print(json.dumps(z),flush=True)
   if not z['match']:break
   lo=hi;hi*=2
  if hi>2**21:continue
  while hi-lo>1:
   mid=(hi+lo)//2;z=met(k,ed,mid);print(json.dumps(z),flush=True)
   if z['match']:lo=mid
   else:hi=mid
  for b in (lo,hi):
   z=met(k,ed,b);z['local_bracket']=True;print(json.dumps(z),flush=True)
# Finite new prime certificates: deterministic factors for n−1, recursive Pratt proof.
def factors(n):
 fs=[];d=2
 while d*d<=n and d<=100000:
  j=0
  while n%d==0:n//=d;j+=1
  if j:fs.append((d,j))
  d+=1
 if n>1:fs.append((n,1))
 return fs
def proof(n):
 if n==2:return Case('pcert',0,())
 fs=factors(n-1)
 # recursively certified; no probable prime assumption. Limit small search.
 if math.prod(q**j for q,j in fs)!=n-1:raise ValueError('factor product')
 gs=next((g for g in range(2,min(n,10000)) if pow(g,n-1,n)==1 and all(pow(g,(n-1)//q,n)!=1 for q,j in fs)),None)
 if gs is None:raise ValueError('no bounded generator')
 return Case('pcert',1,(gs,tuple((q,j,(n-1)//q,proof(q)) for q,j in fs)))
for n in (65537,262139,2147483647,27*(1<<56)+1):
 try:v=(n,Case('claim',0,proof(n)))
 except ValueError as e:print(json.dumps({'family':'prime','n':n,'not_run':str(e)}),flush=True);continue
 for ed in (3,4):
  out=result((docs if ed==3 else new)['prime'],v)
  print(json.dumps(dict(family='prime',edition=ed,n=n,status=out['status'],cost=out['cost'],match=out.get('value')=='prime.0(⟨⟩)')),flush=True)
