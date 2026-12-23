"""Explicit E3 continuation machine, derived from sealed 0406 page evaluator."""
from operators import Operators
from base_model import V,Stop,parse,line,site,bits
import hashlib,json,copy,collections
def canonical(x):return line(x).encode()
def digest(x):return hashlib.sha256(canonical(x)).hexdigest()
class Machine(Operators):
 def __init__(self,d,observer):
  super().__init__(d,observer)
  self.jobs=[dict(k='entry')]; self.result=None; self.stop=None; self.failure=None
  self.done=False;self.steps=0;self.emitted=0
 def emit(self,x):
  super().emit(x);self.emitted+=1
 def pop_output(self):
  b=b''.join(canonical(x) for x in self.lines);self.lines=[];return b
 def step(self):
  if self.done:raise ValueError('finished')
  self.steps+=1
  if self.stop is not None or self.failure is not None:
   # Unwind continuations one at a time; analysis subjects publish their cut.
   if self.jobs:
    j=self.jobs.pop()
    if j['k']=='subject' and self.failure is None:
     self.struct(j['d'],j['o'],j['a'],'analysis-subject-cut',**j['base'],stop=self.stop)
    return
   self.project();return
  if not self.jobs:self.project();return
  j=self.jobs.pop(); k=j['k']
  try:
   if k=='entry':
    if len(self.grounds)>1:raise ValueError(str(len(self.grounds))+' pre-entry faults')
    if self.grounds:self.emit(dict(kind='pre-entry',report=self.grounds[0]));self.done=True;return
    d=self.entry;self.act=1;b=d+'.'+self.defs[d]['parameters'][0];binding=dict(binder=b,bound_by_commit=1,reference=self.input.r)
    self.event(d,'entry',None,'entry',dict(binder=b,handle=self.d['offered'][0],reference=self.input.r),1,0,dict(activation=1,definition=d,bindings=[binding]))
    self.jobs.append(dict(k='eval',d=d,o=self.defs[d]['root'],a=1,env={b:[self.input,binding]}));return
   if k=='return_call':
    assert self.result;self.result=[self.result[0],j['paid'],j['paid']];return
   d,o,a,env=(j[x] for x in ['d','o','a','env']);x=self.defs[d]['sites'][o];t=x[0]
   if k=='let':
    v,p,s=self.result;b=d+'.'+o
    info=dict(binder=b,bound_at_prefix=self.n,let_site=site(d,o),reference=v.r,**({'initializer_origin':p} if p.get('origin') else {'initializer_paid_event':p}))
    self.struct(d,o,a,'let-extension',**info)
    self.jobs.append(dict(k='eval',d=d,o=x[2],a=a,env=dict(env,**{b:[v,dict(info,activation=a)]})));return
   if k=='subject':
    v,p,s=self.result;vi=j['base']['visit'];ch=x[2]
    access=[dict(access='subject-header',phase='AnalysisSelection',reference=v.r)]
    if v.h['kind']=='case' and v.h['choice']==ch:
     for i,(alt,b) in enumerate(x[3]):
      if v.h['alternative']==alt:
       name=d+'.'+o+'.b'+str(i);val=v.s[0];binding=dict(binder=name,reference=val.r,activation=a,analysis_site=site(d,o),analysis_visit=vi,branch_position=i,bound_at_prefix=self.n,subject_reference=v.r,subject_origin=p)
       access.append(dict(access='payload-reference',phase='AnalysisSelection',reference=v.r,obtained_reference=val.r))
       sel=dict(kind='branch',position=i,binding=binding,body=site(d,b));break
     else:b=x[4];binding=None;sel=dict(kind='else',body=site(d,b))
    else:b=None;binding=None;sel=dict(kind='Q-CaseNone',reference=self.none.r)
    self.struct(d,o,a,'analysis-select',**j['base'],accesses=access,selection=sel,subject_header=v.h,subject_origin=p,subject_reference=v.r)
    if b is None:self.result=[self.none,dict(**site(d,o),visit=vi,activation=a,origin='Q-CaseNone'),s]
    else:self.jobs.append(dict(k='eval',d=d,o=b,a=a,env=dict(env,**({binding['binder']:[val,binding]} if binding else {}))))
    return
   if k=='children':
    i=j['i'];children=j['children'];target=j['target'];t=j['t'];values=j['values'];ready=j['ready']
    frame=self.frames[-1]
    if i:
     v,p,s=self.result;values.append(v)
     frame['completed'].append(self.completed(v,p,s,i,d,children[i-1],call=bool(target)))
     if target:ready.append(self.completed(v,p,s,i,d,children[i-1],call=True,ready=True))
     if t in ('tuple','case'):frame['contribution_reads'].append(dict(access='argument-contribution',phase='OperandObtained',position=i,reference=v.r,contribution=v.contribution()))
    if i<len(children):
     child=children[i];frame.update(position=i+1,child=child);j['i']=i+1
     self.jobs += [j,dict(k='eval',d=d,o=child,a=a,env=env)];return
    self.frames.pop();self.apply(d,o,a,frame,values,ready,target,t,x);return
   assert k=='eval'
   if t in ('literal','local'):
    if t=='literal':v=self.vs[x[1]];src=dict(literal=x[1],reference=v.r)
    else:v,src=env[x[1]]
    paid=self.event(d,o,a,t,src,1,0,dict(reference=v.r));self.result=[v,paid,paid];return
   if t=='let':
    self.jobs += [dict(k='let',d=d,o=o,a=a,env=env),dict(k='eval',d=d,o=x[1],a=a,env=env)];return
   if t=='case_of':
    vi=self.visit(d,o);ch=x[2];base=dict(visit=vi,choice=[ch,self.choices[ch]],subject_site=site(d,x[1]),subject_prefix_before=self.n)
    self.struct(d,o,a,'analysis-enter',**base)
    self.jobs += [dict(k='subject',d=d,o=o,a=a,env=env,base=base),dict(k='eval',d=d,o=x[1],a=a,env=env)];return
   target=None
   if t=='call':target=x[1];children=x[2]
   elif t=='prim':t=x[1];children=x[2]
   elif t=='tuple':children=x[1]
   elif t=='case':children=[x[3]]
   else:children=x[1:]
   frame=dict(**site(d,o),activation=a,completed=[])
   if target:frame['target']=target
   else:frame['event']=t
   if t in ('tuple','case'):frame['contribution_reads']=[]
   self.frames.append(frame)
   self.jobs.append(dict(k='children',d=d,o=o,a=a,env=env,i=0,children=children,target=target,t=t,values=[],ready=[]))
  except Stop as z:
   self.stop=z.s;self.failure=z.fail
 def project(self):
  access=[]
  def render(v,i=None):
   base=dict(phase='Projection',observer=self.ob,reference=v.r,**({'failure_argument':i} if i else {}))
   if v.n is not None:access.append(dict(access='natural-payload',**base));return v.n
   access.append(dict(access='construction-header',**base))
   for j,u in enumerate(v.s,1):access.append(dict(access='construction-slot',position=j,obtained_reference=u.r,**base));render(u,i)
   return v.render()
  pr=dict(public_actions=[],later_readable_state={})
  if self.failure:
   target,vs=self.failure;pr['failure']=dict(held=[],payload=dict(definition=target,arguments=[render(v,i) for i,v in enumerate(vs,1)]))
  elif self.stop is not None:pr['stop']={k:self.stop[k] for k in ('axis','cause') if k in self.stop}
  else:pr['result']=render(self.result[0])
  if self.ob=='linked-exact':pr['selected_debit'],pr['available']=self.sample or ([0,0],self.av)
  self.emit(dict(kind='public-projection',projection=pr,private_projection_accesses=access));self.done=True
 def snapshot(self):
  if self.lines:raise ValueError('drain output before snapshot')
  nodes={}
  def enc(v):
   if isinstance(v,V):
    key=line(v.r).rstrip('\n')
    item=dict(ref=v.r,header=v.h,natural=v.n,slots=[enc(u)['$ref'] for u in v.s])
    if key in nodes and nodes[key]!=item:raise ValueError('reference conflict')
    nodes[key]=item
    return {'$ref':key}
   if isinstance(v,dict):return {k:enc(x) for k,x in v.items()}
   if isinstance(v,(tuple,list)):return [enc(x) for x in v]
   return v
  state={k:getattr(self,k) for k in ('jobs','result','stop','failure','done','steps','emitted','frames','n','act','form','last','sample')}
  state['av']=getattr(self,'av',None);state['vis']=[[d,o,v] for (d,o),v in sorted(self.vis.items())]
  z=enc(state);return canonical(dict(version=1,doc=digest(self.d),observer=self.ob,state=z,nodes=nodes))
 @classmethod
 def restore(cls,d,ob,b):
  z=json.loads(b);fields={'version','doc','observer','state','nodes'}
  if set(z)!=fields or z['version']!=1 or z['doc']!=digest(d) or z['observer']!=ob or canonical(z)!=b:raise ValueError('snapshot envelope')
  state=z['state'];keys={'jobs','result','stop','failure','done','steps','emitted','frames','n','act','form','last','sample','av','vis'}
  if set(state)!=keys:raise ValueError('state schema')
  nodes=z['nodes'];resolved={};active=set()
  def lookup(k):
   if k in resolved:return resolved[k]
   if k in active or k not in nodes:raise ValueError('cycle or missing node')
   active.add(k);v=nodes[k]
   if set(v)!={'ref','header','natural','slots'} or line(v['ref']).rstrip('\n')!=k:raise ValueError('node identity')
   u=V(v['ref'],v['header'],tuple(lookup(x) for x in v['slots']),v['natural'])
   resolved[k]=u;active.remove(k);return u
  def dec(x):
   if isinstance(x,dict):
    if set(x)=={'$ref'}:return lookup(x['$ref'])
    return {k:dec(v) for k,v in x.items()}
   if isinstance(x,list):return [dec(v) for v in x]
   return x
  m=cls(d,ob);s=dec(state)
  s['vis']=collections.Counter({(d,o):v for d,o,v in s['vis']})
  for k,v in s.items():setattr(m,k,v)
  if m.snapshot()!=b:raise ValueError('noncanonical/unreachable node')
  return m
def complete(m):
 out=[]
 while not m.done:
  m.step();out.append(m.pop_output())
 return b''.join(out)
