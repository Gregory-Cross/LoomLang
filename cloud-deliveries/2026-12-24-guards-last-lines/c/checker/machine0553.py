"""Executable abstract token-plan machine, not full R+ or native C semantics.
Tracks contents, exact prices, unique holder tickets and transit, bounded normal/cut runs.
"""
import collections
class Unknown(ValueError):pass
class Cut(Exception):pass
class Stop(Exception):pass
def bits(x):return max(1,x.bit_length())
def width(x):return bits(x) if type(x)==int else 1
def is_tuple(x):return type(x)==tuple and x[0]=='t'
def is_case(x):return type(x)==tuple and x[0]=='c'
def render(x):
 if type(x)==int:return str(x)
 if is_tuple(x):return '⟨'+','.join(map(render,x[1]))+'⟩'
 if is_case(x):return x[1]+'.'+str(x[2])+'('+render(x[3])+')'
 raise Unknown('value')
def pub(x):return x if type(x)==int else render(x)
EMPTY=('t',());NONE=('c','option',0,EMPTY)
def resolve(pool,label,seen=()):
 if label in seen:raise Unknown('cyclic pool')
 v=pool[label]
 if type(v)==int:return v
 if v[0]=='natural':return int(v[2][::-1],2)
 if v[0]=='tuple':return 't',tuple(resolve(pool,z,seen+(label,)) for z in v[1])
 if v[0]=='case' and v[3]<2**64:return 'c',v[1],v[3],resolve(pool,v[4],seen+(label,))
 raise Unknown('pool')
def op_value(op,vs,r,choices):
 h=list(map(width,vs));s=sum(h)
 if op=='TUPLE':return ('t',tuple(vs)),(s+len(vs)+1,len(vs)+1)
 if op=='CASE':return ('c',choices[r['choice']][0],r['alt'],vs[0]),(s+2,2)
 if op=='LENGTH':
  if is_tuple(vs[0]):j=len(vs[0][1]);return j,(1+bits(j),bits(j))
  return NONE,(s+1,0)
 if op=='GET':
  if is_tuple(vs[0]) and type(vs[1])==int and 0<=vs[1]<len(vs[0][1]):return vs[0][1][vs[1]],(2+bits(vs[1]),0)
  return NONE,(s+1,0)
 if op in ('ADD','SUB','COMPARE'):
  x,y=vs
  if type(x)!=int or type(y)!=int:return NONE,(s+1,0)
  a,b=h;m=max(h);p=bits(2*(a+b+2))
  if op=='ADD':z=x+y;return z,(a+b+3*(m+1)+4*p,bits(z))
  if op=='SUB':z=max(0,x-y);return z,(a+b+a+4*p+2*(m+1),bits(z))
  return ('c','order',(x>y)-(x<y)+1,EMPTY),(a+b+4+4*p+(2*m if a==b else 0),2)
 raise Unknown('operation '+op)
class Machine:
 def __init__(self,m,d,limit=2000):
  self.m=m;self.d=d;self.rows=m['rows'];self.grant=(d['grant']['W'],d['grant']['C']);self.spent=[0,0];self.events=[];self.visits=collections.Counter();self.frames=[];self.transit=[];self.live={};self.next=0;self.proj=None;self.limit=limit;self.steps=0;self.axis=None;self.sample=None;self.act=0
  self.schedule=d['context']['schedule'];self.sel=d.get('selection')
  if self.schedule!='no-external-interruption':raise Unknown('host marker not implemented')
  if len(d['offered'])!=1:raise Unknown('unary offered')
  self.input=resolve(d['pool'],d['admissions'][d['offered'][0]])
 def new(self,v):self.next+=1;self.live[self.next]=v;return self.next
 def drop(self,t):
  if t not in self.live:raise Unknown('double release')
  del self.live[t]
 def invariant(self):
  self.steps+=1
  if self.steps>self.limit:raise Unknown('instruction budget')
  taken=[t for frame in self.frames for t in frame.values()]+list(self.transit)+([] if self.proj is None else [self.proj])
  if set(taken)!=set(self.live) or len(set(taken))!=len(taken):raise Unknown('owner bijection')
  if len(self.live)>self.m['caps'][0] or any(x<0 or x>g for x,g in zip(self.spent,self.grant)):raise Unknown('cap or paid bound')
 def pay(self,i,price):
  r=self.rows[i];site=r['site'];self.visits[site]+=1;v=self.visits[site];axis='work' if self.spent[0]+price[0]>self.grant[0] else 'construction' if self.spent[1]+price[1]>self.grant[1] else None
  if axis:self.events.append((site,r['op'].lower(),(0,0),tuple(self.spent)));self.axis=axis;raise Cut
  self.spent[:]=[a+b for a,b in zip(self.spent,price)];self.events.append((site,r['op'].lower(),price,tuple(self.spent)))
  if self.sel==[r['definition'],r['occ'],v]:self.sample=(price,tuple(g-s for s,g in zip(self.spent,self.grant)))
 def run_body(self,name,args=()):
  if len(self.frames)>=64:raise Unknown('physical depth guard')
  frame={};self.frames.append(frame);plan=self.m['plans'][name];top=name=='root';F=self.m['bodies'][name][0];pc=0;pending=None;ret=None;last_select=[];body_start=next((i for i,(a,_) in enumerate(plan) if a=='body'),0)
  # Match select/arm/join in the verified flat plan using explicit select row arity.
  branches={};stack=[];arm_end={}
  for k,(a,i) in enumerate(plan):
   if a=='select' and self.rows[i]['arity']>1:stack.append([k,i,[]])
   elif a=='arm':stack[-1][2].append(k)
   elif a=='join':
    sel,ri,arms=stack.pop();branches[sel]=(arms,k);arm_end.update({a0:k for a0 in arms})
  if stack:raise Unknown('branch plan')
  # Args are already in transit, one token per actual position.
  self.invariant()
  def get(c):
   if c not in frame:raise Unknown('empty cell')
   return self.live[frame[c]]
  def put(c,t):
   if c in frame or not 0<=c<F:raise Unknown('occupied/range destination')
   frame[c]=t
  def take(c):
   if c not in frame:raise Unknown('empty release')
   return frame.pop(c)
  while pc<len(plan):
   a,i=plan[pc];pc+=1;r=self.rows[i] if 0<=i<len(self.rows) else None
   if a=='receive':
    t=args[i];self.transit.remove(t);put(i,t)
   elif a in ('open','close','body','enter'):pass
   elif a in ('step','tail'):
    op=r['op'];ch=r['children'];dst=r['dest'];vs=[get(self.rows[j]['dest']) for j in ch]
    if op=='ENTRY':v=self.input;price=(1,0)
    elif op=='LOCAL':v=get(r['binding']);price=(1,0)
    elif op=='LITERAL':v=resolve(self.d['pool'],r['literal']);price=(1,0)
    elif op=='CALL':v=None;price=(1,0)
    else:v,price=op_value(op,vs,r,self.m['choices'])
    self.pay(i,price)
    if op!='CALL':put(dst,self.new(v))
    elif a=='tail':
     pending=[take(self.rows[j]['dest']) for j in ch];self.transit.extend(pending)
   elif a=='pass':
    ch=r['children'];ts=[take(self.rows[j]['dest']) for j in ch];self.transit.extend(ts);self.invariant()
    t=self.run_body('definition_'+r['formals'][8:],ts);self.transit.remove(t);put(r['dest'],t)
   elif a=='jump':
    if frame or pending is None:raise Unknown('tail cleanup')
    for j,t in enumerate(pending):self.transit.remove(t);put(j,t)
    pending=None;pc=body_start;last_select=[]
   elif a=='bind':
    c=self.rows[r['children'][0]]['dest'];put(r['binding'],take(c))
   elif a=='release':self.drop(take(i))
   elif a=='select':
    t=take(self.rows[r['children'][0]]['dest']);v=self.live[t];self.drop(t);arms=r['arms'];k=None
    if is_case(v) and v[1]==self.m['choices'][r['choice']][0]:
     k=next((j for j,z in enumerate(arms) if z[0]==v[2]),None)
     if k is not None:put(arms[k][1],self.new(v[3]))
     elif len(r['children'])==len(arms)+2:k=len(arms)
    if k is None:put(r['dest'],self.new(NONE))
    if pc-1 in branches:
     starts,after=branches[pc-1]
     if k is None:pc=after+1
     else:pc=starts[k]+1;last_select.append(after)
   elif a=='arm':
    if not last_select:raise Unknown('arm without selection')
    pc=last_select.pop()+1
   elif a=='join':
    if not last_select or last_select.pop()!=pc-1:raise Unknown('join')
   elif a in ('return','move'):
    t=take(i)
    if a=='move':self.proj=t
    else:ret=t;self.transit.append(t)
   elif a=='project':self.result=self.live[self.proj]
   elif a=='release_projection':self.drop(self.proj);self.proj=None
   elif a=='finish':
    if frame:raise Unknown('nonempty frame at finish')
    self.frames.pop();self.invariant();return ret
   else:raise Unknown('instruction '+a)
   self.invariant()
  raise Unknown('no finish')
 def run(self):
  try:self.run_body('root');end=('result',pub(self.result))
  except Cut:
   # Abstract stop cleanup, not proving RT physical sweep or full stop records.
   self.frames.clear();self.live.clear();self.transit.clear();self.proj=None;end=('stop',self.axis);self.invariant()
  sample=self.sample or ((0,0),tuple(g-s for s,g in zip(self.spent,self.grant)))
  return self.events,end,sample,self.steps
