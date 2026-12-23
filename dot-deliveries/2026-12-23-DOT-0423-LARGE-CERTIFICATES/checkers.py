"""Fixed E3 mathematical checkers, ordinary natural 1 iff all selected duties pass.
No host-supplied assertions: jobs are written into the program's bound literal pool.
The complete list of jobs is defined by the proposition and fixed dimensions.
"""
import json,hashlib,itertools,copy
def enc(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def V(x):return ('v',x)
def L(x):return ('lit',x)
def Call(name,*args):return ('call',name,args)
def Add(x,y):return ('prim','add',x,y)
def Sub(x,y):return ('prim','sub',x,y)
def G(x,y):return ('get',x,y)
def Len(x):return ('length',x)
def If(x,y,tags,yes,no):return ('if',x,y,tags,yes,no)
def Eq(x,y):return If(x,y,(1,),L(1),L(0))
def Ne(x,y):return If(x,y,(0,2),L(1),L(0))
def Le(x,y):return If(x,y,(0,1),L(1),L(0))
def Lt(x,y):return If(x,y,(0,),L(1),L(0))
def All(*a):
 if not a:return L(1)
 return If(a[0],L(1),(1,),All(*a[1:]),L(0))
def Any(*a):
 if not a:return L(0)
 return If(a[0],L(1),(1,),L(1),Any(*a[1:]))
def Let(name,x,body):return ('let',name,x,body)
def val(x):
 if type(x) is int:return x
 return tuple(map(val,x))
class Builder:
 def __init__(self):
  self.pool={};self.by={};self.definitions={}
 def lit(self,x):
  x=val(x)
  if x in self.by:return self.by[x]
  a=x if type(x)is int else ['tuple',[self.lit(v)for v in x]]
  k='v'+str(len(self.pool));self.pool[k]=a;self.by[x]=k;return k
 def define(self,name,params,body):
  sites={}
  def gen(a,e):
   # PI 132: a live primitive operand ending in analysis must first be obtained
   # as a let initializer and then read by a separate paid local occurrence.
   def analysis(x):return x[0]=='if' or x[0]=='let' and analysis(x[3])
   ix= {'prim':(2,3),'get':(1,2),'length':(1,)}.get(a[0],())
   if any(analysis(a[k])for k in ix):
    z=list(a);bindings=[]
    for k in ix:
     if analysis(a[k]):
      key='temp'+str(len(sites))+'_'+str(k);bindings.append((key,a[k]));z[k]=V(key)
    expr=tuple(z)
    for key,v in reversed(bindings):expr=Let(key,v,expr)
    return gen(expr,e)
   i='s'+str(len(sites));sites[i]=None
   t=a[0]
   if t=='v':z=['local',e[a[1]]]
   elif t=='lit':z=['literal',self.lit(a[1])]
   elif t=='call':z=['call',a[1],[gen(x,e)for x in a[2]]]
   elif t=='prim':z=['prim',a[1],[gen(a[2],e),gen(a[3],e)]]
   elif t=='get':z=['get',gen(a[1],e),gen(a[2],e)]
   elif t=='length':z=['length',gen(a[1],e)]
   elif t=='if':
    subject=gen(('prim','compare',a[1],a[2]),e)
    z=['case_of',subject,'order',[[j,gen(a[4],e)]for j in a[3]],gen(a[5],e)]
   elif t=='let':z=['let',gen(a[2],e),gen(a[3],e|{a[1]:name+'.'+i})]
   else:raise ValueError(t)
   sites[i]=z;return i
  r=gen(body,{p:name+'.'+p for p in params})
  self.definitions[name]=dict(parameters=params,sites=sites,root=r)
def matrix_b(name,n,degree=None):
 b=Builder();a,i,j,k,c,x,y,t=map(V,'aijkcxyt')
 # bit row sum: return n+1 sentinel on invalid bit; no truncation.
 b.define('sumrow',['a','k','c'],If(k,L(n),(1,),c,Let('x',G(a,k),If(x,L(1),(0,1),Call('sumrow',a,Add(k,L(1)),Add(c,x)),L(n+1)))))
 if degree is None:
  b.define('row',['a','i'],Let('x',G(a,i),All(Eq(Len(x),L(n)),Le(Call('sumrow',x,L(0),L(0)),L(n)))))
  # compare each position; unequal bits give contribution one
  b.define('distance',['x','y','k','c'],If(k,L(n),(1,),c,Call('distance',x,y,Add(k,L(1)),Add(c,Ne(G(x,k),G(y,k))))))
  b.define('pair',['a','i','j'],Eq(Call('distance',G(a,i),G(a,j),L(0),L(0)),L(n//2)))
 else:
  b.define('row',['a','i'],Let('x',G(a,i),All(Eq(Len(x),L(n)),Eq(G(x,i),L(0)),Eq(Call('sumrow',x,L(0),L(0)),L(degree)))))
  b.define('common',['x','y','k','c'],If(k,L(n),(1,),c,Call('common',x,y,Add(k,L(1)),Add(c,If(G(x,k),L(1),(1,),Eq(G(y,k),L(1)),L(0))))))
  b.define('pair',['a','i','j'],Let('x',G(a,i),Let('y',G(a,j),All(Eq(G(x,j),G(y,i)),Eq(Add(G(x,j),Call('common',x,y,L(0),L(0))),L(1))))))
 return b
def square_b():
 b=Builder();a,i,j,k,c,x,y,t=map(V,'aijkcxyt')
 b.define('row',['a','i'],Let('x',G(a,i),All(Eq(Len(x),L(3)),Lt(L(0),G(x,L(2))),Le(Add(G(x,L(0)),G(x,L(2))),L(112)),Le(Add(G(x,L(1)),G(x,L(2))),L(112)))))
 b.define('pair',['a','i','j'],Let('x',G(a,i),Let('y',G(a,j),All(Ne(G(x,L(2)),G(y,L(2))),Any(*(Le(Add(G(u,L(d)),G(u,L(2))),G(v,L(d)))for u,v in ((x,y),(y,x))for d in range(2)))))))
 b.define('mul',['x','k','c'],If(k,L(0),(1,),c,Call('mul',x,Sub(k,L(1)),Add(c,x))))
 b.define('area_sum',['a','i','c'],If(i,L(21),(1,),c,Let('x',G(G(a,i),L(2)),Call('area_sum',a,Add(i,L(1)),Add(c,Call('mul',x,x,L(0)))))))
 b.define('area',['a'],Eq(Call('area_sum',a,L(0),L(0)),L(12544)))
 return b
def duties(name):
 n=N[name]; jobs=[(0,i,0)for i in range(n)]
 jobs += [(1,i,j)for i in range(n)for j in range(i+1,n)]
 if name=='square':jobs.append((2,0,0))
 return jobs
N=dict(petersen=10,square=21,sylvester=32,hoffman=50)
def graph(name,edge):
 n=N[name];return tuple(tuple(int(edge(i,j))for j in range(n))for i in range(n))
def certificates():
 subsets=list(itertools.combinations(range(5),2))
 pet=graph('petersen',lambda i,j:not set(subsets[i])&set(subsets[j]))
 rows=[];sky=[0]*112
 for group in ((50,35,27),(8,19),(15,17,11),(6,24),(29,25,9,2),(7,18),(16,),(42,),(4,37),(33,)):
  y=min(sky);x=sky.index(y)
  for s in group:
   if x+s>112 or any(h!=y for h in sky[x:x+s]):raise ValueError('skyline')
   rows.append((x,y,s));sky[x:x+s]=[y+s]*s;x+=s
 if sky!=[112]*112:raise ValueError('skyline end')
 H=((0,),)
 for _ in range(5):H=tuple(r+r for r in H)+tuple(r+tuple(1-x for x in r)for r in H)
 def he(i,j):
  if i>=25 and j<25:i,j=j,i
  if i<25 and j>=25:
   h,v=divmod(i,5);k,w=divmod(j-25,5);return w==(v+h*k)%5
  h,v=divmod(i,5);g,w=divmod(j,5)
  return h==g and (v-w)%5 in ((1,4)if i<25 else (2,3))
 return dict(petersen=pet,square=tuple(rows),sylvester=H,hoffman=graph('hoffman',he))
def document(name,value,jobs,key,grant=None):
 n=N[name];b=square_b()if name=='square'else matrix_b(name,n,{'petersen':3,'hoffman':7}.get(name))
 a,i,j,k,x=map(V,'aijkx');js=L(tuple(jobs))
 job=If(G(x,L(0)),L(0),(1,),Call('row',a,G(x,L(1))),If(G(x,L(0)),L(1),(1,),Call('pair',a,G(x,L(1)),G(x,L(2))),Call('area',a) if name=='square' else L(0)))
 b.define('one',['a','x'],job)
 b.define('loop',['a','k'],If(k,L(len(jobs)),(1,),L(1),If(Call('one',a,G(js,k)),L(1),(1,),Call('loop',a,Add(k,L(1))),L(0))))
 b.define('entrypoint',['a'],If(Len(a),L(n),(1,),Call('loop',a,L(0)),L(0)))
 # Pool roots may be reused; every traversal still charged as E3.
 root=b.lit(value);empty=b.lit(())
 for ch,count in [('order',3),('option',2)]:
  for z in range(count):
   lab='builtin_'+ch+str(z);b.pool[lab]=['case',ch,count,z,empty]
 return dict(batch='DOT0423',start=key,context=dict(admission='cert',admission_map='map',build='historical-linux-dot',descriptors=dict(canonical='K0',hash='H0',profile='a3b-pair'),export='b',program=name+'-'+sha(enc(jobs)),schedule='no-external-interruption',scope='serial-root'),pool=b.pool,admissions={'input':root},offered=['input'],grant=grant or {'W':10**9,'C':10**8},declarations=[],program=dict(definitions=b.definitions,entry='entrypoint'),selection=['entrypoint','entry',1],builtin_pool=[k for k in b.pool if k.startswith('builtin_')])
# Wrong objects: preserve dimensions, flip individual facts. For matrices this includes diagonal, symmetry and entry range.
def wrongs(name,value):
 rows=[list(r)for r in value];out=[]
 for j in range(10):
  z=copy.deepcopy(rows)
  if name=='square':
   # first five displace a square, next five expand/contract a size.
   if j<5:z[j][0]+=1
   else:z[j][2]+=1
  else:
   r=j%len(z);c=(3*j+1)%len(z)
   if j==0:z[0][0]=2
   else:z[r][c]=1-z[r][c]
  out.append(tuple(tuple(r)for r in z))
 return out
