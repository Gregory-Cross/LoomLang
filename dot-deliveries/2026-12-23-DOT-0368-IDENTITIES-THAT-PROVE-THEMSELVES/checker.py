"""Compile fixed coefficient equations to E3 syntax. Input certificate values remain runtime data."""
import json, pathlib, copy
ROOT=pathlib.Path(__file__).resolve().parent
def signed(x):return [max(0,x),max(0,-x)]
def fields(f):
 # [identity, base0, base1, denominator positive/negative coefficients, numerator positive/negative, Q p/n if normalized]
 q=[1]+[0]*f['claimdegree'] if f['normalized'] else []
 a=[f['id'],*f['base']]
 for d in f['denominator_coeffs']:a.extend(signed(d[-1]))
 for p in f['coefficients']:a.extend(signed(p))
 for c in q:a.extend(signed(c))
 return a
def offsets(f):
 d=3; p=d+2*len(f['denominator_coeffs']); q=p+2*len(f['coefficients'])
 return d,p,q
class Builder:
 def __init__(self): self.sites={};self.i=0;self.constants=set()
 def reserve(self):
  x='s'+str(self.i);self.i+=1;return x
 def site(self,x):
  k=self.reserve();self.sites[k]=x;return k
 def lit(self,n):self.constants.add(n);return self.site(['literal','n'+str(n)])
 def local(self,k):return self.site(['local','main.'+k])
 def inp(self):return self.local('p')
 def get(self,i):return self.site(['get',self.inp(),self.lit(i)])
 def add(self,a,b):return self.site(['prim','add',[a,b]])
 def cmp(self,a,b):return self.site(['prim','compare',[a,b]])
 def test_eq(self,a,b,good):return self.site(['case_of',self.cmp(a,b),'order',[[1,good]],self.lit(0)])
 def sum(self,xs):
  if not xs:return self.lit(0)
  if len(xs)==1:return xs[0]
  h=len(xs)//2;return self.add(self.sum(xs[:h]),self.sum(xs[h:]))
def make_program(f):
 b=Builder();length=len(fields(f));binds=[b.reserve() for i in range(length)]
 def local(i):return b.local(binds[i])
 equations=[]
 def eq_weights(weights,rhs):
  # Each pair represents p−q. Weights signed, split sides and use exact nat add.
  L=[];R=[]
  for off,c in weights:
   if c>0: L.extend([off]*c);R.extend([off+1]*c)
   elif c<0: L.extend([off+1]*(-c));R.extend([off]*(-c))
  return L,R,max(0,-rhs),max(0,rhs)
 ds,ps,qs=offsets(f)
 for i,val in enumerate(f['denominator_coeffs']):equations.append(eq_weights([(ds+2*i,1)],val[-1]))
 for row in f['rows']:
  equations.append(eq_weights([(ps+2*i,c) for i,c in enumerate(row['weights']) if c],row['rhs']))
 if f['normalized']:
  equations.append(eq_weights([(qs,1)],1))
  # ΔQ_j=j*c_j in falling factorial basis. This is an actual coefficient check.
  for j in range(1,f['claimdegree']+1):equations.append(eq_weights([(qs+2*j,j)],0))
 good=b.lit(1)
 # All natural shape checks execute before algebra. Failure returns zero, non-order comparison may yield structural none (not yes).
 for L,R,a,c in reversed(equations):
  left=b.sum([local(i) for i in L]+[b.lit(a)])
  right=b.sum([local(i) for i in R]+[b.lit(c)])
  good=b.test_eq(left,right,good)
 for i,val in reversed(list(enumerate([f['id'],*f['base']]))):
  good=b.test_eq(local(i),b.lit(val),good)
 for i in reversed(range(length)):
  good=b.test_eq(local(i),local(i),good)
 for i,key in reversed(list(enumerate(binds))):
  b.sites[key]=['let',b.get(i),good];good=key
 good=b.test_eq(b.site(['length',b.inp()]),b.lit(length),good)
 # every written site reachable, one binder name per let, no analysis-as-operand.
 graph={'entry':'main','definitions':{'main':{'parameters':['p'],'root':good,'sites':b.sites}}}
 return graph,b.constants,equations
def document(f,vector,start,grant=None):
 graph,cs,_=make_program(f)
 pool={'empty':['tuple',[]],'none':['case','option',2,0,'empty']}
 def get_nat(x):
  k='n'+str(x);pool[k]=x;return k
 for c in cs:get_nat(c)
 labels=[]
 for x in vector:
  if x=='tuple':labels.append('empty')
  elif x=='case':labels.append('none')
  else:labels.append(get_nat(x))
 pool['proof']=['tuple',labels]
 return {'batch':'DOT0368','start':start,'context':{'admission':'A0','admission_map':'M0','build':'Linux-Dot','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P-'+f['name']+'-'+str(f['degree'])+'-'+str(f['claimdegree']),'schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':'proof'},'offered':['input'],'grant':grant or {'W':5000000,'C':500000},'declarations':[],'program':graph,'selection':['main','entry',1],'builtin_pool':['empty','none']}
