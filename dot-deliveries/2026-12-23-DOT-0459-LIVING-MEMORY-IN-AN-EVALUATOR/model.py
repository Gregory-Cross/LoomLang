"""Proposed logical live-limit executable model, no host-runtime claims."""
import sys,json
from collections import Counter

class Stop(Exception): pass
class Tail(Exception): pass
def width(n): return max(1,n.bit_length())
class Eval:
 def __init__(self,d):
  self.d=d;self.values={};self.owners={};self.frames=[];self.visits=Counter();self.events=[];self.formed=0;self.holdn=0;self.peak=0;self.paid=[0,0]
  self.values.update({'empty':(0,('tuple',())), 'none':(0,('case','option',0,'empty'))})
  for n,v in d['pool'].items():
   value=('nat',v) if isinstance(v,int) else ('tuple',tuple('doc:'+a for a in v[1])) if v[0]=='tuple' else ('case',v[1],v[2],'doc:'+v[3])
   self.values['doc:'+n]=(0,value)
 def value(self,h): return self.values[self.owners[h]][1]
 def hold(self,identity): self.holdn+=1;self.owners[self.holdn]=identity;return self.holdn
 def release(self,*hs):
  for h in hs: del self.owners[h]
 def V(self):
  seen=set();todo=list(self.owners.values())
  while todo:
   a=todo.pop()
   if a in seen:continue
   seen.add(a);v=self.values[a][1]
   if v[0]=='tuple':todo.extend(v[1])
   if v[0]=='case':todo.append(v[3])
  return sum(self.values[a][0] for a in seen)
 def children(self,a):
  t=a[0]
  return a[1] if t=='tuple' else a[2] if t in ('call','prim') else a[3:] if t=='case' else a[1:] if t in ('length','get') else []
 def r(self,d,s):
  a=self.d['defs'][d]['sites'][s]
  if a[0]=='let':return max(self.r(d,a[2]),1+self.r(d,a[3]))
  if a[0]=='analysis':return max([1,self.r(d,a[1])]+[1+self.r(d,b) for _,_,b in a[3]]+([self.r(d,a[4])] if a[4] is not None else []))
  return max([1]+[i+self.r(d,x) for i,x in enumerate(self.children(a))])
 def vars(self,p):return 1 if p[0]=='var' else (self.vars(p[3]) if p[3] is not None else 0)
 def F(self,d):
  z=self.d['defs'][d]
  return 1+len(z['params'])+(self.r(d,z['root']) if 'root' in z else max(sum(self.vars(p) for p in rule['patterns'])+self.r(d,rule['body']) for rule in z['rules']))
 def event(self,d,s,row,w,c,g,hs,form=None,alias=None,openf=None):
  self.visits[d,s]+=1
  V,R=self.V(),sum(self.frames)
  e={'site':[d,s,self.visits[d,s]],'row':row,'operands':[self.owners[h] for h in hs],'quote':[w,c],'V':V,'R':R,'g':g,'outcome':'paid','result':None,'deficit':None};self.events.append(e)
  refusal='work' if self.paid[0]+w>self.d['W'] else 'construction' if self.paid[1]+c>self.d['C'] else 'live' if g and self.d['L'] is not None and V+R+g>self.d['L'] else None
  if refusal:
   e['outcome']=refusal
   if refusal=='live':e['deficit']=V+R+g-self.d['L']
   raise Stop(refusal)
  self.peak=max(self.peak,V+R+g); self.paid[0]+=w;self.paid[1]+=c
  if openf is not None:self.frames.append(openf)
  if form is not None:
   self.formed+=1;alias='formed:'+str(self.formed); self.values[alias]=(c,form)
  if alias is not None:e['result']=alias;return self.hold(alias)
 def pattern(self,p,x):
  if p[0]=='var':return {p[1]:x}
  v=self.values[x][1]
  if v[:3]!=('case',p[1],p[2]):return None
  if p[3] is None:return {} if self.values[v[3]][1]==('tuple',()) else None
  return self.pattern(p[3],v[3])
 def activate(self,d,hs):
  z=self.d['defs'][d]
  while True:
   env=dict(zip(z['params'],hs));extra=[]
   if 'root' in z:root=z['root']
   else:
    env={}
    for rule in z['rules']:
     binds={}
     for p,h in zip(rule['patterns'],hs):
      found=self.pattern(p,self.owners[h])
      if found is None:break
      binds.update(found)
     else:
      root=rule['body'];env={n:self.hold(x) for n,x in binds.items()};extra=list(env.values());break
    else:raise Stop('no-rule')
   try:ans=self.expr(d,root,env,True)
   except Tail as j:self.release(*extra,*hs);hs=j.args[0];continue
   self.release(*extra,*hs);self.frames.pop();return ans
 def expr(self,d,s,env,tail=False):
  a=self.d['defs'][d]['sites'][s];t=a[0]
  if t in ('local','literal'):
   return self.event(d,s,t,1,0,0,[],alias=self.owners[env[a[1]]] if t=='local' else 'doc:'+a[1])
  if t=='let':
   h=self.expr(d,a[2],env)
   try:return self.expr(d,a[3],{**env,a[1]:h},tail)
   finally:self.release(h)
  if t=='analysis':
   h=self.expr(d,a[1],env);v=self.value(h)
   if v[:2]==('case',a[2]):
    for choice,n,b in a[3]:
     if choice==v[2]:
      p=self.hold(v[3]); self.release(h)
      try:return self.expr(d,b,{**env,n:p},tail)
      finally:self.release(p)
    self.release(h)
    if a[4] is not None:return self.expr(d,a[4],env,tail)
   else:self.release(h)
   return self.hold('none')
  hs=[self.expr(d,x,env) for x in self.children(a)]
  vs=[self.value(h) for h in hs];refs=[self.owners[h] for h in hs]
  if t=='call':
   if tail and a[1]==d:
    self.event(d,s,'jump',1,0,0,hs);raise Tail(hs)
   f=self.F(a[1]);self.event(d,s,'call',1,0,f,hs,openf=f);return self.activate(a[1],hs)
  hcost=lambda v:width(v[1]) if v[0]=='nat' else 1
  row=t;form=None;alias=None
  if t=='tuple':c=1+len(hs);w=c+sum(map(hcost,vs));form=('tuple',tuple(refs))
  elif t=='case':c=2;w=2+hcost(vs[0]);form=('case',a[1],a[2],refs[0])
  elif t=='length':n=len(vs[0][1]);c=width(n);w=1+c;form=('nat',n)
  elif t=='get':
   n=vs[1][1];c=0;w=2+width(n);alias=vs[0][1][n] if n<len(vs[0][1]) else 'none'
  else:
   x,y=(v[1] for v in vs);a0,b=width(x),width(y);m=max(a0,b);p=width(2*(a0+b+2));row=a[1]
   if row=='add':w=a0+b+3*(m+1)+4*p;n=x+y;c=width(n);form=('nat',n)
   elif row=='sub':w=a0+b+a0+4*p+2*(m+1);n=max(0,x-y);c=width(n);form=('nat',n)
   else:w=a0+b+4+4*p+(2*m if a0==b else 0);c=2;form=('case','order',0 if x<y else 1 if x==y else 2,'empty')
  out=self.event(d,s,row,w,c,c,hs,form,alias)
  self.release(*hs);return out
 def decode(self,a):
  v=self.values[a][1]
  if v[0]=='nat':return v[1]
  if v[0]=='tuple':return [self.decode(x) for x in v[1]]
  return ['case',v[1],v[2],self.decode(v[3])]
 def run(self):
  d=self.d['entry'];h=self.hold('doc:'+self.d['arg']);value=None
  try:
   f=self.F(d);self.event(d,'$entry','entry',1,0,f,[h],openf=f);result=self.activate(d,[h]);value=self.decode(self.owners[result]);out='return'
  except Stop as e:out=e.args[0]
  return {'id':self.d['id'],'outcome':out,'value':value,'peak':self.peak,'paid':self.paid,'events':self.events}
if __name__=='__main__':
 for line in sys.stdin: print(json.dumps(Eval(json.loads(line)).run(),sort_keys=True))
