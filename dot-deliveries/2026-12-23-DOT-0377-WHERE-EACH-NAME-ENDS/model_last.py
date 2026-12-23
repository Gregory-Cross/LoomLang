"""R arm beside sealed 0344 S. Only binding-release timeline is different."""
from model_scope import Model,End,Jump,bits
class Last(Model):
 def __init__(self,d):
  super().__init__(d);self.read_cache={};self.ended=set();self.deaths=[]
 def reads(self,d,s):
  k=(d,s)
  if k in self.read_cache:return self.read_cache[k]
  a=self.defs[d]['sites'][s];t=a[0]
  if t=='local':out={a[1]}
  elif t=='let':out=self.reads(d,a[1])|self.reads(d,a[2])
  elif t=='case_of':
   out=set(self.reads(d,a[1]))
   for _,b in a[3]:out|=self.reads(d,b)
   if a[4] is not None:out|=self.reads(d,a[4])
  else:
   out=set()
   for child in self.children(a):out|=self.reads(d,child)
  self.read_cache[k]=frozenset(out);return self.read_cache[k]
 def end_binding(self,h):
  if h in self.ended:return
  self.drop(h);self.ended.add(h)
 def prune(self,env,needed,why):
  for name,h in env.items():
   if name in needed:
    if h in self.ended:raise AssertionError('resurrected binder '+name)
   elif h not in self.ended:
    self.deaths.append({'name':name,'value':self.ref(h),'at_event':len(self.log),'reason':why})
    self.end_binding(h)
 def activate(self,d,args):
  while True:
   z=self.defs[d];env={d+'.'+p:h for p,h in zip(z['parameters'],args)};extra=[]
   try:
    if 'root' in z:root=z['root']
    else:
     for i,rule in enumerate(z['rules']):
      bindings={}
      for p,h in zip(rule['patterns'],args):
       b=self.match(p,self.ref(h))
       if b is None:break
       bindings.update(b)
      else:
       root=rule['body']
       for x,val in bindings.items():
        h=self.hold(val);extra.append(h);env[d+'.r'+str(i)+'.'+x]=h
       # all selected variables now held; only then may inaccessible input bindings end
       break
     else:raise End('no-rule')
    result=self.eval(d,root,env,True,frozenset())
   except Jump as j:
    for h in reversed(extra+args):self.end_binding(h)
    args=j.args2;continue
   for h in reversed(extra+args):self.end_binding(h)
   self.rooms.pop();return result
 def eval(self,d,s,env,tail=False,future=frozenset()):
  a=self.defs[d]['sites'][s];t=a[0]
  self.prune(env,self.reads(d,s)|future,'enter '+d+'.'+s)
  if t in ('local','literal'):
   h=super().eval(d,s,env,tail)
   self.prune(env,future,'acquired '+d+'.'+s)
   return h
  if t=='let':
   h=self.eval(d,a[1],env,False,self.reads(d,a[2])|future)
   b=dict(env);b[d+'.'+s]=h
   try:return self.eval(d,a[2],b,tail,future)
   finally:self.end_binding(h)
  if t=='case_of':
   continuations=frozenset().union(*(self.reads(d,b) for _,b in a[3]),*([] if a[4] is None else [self.reads(d,a[4])]))
   h=self.eval(d,a[1],env,False,continuations|future);v=self.value(h)
   if v[0]=='case' and v[1]==a[2]:
    for i,(j,body) in enumerate(a[3]):
     if j==v[2]:
      b=dict(env);p=self.hold(v[3]);b[d+'.'+s+'.b'+str(i)]=p;self.drop(h)
      try:return self.eval(d,body,b,tail,future)
      finally:self.end_binding(p)
    self.drop(h)
    return self.eval(d,a[4],env,tail,future)
   self.drop(h);out=self.hold('none');self.prune(env,future,'outside '+d+'.'+s);return out
  # Ordered children: each child's future is only later siblings and this activation's continuation.
  children=self.children(a);hs=[]
  for i,child in enumerate(children):
   rest=frozenset().union(*(self.reads(d,x) for x in children[i+1:]))
   hs.append(self.eval(d,child,env,False,rest|future))
  self.prune(env,future,'children acquired '+d+'.'+s)
  vs=[self.value(h) for h in hs];refs=[self.ref(h) for h in hs]
  if t=='call':
   target=a[1];jump=tail and target==d;room=0 if jump else self.room(target)
   self.event(d,s,'jump' if jump else 'call',1,0,room,hs,opens=None if jump else room)
   if jump:raise Jump(hs)
   return self.activate(target,hs)
  # The following quote/result logic is unchanged from sealed 0344.
  hcost=lambda v:bits(v[1]) if v[0]=='nat' else 1
  w=1+sum(map(hcost,vs));c=0;f=None;alias='none';row=t
  if t=='tuple':c=1+len(vs);w=c+sum(map(hcost,vs));f=('tuple',tuple(refs))
  elif t=='case':c=2;w=hcost(vs[0])+2;f=('case',a[1],a[2],refs[0])
  elif t=='length' and vs[0][0]=='tuple':n=len(vs[0][1]);c=bits(n);w=1+c;f=('nat',n)
  elif t=='get' and vs[0][0]=='tuple' and vs[1][0]=='nat':
   n=vs[1][1];w=2+bits(n);alias=vs[0][1][n] if n<len(vs[0][1]) else 'none'
  elif t=='prim' and all(v[0]=='nat' for v in vs):
   x,y=[v[1] for v in vs];aa,bb=bits(x),bits(y);m=max(aa,bb);p=bits(2*(aa+bb+2));row=a[1]
   if row=='add':w=aa+bb+3*(m+1)+4*p;n=x+y;c=bits(n);f=('nat',n)
   elif row=='sub':w=aa+bb+aa+4*p+2*(m+1);n=max(0,x-y);c=bits(n);f=('nat',n)
   elif row=='compare':w=aa+bb+4+4*p+(2*m if aa==bb else 0);c=2;f=('case','order',0 if x<y else 1 if x==y else 2,'empty')
   else:raise ValueError(row)
  if f is not None:alias=None
  out=self.event(d,s,row,w,c,c,hs,formation=f,alias=alias)
  for h in hs:self.drop(h)
  return out
