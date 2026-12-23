"""Execute the static marks using 0356's frozen event/price engine."""
from model_scope import Model,End,Jump,bits
from mark import Marks,rule_names
class Audit:
 def __init__(self,d):
  super().__init__(d);self.names={};self.peaks=[];self.deaths=[];self.depth=0;self.waits=0;self.iterations=0;self.jumps=0
 def holder_map(self):return {str(h):{'name':self.names.get(h,'operand/result'),'ref':v} for h,v in self.holders.items()}
 def event(self,*a,**kw):
  before=self.holder_map();future_peak=self.V()+self.R()+a[5]
  out=super().event(*a,**kw)
  if a[5] and future_peak==self.peak and not any(q['peak']==self.peak for q in self.peaks):
   self.peaks.append({'peak':self.peak,'site':self.log[-1]['site'],'holders_before':before,'holders_after':self.holder_map(),'formed_costs':{x:c for x,(c,v) in self.v.items() if c},'room':self.R()})
  if a[2]=='jump':self.jumps+=1
  return out
 def activate(self,d,args):
  self.depth+=1
  if self.depth>1:self.waits+=1
  try:return super().activate(d,args)
  finally:self.depth-=1
class Marked(Audit,Model):
 def __init__(self,d,last):
  super().__init__(d);self.last=last;self.marks=Marks(d['program']).run();self.ended=set();self.binding_seq=0
 def release(self,h,why):
  if h in self.ended:return
  self.deaths.append({'name':self.names.get(h),'ref':self.ref(h),'reason':why,'after_event':len(self.log)})
  self.drop(h);self.ended.add(h)
 def bind(self,env,name,h):
  self.binding_seq+=1;self.names[h]=name+'#'+str(self.binding_seq);env[name]=h
 def end_at(self,d,path,phase,env):
  if not self.last:return
  for name in self.marks.points.get((d,path,phase),()):
   if name not in env:raise AssertionError("mark before binder acquisition: "+repr((d,path,phase,name)))
   h=env[name]
   if h in self.ended or h not in self.holders:raise AssertionError("duplicate or dead mark: "+repr((d,path,phase,name)))
   self.release(h,(d,path,phase))
 def run(self):
  z=super().run()
  from collections import Counter
  if z["outcome"]!="return":
   # Diagnostic name cleanup follows the terminal snapshot, never a semantic earlier end.
   # The modeled terminal result and reached paid events were already obtained in z.
   for h in reversed(list(self.names)):
    if h not in self.ended:self.release(h,"terminal-cleanup")
  ended=Counter(x["name"] for x in self.deaths if x["name"] is not None)
  assert ended==Counter(self.names.values()),("missing/duplicate acquired-name end",ended,Counter(self.names.values()))
  if self.last and z["outcome"]=="return":
   marked=Counter(x["name"] for x in self.deaths if isinstance(x["reason"],tuple))
   assert marked==Counter(self.names.values()),("missing/duplicate normal-path semantic end",marked,Counter(self.names.values()))
  return z
 def activate(self,d,args):
  self.depth+=1
  if self.depth>1:self.waits+=1
  try:return self.activation(d,args)
  finally:self.depth-=1
 def activation(self,d,args):
  while True:
   self.iterations+=1
   z=self.defs[d];env={};extra=[]
   for p,h in zip(z['parameters'],args):self.bind(env,d+'.'+p,h)
   try:
    if 'root' in z:root=z['root'];path=('root',)
    else:
     for i,rule in enumerate(z['rules']):
      bindings={}
      for p,h in zip(rule['patterns'],args):
       b=self.match(p,self.ref(h))
       if b is None:break
       bindings.update(b)
      else:
       root=rule['body'];path=('rule',i)
       for x,val in bindings.items():
        h=self.hold(val);extra.append(h);self.bind(env,d+'.r'+str(i)+'.'+x,h)
       self.end_at(d,path,'parameters-end',env);break
     else:raise End('no-rule')
    self.end_at(d,path,'begin',env)
    result=self.eval(d,root,env,True,path)
   except Jump as j:
    for h in reversed(extra+args):self.release(h,'jump')
    args=j.args2;continue
   for h in reversed(extra+args):self.release(h,'activation-return')
   self.rooms.pop();return result
 def eval(self,d,s,env,tail=False,path=('root',)):
  a=self.defs[d]['sites'][s];t=a[0]
  if t=='local':
   out=self.event(d,s,t,1,0,0,[],alias=self.ref(env[a[1]]))
   self.end_at(d,path,'after-read',env);return out
  if t=='literal':return self.event(d,s,t,1,0,0,[],alias=self.doc(a[1]))
  if t=='let':
   h=self.eval(d,a[1],env,False,path+(0,));b=dict(env);self.bind(b,d+'.'+s,h)
   self.end_at(d,path,'let-begin',b)
   try:result=self.eval(d,a[2],b,tail,path+(1,))
   except End:raise
   except Jump:self.release(h,'let-scope');raise
   self.release(h,'let-scope');return result
  if t=='case_of':
   h=self.eval(d,a[1],env,False,path+(0,));v=self.value(h)
   if v[0]=='case' and v[1]==a[2]:
    for i,(j,body) in enumerate(a[3]):
     if j==v[2]:
      b=dict(env);p=self.hold(v[3]);self.bind(b,d+'.'+s+'.b'+str(i),p);self.drop(h)
      self.end_at(d,path+(i+1,),'select',b);self.end_at(d,path+(i+1,),'begin',b)
      try:result=self.eval(d,body,b,tail,path+(i+1,))
      except End:raise
      except Jump:self.release(p,'branch-scope');raise
      self.release(p,'branch-scope');return result
    self.drop(h);p=path+(len(a[3])+1,);self.end_at(d,p,'else',env)
    return self.eval(d,a[4],env,tail,p)
   self.drop(h);out=self.hold('none');self.end_at(d,path,'outside',env);return out
  hs=[self.eval(d,child,env,False,path+(i,)) for i,child in enumerate(self.children(a))]
  vs=[self.value(h) for h in hs];refs=[self.ref(h) for h in hs]
  if t=='call':
   target=a[1];jump=tail and target==d;room=0 if jump else self.room(target)
   self.event(d,s,'jump' if jump else 'call',1,0,room,hs,opens=None if jump else room)
   if jump:raise Jump(hs)
   return self.activate(target,hs)
  # Same price and formation rules, from the sealed 0356 implementation.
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
