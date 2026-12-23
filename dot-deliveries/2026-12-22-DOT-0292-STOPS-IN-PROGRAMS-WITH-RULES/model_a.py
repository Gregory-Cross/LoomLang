"""Recursive semantic interpreter of candidate normal E3 logical starts."""
from collections import Counter
class Halt(Exception): pass
def bit(n):return max(1,n.bit_length())
def h(x):return bit(x) if type(x)==int else 1
def cls(x):return 'natural' if type(x)==int else x[0]
def price(op,vs):
 if op in ('entry','local','literal','call'):return {'entry':'top.entry','local':'local.read','literal':'literal.read','call':'call.ordinary'}[op],[1,0]
 if op=='case':return 'case.form',[h(vs[0])+2,2]
 if op=='tuple':return 'tuple.form',[sum(h(x) for x in vs)+len(vs)+1,len(vs)+1]
 raise ValueError(op)
def poolval(pool,k):
 a=pool[k]
 if type(a)==int:return a
 if a[0]=='tuple':return ['tuple',[poolval(pool,x) for x in a[1]]]
 if a[0]=='case':return ['case',a[1],a[3],poolval(pool,a[4])]
 raise ValueError(a)
def match(p,value,j,k=0):
 if p[0]=='var':return None,[[p[1],value]]
 if cls(value)!='case' or value[1:3]!=p[1:3]:return [j,k,'tag-or-kind'],[]
 kids=p[3]
 if not kids:return (None,[]) if value[3]==['tuple',[]] else ([j,k,'nonempty-payload'],[])
 return match(kids[0],value[3],j,k+1)
class Run:
 def __init__(self,d,ignore_schedule=False):
  self.doc=d;self.bal=[d['grant']['W'],d['grant']['C']];self.initial=self.bal[:];self.schedule=None if ignore_schedule else d['context']['schedule'];self.vis=Counter();self.actcounter=1;self.paid=0;self.rows=[];self.sample=None;self.used=set();self.n=0;self.defs=d['program']['definitions']
 def visit(self,d,o):
  self.n+=1
  if self.n>500:raise RuntimeError('CAPPED')
  self.vis[d,o]+=1;return self.vis[d,o]
 def is_target(self,d,o,v,stage):
  return self.schedule is not None and self.schedule['selection']==[d,o,v] and self.schedule['after']==stage
 def terminal(self,kind,d,o,v,act,ctx,**extra):
  closing=list(reversed(ctx))
  if kind in ('interrupt','work','construction'):
   for item in closing:
    if item[0]=='subject':self.rows.append(['subject-cut',*item[1:]])
  self.end=dict(kind=kind,site=[d,o,v,act],paid=self.paid,available=self.bal[:],committed_pair=[x-y for x,y in zip(self.initial,self.bal)],abstract_close=closing,**extra)
  raise Halt
 def event(self,d,o,v,act,depth,op,vs,orig,ctx,ruled=False,target=None):
  pre=self.bal[:];prefix=self.paid;row,q=price(op,vs)
  e=['event',d,o,v,act,depth,row,None,[0,0],pre,prefix,[],vs,'before-quote',None,[]]
  if self.is_target(d,o,v,'before-quote'):
   self.rows.append(e);self.terminal('interrupt',d,o,v,act,ctx,after='before-quote',outstanding=[0,0],released=[],cause=self.schedule['cause'])
  e[7]=q;e[11]=orig if op=='call' else []
  if op=='call':
   assert len(orig)==len(set(orig)) and all(0<x<=self.paid and x not in self.used for x in orig)
   self.used.update(orig)
  axis='work' if pre[0]<q[0] else 'construction' if pre[1]<q[1] else None
  if axis:
   e[13]=axis;e[14]=[max(0,x-y) for x,y in zip(q,pre)];self.rows.append(e)
   if ruled:self.rows.append(['match',d,o,v,act,depth,target,'unreached',vs,[],None,self.paid])
   self.terminal(axis,d,o,v,act,ctx,after=None,outstanding=[0,0],released=[],deficits=e[14])
  if self.is_target(d,o,v,'hold'):
   e[13]='hold';e[15]=[q];self.rows.append(e)
   self.terminal('interrupt',d,o,v,act,ctx,after='hold',outstanding=q,released=[q],cause=self.schedule['cause'])
  self.paid+=1;self.bal=[x-y for x,y in zip(pre,q)];e[8]=q;e[9]=self.bal[:];e[13]='commit' if self.is_target(d,o,v,'commit') else 'paid';self.rows.append(e)
  if [d,o,v]==self.doc['selection']:self.sample=[q,self.bal[:]]
  if e[13]=='commit':self.terminal('interrupt',d,o,v,act,ctx,after='commit',outstanding=[0,0],released=[],cause=self.schedule['cause'])
  return self.paid
 def invoke(self,f,values,caller,cv,cact,depth,ctx,jump,origin):
  spec=self.defs[f];self.actcounter+=1;act=self.actcounter
  nd=depth if jump else depth+1
  argsctx=[['activation',f,act,nd]]
  if jump:
   assert ctx[-1][0]=='activation'
   nextctx=ctx[:-1]+argsctx
  else:nextctx=ctx+argsctx
  if 'rules' in spec:
   tries=[];chosen=None
   for r,rule in enumerate(spec['rules']):
    binds=[];bad=None
    for j,(pat,val) in enumerate(zip(rule['patterns'],values),1):
     bad,bs=match(pat,val,j);binds+=bs
     if bad:break
    tries.append([r,bad,binds])
    if bad is None:chosen=r;break
   self.rows.append(['match',*caller,cv,cact,depth,f,[act,nd,'jump' if jump else 'call'],values,tries,chosen,self.paid])
   if chosen is None:self.terminal('failure',*caller,cv,cact,ctx,definition=f,arguments=values,held=[])
   env={f'{f}.r{chosen}.{k}':val for k,val in binds};body=spec['rules'][chosen]['body']
  else:env={f'{f}.{p}':val for p,val in zip(spec['parameters'],values)};body=spec['root']
  val,_=self.expr(f,body,act,nd,env,nextctx,True)
  return val,origin
 def expr(self,d,o,a,depth,env,ctx,tail):
  n=self.defs[d]['sites'][o];kind=n[0];v=self.visit(d,o)
  if kind in ('local','literal'):
   val=env[n[1]] if kind=='local' else poolval(self.doc['pool'],n[1])
   return val,self.event(d,o,v,a,depth,kind,[val],[],ctx)
  if kind=='case_of':
   self.rows.append(['analysis-enter',d,o,v,a,depth,self.paid])
   sub,origin=self.expr(d,n[1],a,depth,env,ctx+[['subject',d,o,v,a]],False)
   assert sub[0]=='case' and sub[1]==n[2]
   pos=next(i for i,b in enumerate(n[3]) if b[0]==sub[2]);child=n[3][pos][1]
   self.rows.append(['analysis-select',d,o,v,a,depth,pos,sub,origin,self.paid])
   return self.expr(d,child,a,depth,{**env,f'{d}.{o}.b{pos}':sub[3]},ctx+[['branch',d,o,v,a,pos]],tail)
  children=n[2] if kind=='call' else n[1] if kind=='tuple' else [n[3]]
  vals=[];orig=[]
  for child in children:
   val,ori=self.expr(d,child,a,depth,env,ctx+[['operands',d,o,v,a,kind,len(vals)]],False);vals.append(val);orig.append(ori)
  ready=ctx+[['operands',d,o,v,a,kind,len(vals)]]
  if kind=='call':
   f=n[1];paid=self.event(d,o,v,a,depth,kind,vals,orig,ready,'rules' in self.defs[f],f)
   return self.invoke(f,vals,[d,o],v,a,depth,ctx,tail and f==d,paid)
  paid=self.event(d,o,v,a,depth,kind,vals,orig,ready)
  return (['tuple',vals] if kind=='tuple' else ['case',n[1],n[2],vals[0]]),paid
 def run(self):
  inp=poolval(self.doc['pool'],self.doc['admissions'][self.doc['offered'][0]])
  try:
   self.event('main','entry',self.visit('main','entry'),1,1,'entry',[inp],[],[])
   value,_=self.expr('main',self.defs['main']['root'],1,1,{'main.a':inp},[['activation','main',1,1]],True)
   self.end=dict(kind='return',result=value,paid=self.paid,available=self.bal[:],committed_pair=[x-y for x,y in zip(self.initial,self.bal)],abstract_close=[])
  except Halt:pass
  return dict(rows=self.rows,terminal=self.end,linked=self.sample or [[0,0],self.bal[:]])
def run(doc,ignore_schedule=False):return Run(doc,ignore_schedule).run()
