"""Independent owner-DAG counter for A/A/A and final E4 price table.
Derived from 0561 explicit slot-map model, now exact paid path and planned stop.
Not a document reader or native storage guarantee.
"""
from dataclasses import dataclass,field
@dataclass(eq=False)
class Value:
 kind:str;data:object;formed:bool=False
 @property
 def children(self):return self.data if self.kind=='tuple' else (self.data[-1],) if self.kind=='case' else ()
 @property
 def cells(self):return (bits(self.data) if self.kind=='nat' else 1+len(self.data) if self.kind=='tuple' else 2) if self.formed else 0
@dataclass
class Frame:
 slots:dict=field(default_factory=dict);next:int=0
 def keep(self,v):self.next+=1;self.slots[self.next]=v;return self.next
 def drop(self,k):return self.slots.pop(k)
def bits(n):return max(1,n.bit_length())
def h(v):return bits(v.data) if v.kind=='nat' else 1
def nat(n,formed=False):return Value('nat',n,formed)
def tup(v,formed=False):return Value('tuple',tuple(v),formed)
def case(n,c,j,v,formed=False):return Value('case',(n,c,j,v),formed)
class End(Exception):pass
class Jump(Exception):
 def __init__(self,args):self.vals=args
class Incomplete(Exception):pass
def cost(op,a,b,W):
 # Independent decomposition: price = operand widths + R + T + gamma.
 if a.kind!='nat' or b.kind!='nat':return h(a)+h(b)+1,0
 x,y=a.data,b.data;A,B=bits(x),bits(y);M=max(A,B);p=bits(2*(A+B+2))
 if op=='add':R=M+1;T=4*p;G=2*R;c=bits(x+y)
 elif op=='sub':R=A;T=4*p;G=2*(M+1);c=bits(max(0,x-y))
 elif op=='compare':R=3;T=4*p;G=1+(2*M if A==B else 0);c=2
 elif op=='mul':R=A+B;T=R+8*p;G=A*B+2*R;c=bits(x*y)
 elif op=='divmod':
  if y==0:R=3;T=0;G=1;c=3
  elif A<B:R=A+4;T=8*p;G=R;c=R
  else:
   R=A+4;K=max(1,A-B+1);big=B+1;T=big+K+8*p;G=big+K*(big+1)+B+R;c=3+bits(x//y)+bits(x%y)
 elif op=='shl':
  if x==0:R=1;T=4*bits(2*(R+2));G=1;c=1
  else:
   if B>=bits(W)+2:return None,0
   R=A+((1<<B)-1);T=4*bits(2*(R+2));G=B+R;c=A+y
 elif op=='shr':
  T=4*bits(2*(A+2));c=max(1,A-y)
  if B>bits(A):R=1;G=1
  else:R=max(1,A-(0 if B==1 else (1<<(B-1))));G=B+R
 elif op in ('and','or','xor'):
  R=min(A,B) if op=='and' else M;T=4*p;G=R+1;c=bits(x&y if op=='and' else x|y if op=='or' else x^y)
 else:raise ValueError(op)
 return A+B+R+T+G,c
class Count:
 def __init__(self,doc):
  self.d=doc;self.W=doc['grant']['W'];self.C=doc['grant']['C'];self.L=doc['grant'].get('L');self.paid=[0,0];self.frames=[];self.checks=[];self.events=[];self.peak=0;self.visits={};self.pool={};self.choices=dict([('option',2),('order',3),('truth',2)]);z=doc['declarations'];self.choices.update(z.items() if isinstance(z,dict) else z);self.empty=tup([]);self.none=case('option',2,0,self.empty);self.zero=nat(0);self.schedule=doc['context']['schedule'];self.defs=doc['program']['definitions']
 def value(self,k):
  if k not in self.pool:
   x=self.d['pool'][k]
   if type(x)==int:v=nat(x)
   elif x[0]=='natural':v=nat(int(x[2][::-1],2))
   elif x[0]=='tuple':v=tup([self.value(t) for t in x[1]])
   else:v=case(*x[1:4],self.value(x[4]))
   self.pool[k]=v
  return self.pool[k]
 def size(self):
  work=[v for f in self.frames for v in f.slots.values()];seen=set();cells=0
  while work:
   x=work.pop()
   if x in seen:continue
   seen.add(x);cells+=x.cells;work.extend(x.children)
  return cells,len(self.frames)+sum(len(f.slots) for f in self.frames[:-1])
 def event(self,d,s,k,w,c,g=None):
  g=c if g is None else g;key=(d,s);v=self.visits.get(key,0)+1;self.visits[key]=v;values,calls=self.size();e=dict(site=d+'.'+s,visit=v,event=k,values=values,calls=calls,growth=g,check=None,paid=False);self.events.append(e);stop=self.schedule if isinstance(self.schedule,dict) and self.schedule['selection']==[d,s,v] else None
  if stop and stop['after']=='before-quote':raise End({'stop':{'cause':stop['cause']}})
  if w is None or self.paid[0]+w>self.W:raise End({'stop':{'axis':'work'}})
  if self.paid[1]+c>self.C:raise End({'stop':{'axis':'construction'}})
  if g:
   ask=values+calls+g;ok=self.L is None or ask<=self.L;e['check']=dict(affordable=ok,values=values,calls=calls,growth=g);self.checks.append((values,calls,g,ok))
   if not ok:raise End({'stop':{'axis':'live'}})
   self.peak=max(self.peak,ask)
  if stop and stop['after']=='hold':raise End({'stop':{'cause':stop['cause']}})
  self.paid[0]+=w;self.paid[1]+=c;e.update(paid=True,sum=tuple(self.paid))
  if stop and stop['after']=='commit':raise End({'stop':{'cause':stop['cause']}})
 def match(self,p,v,env):
  if p[0]=='var':env[p[1]]=v;return True
  _,n,j,below=p
  if v.kind!='case' or v.data[:3]!=(n,self.choices[n],j):return False
  child=v.data[3]
  return self.match(below[0],child,env) if below else child.kind=='tuple' and not child.data
 def call(self,n,args):
  f=Frame();self.frames.append(f)
  while True:
   f.slots.clear();desc=self.defs[n];pkeys=[f.keep(v) for v in args]
   if 'rules'in desc:
    for j,rule in enumerate(desc['rules']):
     match={}
     if all(self.match(p,v,match) for p,v in zip(rule['patterns'],args)):
      env={n+'.r'+str(j)+'.'+k:f.keep(v) for k,v in match.items()};root=rule['body'];break
    else:raise End({'failure':(n,args)})
   else:root=desc['root'];env={n+'.'+p:k for p,k in zip(desc['parameters'],pkeys)}
   try:k=self.eval(n,root,env,True);out=f.slots[k];self.frames.pop();return out
   except Jump as ex:args=ex.vals
 def eval(self,n,s,env,last=False):
  f=self.frames[-1];a=self.defs[n]['sites'][s];op=a[0]
  if op=='local':v=f.slots[env[a[1]]];self.event(n,s,op,1,0);return f.keep(v)
  if op=='literal':self.event(n,s,op,1,0);return f.keep(self.value(a[1]))
  if op=='let':k=self.eval(n,a[1],env);r=self.eval(n,a[2],env|{n+'.'+s:k},last);f.drop(k);return r
  if op=='case_of':
   k=self.eval(n,a[1],env);v=f.slots[k]
   if v.kind!='case' or v.data[:2]!=(a[2],self.choices[a[2]]):f.drop(k);return f.keep(self.none)
   for j,(tag,b) in enumerate(a[3]):
    if v.data[2]==tag:
     p=f.keep(v.data[3]);f.drop(k);r=self.eval(n,b,env|{n+'.'+s+'.b'+str(j):p},last);f.drop(p);return r
   f.drop(k);return self.eval(n,a[4],env,last)
  ch=a[1] if op=='tuple' else a[2] if op in ('prim','call') else a[3:] if op=='case' else a[1:];ks=[self.eval(n,c,env) for c in ch];vs=[f.slots[k] for k in ks]
  if op=='call':
   tail=last and a[1]==n;self.event(n,s,'call',1,0,0 if tail else 1+len(f.slots)-len(ks))
   if tail:raise Jump(vs)
   for k in ks:f.drop(k)
   return f.keep(self.call(a[1],vs))
  if op=='tuple':w=sum(map(h,vs))+len(vs)+1;c=len(vs)+1;make=lambda:tup(vs,True)
  elif op=='case':w=h(vs[0])+2;c=2;make=lambda:case(a[1],self.choices[a[1]],a[2],vs[0],True)
  elif op=='get':
   inside=vs[0].kind=='tuple' and vs[1].kind=='nat' and vs[1].data<len(vs[0].data);w=2+bits(vs[1].data) if inside else sum(map(h,vs))+1;c=0;make=lambda:vs[0].data[vs[1].data] if inside else self.none
  elif op=='length':
   valid=vs[0].kind=='tuple';c=bits(len(vs[0].data)) if valid else 0;w=1+c if valid else h(vs[0])+1;make=lambda:nat(len(vs[0].data),True) if valid else self.none
  else:
   op=a[1];w,c=cost(op,*vs,self.W-self.paid[0]);
   def make():
    if vs[0].kind!='nat' or vs[1].kind!='nat':return self.none
    x,y=vs[0].data,vs[1].data
    if op=='divmod':
     if y==0:return tup([self.zero,vs[0]],True)
     q,r=divmod(x,y);return tup([nat(q,True),nat(r,True)],True)
    if op=='compare':return case('order',3,(x>y)-(x<y)+1,self.empty,True)
    if op=='shl' and x and c>1_000_000:raise Incomplete('model result allocation cap')
    z={'add':lambda:x+y,'sub':lambda:max(0,x-y),'mul':lambda:x*y,'shl':lambda:0 if x==0 else x<<y,'shr':lambda:0 if y>=bits(x) else x>>y,'and':lambda:x&y,'or':lambda:x|y,'xor':lambda:x^y}[op]();return nat(z,True)
  self.event(n,s,op,w,c);r=f.keep(make())
  for k in ks:f.drop(k)
  return r
 def run(self):
  n=self.d['program']['entry'];x=self.value(self.d['admissions'][self.d['offered'][0]])
  try:self.event(n,'entry','entry',1,0,1);v=self.call(n,[x]);blocks,at=parts([v]);self.end=dict(blocks=blocks,result=at[0])
  except End as e:
   self.end=e.args[0]
   if 'failure'in self.end:n,args=self.end['failure'];blocks,at=parts(args);self.end=dict(blocks=blocks,failure=dict(definition=n,arguments=at))
  return self

def parts(roots):
 # Content keys are bottom-up indices, not object identities; postorder by root.
 blocks=[];content={};memo={}
 def walk(v):
  if v in memo:return memo[v]
  kids=[walk(t) for t in v.children]
  key=('natural',v.data) if v.kind=='nat' else ('tuple',tuple(kids)) if v.kind=='tuple' else ('case',*v.data[:3],kids[0])
  if key not in content:
   content[key]=len(blocks);blocks.append(['tuple',list(kids)] if v.kind=='tuple' else list(key))
  memo[v]=content[key];return memo[v]
 return blocks,[walk(v) for v in roots]
