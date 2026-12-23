"""Independent symbolic L-f model. Standard library only. No compiler/runtime."""
import json,sys
class End(Exception):
 def __init__(self, reason): self.reason=reason
class Jump(Exception):
 def __init__(self,args): self.args2=args
def bits(n): return max(1,n.bit_length())
class Model:
 def __init__(self,d):
  self.d=d; self.defs=d['program']['definitions']; self.entry=d['program']['entry']; self.pool={}; self.v={}; self.holders={}; self.hid=0; self.rooms=[]; self.visits={}; self.k=0; self.log=[]; self.spent=[0,0]; self.grant=[d['grant'][k] for k in 'WCL']; self.peak=0
  for n in d['pool']: self.doc(n)
  self.v['none']=(0,('case','option',0,'empty'))
  self.v['empty']=(0,('tuple',()))
  self.maxevents=2000
 def doc(self,n):
  key='doc:'+n
  if key in self.v: return key
  x=self.d['pool'][n]
  if isinstance(x,int): val=('nat',x)
  elif x[0]=='natural': val=('nat',sum(int(b)<<i for i,b in enumerate(x[2])))
  elif x[0]=='tuple': val=('tuple',tuple(self.doc(a) for a in x[1]))
  elif x[0]=='case': val=('case',x[1],x[3],self.doc(x[4]))
  else: raise ValueError(x)
  self.v[key]=(0,val); return key
 def hold(self,v):
  self.hid+=1; self.holders[self.hid]=v; return self.hid
 def ref(self,h): return self.holders[h]
 def drop(self,h): del self.holders[h]
 def value(self,h): return self.v[self.ref(h)][1]
 def V(self):
  seen=set(); todo=list(self.holders.values())
  while todo:
   x=todo.pop()
   if x in seen: continue
   seen.add(x); c,v=self.v[x]
   if v[0]=='tuple': todo.extend(v[1])
   elif v[0]=='case': todo.append(v[3])
  return sum(self.v[x][0] for x in seen)
 def R(self): return sum(self.rooms)
 def r(self,d,s):
  a=self.defs[d]['sites'][s]; t=a[0]
  if t in ('literal','local'): return 1
  if t=='let': return max(self.r(d,a[1]),1+self.r(d,a[2]))
  if t=='case_of': return max([self.r(d,a[1])]+[1+self.r(d,b) for j,b in a[3]]+([self.r(d,a[4])] if a[4] is not None else []))
  children=self.children(a); return max([1]+[i+self.r(d,x) for i,x in enumerate(children)])
 def children(self,a):
  t=a[0]
  if t in ('call','prim'): return a[2]
  if t=='tuple': return a[1]
  if t=='case': return [a[3]]
  if t=='length': return [a[1]]
  if t=='get': return a[1:]
  return []
 def vars(self,p):
  if p[0]=='var': return 1
  return sum(self.vars(x) for x in p[3])
 def room(self,d):
  z=self.defs[d]
  return 1+len(z['parameters'])+(self.r(d,z['root']) if 'root' in z else max([0]+[sum(self.vars(p) for p in rule['patterns'])+self.r(d,rule['body']) for rule in z['rules']]))
 def event(self,d,s,row,w,c,g,operands,formation=None,alias=None,opens=None):
  if len(self.log)>=self.maxevents: raise End('model-bound')
  key=(d,s); visit=self.visits.get(key,0)+1; self.visits[key]=visit
  e={'site':[d,s,visit],'row':row,'operands':[self.ref(h) for h in operands],'quote':[w,c],'V':self.V(),'R':self.R(),'g':g,'fragments':[]}; self.log.append(e)
  schedule=self.d.get('context',{}).get('schedule'); stop=schedule.get('after') if isinstance(schedule,dict) and schedule['selection']==[d,s,visit] else None
  def finish(reason): e['outcome']=reason; raise End(reason)
  if stop=='before-quote': finish(stop)
  e['fragments'].append('Quote')
  e['fragments'].append('WorkCheck' if row in ('entry','call','add','sub','jump') else 'PairCheck')
  if self.spent[0]+w>self.grant[0]: finish('work')
  if row in ('add','sub'): e['fragments']+=['WorkHold','SizePass']
  if self.spent[1]+c>self.grant[1]: 
   if row in ('add','sub'): e['fragments'].append('Release work hold')
   finish('construction')
  if g:
   deficit=max(0,e['V']+e['R']+g-self.grant[2])
   e['fragments'].append(dict(phase='LiveCheck',affordable=not deficit,deficit=deficit,growth=g,limit=self.grant[2],rooms=e['R'],values=e['V']))
   if deficit:
    if row in ('add','sub'): e['fragments'].append('Release work hold')
    finish('live')
  e['fragments'].append('FullHold')
  if stop=='hold': finish(stop)
  e['fragments']+=['Stage','Commit']
  self.spent[0]+=w; self.spent[1]+=c
  if g: self.peak=max(self.peak,e['V']+e['R']+g)
  out=None
  if formation is not None:
   self.k+=1; name='formed:'+str(self.k); self.v[name]=(c,formation); out=self.hold(name)
  elif alias is not None: out=self.hold(alias)
  if opens is not None: self.rooms.append(opens)
  e['after_commit_alive']=self.V()+self.R(); e['outcome']='paid'
  if out is not None: e['result']=self.ref(out)
  if stop=='commit': finish(stop)
  return out
 def match(self,p,x):
  if p[0]=='var': return {p[1]:x}
  v=self.v[x][1]
  if v[:3]!=('case',p[1],p[2]): return None
  if not p[3]: return {} if self.v[v[3]][1]==('tuple',()) else None
  return self.match(p[3][0],v[3])
 def activate(self,d,args):
  while True:
   z=self.defs[d]; env={d+'.'+p:h for p,h in zip(z['parameters'],args)}; extra=[]
   try:
    if 'root' in z: root=z['root']
    else:
     for i,rule in enumerate(z['rules']):
      bindings={}
      for p,h in zip(rule['patterns'],args):
       b=self.match(p,self.ref(h))
       if b is None: break
       bindings.update(b)
      else:
       root=rule['body']
       for x,val in bindings.items(): 
        h=self.hold(val); extra.append(h); env[d+'.r'+str(i)+'.'+x]=h
       break
     else: raise End('no-rule')
    result=self.eval(d,root,env,True)
   except Jump as j:
    for h in reversed(extra+args): self.drop(h)
    args=j.args2; continue
   for h in reversed(extra+args): self.drop(h)
   self.rooms.pop(); return result
 def eval(self,d,s,env,tail=False):
  a=self.defs[d]['sites'][s]; t=a[0]
  if t=='local': return self.event(d,s,t,1,0,0,[],alias=self.ref(env[a[1]]))
  if t=='literal': return self.event(d,s,t,1,0,0,[],alias=self.doc(a[1]))
  if t=='let':
   h=self.eval(d,a[1],env); b=dict(env); b[d+'.'+s]=h
   try: return self.eval(d,a[2],b,tail)
   finally: self.drop(h)
  if t=='case_of':
   h=self.eval(d,a[1],env); v=self.value(h)
   if v[0]=='case' and v[1]==a[2]:
    for i,(j,body) in enumerate(a[3]):
     if j==v[2]:
      b=dict(env); p=self.hold(v[3]); b[d+'.'+s+'.b'+str(i)]=p; self.drop(h)
      try: return self.eval(d,body,b,tail)
      finally: self.drop(p)
    self.drop(h); return self.eval(d,a[4],env,tail)
   self.drop(h); return self.hold('none')
  hs=[self.eval(d,child,env) for child in self.children(a)]
  vs=[self.value(h) for h in hs]; refs=[self.ref(h) for h in hs]
  if t=='call':
   target=a[1]; jump=tail and target==d; room=0 if jump else self.room(target)
   self.event(d,s,'jump' if jump else 'call',1,0,room,hs,opens=None if jump else room)
   if jump: raise Jump(hs)
   return self.activate(target,hs)
  hcost=lambda v:bits(v[1]) if v[0]=='nat' else 1
  w=1+sum(map(hcost,vs)); c=0; f=None; alias='none'; row=t
  if t=='tuple': c=1+len(vs); w=c+sum(map(hcost,vs)); f=('tuple',tuple(refs))
  elif t=='case': c=2; w=hcost(vs[0])+2; f=('case',a[1],a[2],refs[0])
  elif t=='length' and vs[0][0]=='tuple': n=len(vs[0][1]); c=bits(n); w=1+c; f=('nat',n)
  elif t=='get' and vs[0][0]=='tuple' and vs[1][0]=='nat':
   n=vs[1][1]; w=2+bits(n); alias=vs[0][1][n] if n<len(vs[0][1]) else 'none'
  elif t=='prim' and all(v[0]=='nat' for v in vs):
   x,y=[v[1] for v in vs]; aa,bb=bits(x),bits(y); m=max(aa,bb); p=bits(2*(aa+bb+2)); row=a[1]
   if row=='add': w=aa+bb+3*(m+1)+4*p; n=x+y; c=bits(n); f=('nat',n)
   elif row=='sub': w=aa+bb+aa+4*p+2*(m+1); n=max(0,x-y); c=bits(n); f=('nat',n)
   elif row=='compare': w=aa+bb+4+4*p+(2*m if aa==bb else 0); c=2; f=('case','order',0 if x<y else 1 if x==y else 2,'empty')
   else: raise ValueError(row)
  if f is not None: alias=None
  out=self.event(d,s,row,w,c,c,hs,formation=f,alias=alias)
  for h in hs: self.drop(h)
  return out
 def decode(self,x):
  v=self.v[x][1]
  if v[0]=='nat': return v[1]
  if v[0]=='tuple': return [self.decode(y) for y in v[1]]
  return ['case',v[1],v[2],self.decode(v[3])]
 def run(self):
  h=self.hold(self.doc(self.d['admissions'][self.d['offered'][0]]))
  value=None
  try:
   r=self.room(self.entry); self.event(self.entry,'entry','entry',1,0,r,[h],opens=r)
   final=self.activate(self.entry,[h]); value=self.decode(self.ref(final)); outcome='return'
  except End as e: outcome=e.reason
  return {'outcome':outcome,'value':value,'peak':self.peak,'paid':self.spent,'events':self.log}
if __name__=='__main__':
 for start in json.load(open(sys.argv[1])):
  result=Model(start['document']).run(); print(json.dumps({'id':start['id'],**result},sort_keys=True))
