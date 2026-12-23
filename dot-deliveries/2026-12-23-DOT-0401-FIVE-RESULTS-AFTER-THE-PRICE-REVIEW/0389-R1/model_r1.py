"""Resolved-graph value/price model for the finite fully-funded/capped candidate subset.
No record ownership/admission proof. E3 old prices from PI/E3, E4 from reviewed text E4-b.
"""
from dataclasses import dataclass
from collections import Counter
import copy
from prices_r1 import fields,div_short
@dataclass(frozen=True)
class Case:
 ch:str
 j:int
 v:object
NONE=Case('option',0,())
@dataclass
class Jump:
 d:str
 xs:list
class Cut(Exception):pass
def bits(x):return max(1,x.bit_length())
def h(x):return bits(x) if type(x)==int else 1
def show(x):
 if type(x)==int:return str(x)
 if isinstance(x,Case):return f'{x.ch}.{x.j}('+show(x.v)+')'
 return '⟨'+','.join(map(show,x))+'⟩'
def z(x):return Case('zrow',int(x<0),x if x>=0 else -x-1)
def decode(x,style):
 if type(x)==int:return x
 if style=='lib':
  if x[0]=='case':return Case(x[1],x[2],decode(x[3],style))
  assert x[0]=='tuple';return tuple(decode(v,style) for v in x[1:])
 if style=='prime' and len(x)==3 and isinstance(x[0],str):return Case(x[0],x[1],decode(x[2],style))
 if type(x)==dict:
  a=x['case'];return Case(a[0],a[1],decode(a[2],style))
 return tuple(decode(v,style) for v in x)
class Model:
 tariff='tight'
 half_short=False
 def __init__(self,doc,cap=10_000_000):
  self.doc=doc;self.W=self.C=self.E=0;self.rows=Counter();self.costs=Counter();self.cap=cap;self.values={}
  def get(r):
   if r in self.values:return self.values[r]
   x=doc['pool'][r]
   if type(x)==int:y=x
   elif x[0]=='tuple':y=tuple(map(get,x[1]))
   else:y=Case(x[1],x[3],get(x[4]))
   self.values[r]=y;return y
  for r in doc['pool']:get(r)
 def pay(self,k,w,c):
  if self.W+w>self.cap or self.E>=500000:raise Cut(k)
  self.W+=w;self.C+=c;self.E+=1;self.rows[k]+=1;self.costs[k]+=w
 def run(self,v):
  self.pay('entry',1,0);return self.call(self.doc['program']['entry'],[v])
 def call(self,d,xs):
  while True:
   f=self.doc['program']['definitions'][d]
   if 'root' in f:v=self.eval(d,f['root'],dict(zip([d+'.'+p for p in f['parameters']],xs,strict=True)),True)
   else:
    for i,r in enumerate(f['rules']):
     env={}
     def match(p,x):
      if p[0]=='var':env[d+'.r'+str(i)+'.'+p[1]]=x;return True
      return isinstance(x,Case) and x.ch==p[1] and x.j==p[2] and (x.v==() if not p[3] else match(p[3][0],x.v))
     if all(match(p,x) for p,x in zip(r['patterns'],xs,strict=True)):
      v=self.eval(d,r['body'],env,True);break
    else:raise ValueError('unmatched-rule (model unsupported)')
   if isinstance(v,Jump):d,xs=v.d,v.xs
   else:return v
 def eval(self,d,s,env,tail=False):
  op,*a=self.doc['program']['definitions'][d]['sites'][s]
  def E(c):return self.eval(d,c,env)
  if op=='local':self.pay(op,1,0);return env[a[0]]
  if op=='literal':self.pay(op,1,0);return self.values[a[0]]
  if op=='let':return self.eval(d,a[1],{**env,d+'.'+s:E(a[0])},tail)
  if op=='call':
   xs=[E(c) for c in a[1]];self.pay(op,1,0);return Jump(a[0],xs) if tail and a[0]==d else self.call(a[0],xs)
  if op=='tuple':
   x=tuple(E(c) for c in a[0]);self.pay(op,sum(map(h,x))+len(x)+1,len(x)+1);return x
  if op=='case':
   x=E(a[2]);self.pay(op,h(x)+2,2);return Case(a[0],a[1],x)
  if op=='case_of':
   x=E(a[0])
   if not isinstance(x,Case) or x.ch!=a[1]:return NONE
   for i,(j,c) in enumerate(a[2]):
    if j==x.j:return self.eval(d,c,{**env,d+'.'+s+'.b'+str(i):x.v},tail)
   return NONE if a[3] is None else self.eval(d,a[3],env,tail)
  if op=='length':
   x=E(a[0])
   if type(x)!=tuple:self.pay(op,h(x)+1,0);return NONE
   n=len(x);self.pay(op,1+bits(n),bits(n));return n
  if op=='get':
   x,y=E(a[0]),E(a[1])
   if type(x)==tuple and type(y)==int and y<len(x):self.pay(op,2+bits(y),0);return x[y]
   self.pay(op,h(x)+h(y)+1,0);return NONE
  if op=='prim':
   k=a[0];x,y=map(E,a[1])
   if type(x)!=int or type(y)!=int:self.pay(k,h(x)+h(y)+1,0);return NONE
   u,v=bits(x),bits(y);m=max(u,v);p=bits(2*(u+v+2))
   if k=='compare':self.pay(k,u+v+4+4*p+(2*m if u==v else 0),2);return Case('order',0 if x<y else 1 if x==y else 2,())
   if k=='add':ans=x+y;w=u+v+3*(m+1)+4*p;c=bits(ans)
   elif k=='sub':ans=max(x-y,0);w=u+v+u+4*p+2*(m+1);c=bits(ans)
   elif k in ('and','or','xor'):
    ans={'and':x&y,'or':x|y,'xor':x^y}[k];R=min(u,v) if k=='and' else m;w=u+v+R+4*p+2*(m+1);c=bits(ans)
   elif k=='shl':
    ans=x<<y;R=u+(1<<v)-1;w=u+v+R+4*bits(2*(R+2))+v+1+R;c=bits(ans)
   elif k=='shr':
    ans=x>>y;p=bits(2*(u+2));R=max(1,u-(0 if v==1 else 1<<(v-1))) if v<=bits(u) else 1
    w=u+v+R+4*p+(v+R if v<=bits(u) else 1);c=bits(ans)
   elif k=='mul':ans=x*y;w=4*(u+v)+8*p+2*u*v;c=bits(ans)
   elif k=='divmod':
    if y==0:ans=(0,x);w=u+v+4;c=3
    else:
     q,r=divmod(x,y);ans=(q,r);R=u+4;c=3+bits(q)+bits(r)
     if u<v:w=div_short(u,v,self.half_short)["W"]
     else:
      B=v+1;K=u-v+1;w=u+v+R+B+8*p+2*B+2*K*(3*B+1)+2*v+3
   else:raise ValueError(k)
   if k in ('and','or','xor','shl','shr'):w=fields(k,u,v,self.tariff)['W']
   self.pay(k,w,c);return ans
  raise ValueError(op)
def close(doc,entry):
 x=copy.deepcopy(doc);ds=x['program']['definitions'];todo=[entry];keep=set()
 while todo:
  n=todo.pop()
  if n in keep:continue
  keep.add(n);todo.extend(a[1] for a in ds[n]['sites'].values() if a[0]=='call')
 x['program']['definitions']={n:v for n,v in ds.items() if n in keep};x['program']['entry']=entry;return x
def wrap(doc,op):
 x=copy.deepcopy(doc);n=len(x['program']['definitions'][op]['parameters']);labels=['zero','one','two','three','four','five','six']
 s={'root':['call',op,[]]}
 for i in range(n):
  s['root'][2].append(f'g{i}');s[f'g{i}']=['get',f'p{i}',f'i{i}'];s[f'p{i}']=['local','main.input'];s[f'i{i}']=['literal',labels[i]]
 x['program']['definitions']['main']={'parameters':['input'],'root':'root','sites':s}
 return close(x,'main')
def start(doc,v,key,edition,W=10_000_000,C=10_000_000):
 pool=copy.deepcopy(doc['pool']);memo=Model(doc).values;by={x:r for r,x in memo.items()}
 counts=dict(doc['declarations']);counts.update(option=2,truth=2,order=3)
 def install(x):
  if x in by:return by[x]
  if type(x)==int:row=x
  elif isinstance(x,Case):row=['case',x.ch,counts[x.ch],x.j,install(x.v)]
  else:row=['tuple',[install(y) for y in x]]
  k='zz'+str(len(pool))
  while k in pool:k+='z'
  by[x]=k;pool[k]=row;return k
 root=install(v);entry=doc['program']['entry']
 return dict(batch='DOT0373',start=key,context=dict(admission='educational',admission_map='map',build='Linux-draft' if edition==4 else 'Linux-E3',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair' if edition==4 else 'a3b-pair'),export='b',program='comparison',schedule='no-external-interruption',scope='serial-root'),pool=pool,admissions={'input':root},offered=['input'],grant={'W':W,'C':C},declarations=doc['declarations'],program=doc['program'],selection=[entry,'entry',1],builtin_pool=doc['builtin_pool'])
