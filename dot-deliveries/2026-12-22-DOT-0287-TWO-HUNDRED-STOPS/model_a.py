"""Recursive, value-directed paper evaluation. Not evaluator/runtime code."""
from collections import defaultdict
class Halt(Exception):pass
class Failure(Exception):
 def __init__(self,d,vs): self.d,self.vs=d,vs
def bits(n):return max(1,n.bit_length())
def nat(v):return type(v)==int
def h(v):return bits(v) if nat(v) else 1
def tuplev(v):return ('t',tuple(v))
def case(n,j,v):return ('c',n,j,v)
NONE=case('option',0,tuplev([]))
def wire(v):
 if nat(v):return v
 if v[0]=='t':return ['tuple',[wire(x) for x in v[1]]]
 return ['case',v[1],v[2],wire(v[3])]
def poolval(p,k):
 a=p[k]
 if nat(a):return a
 if a[0]=='natural':return sum((c=='1')<<i for i,c in enumerate(a[2]))
 if a[0]=='tuple':return tuplev(poolval(p,x) for x in a[1])
 return case(a[1],a[3],poolval(p,a[4]))
def arith(op,x,y):
 if not(nat(x) and nat(y)): return op+'.wrong-kind',(h(x)+h(y)+1,0),NONE
 a,b=bits(x),bits(y);m=max(a,b);p=bits(2*(a+b+2))
 if op=='add':return 'add.natural',(a+b+3*(m+1)+4*p,bits(x+y)),x+y
 if op=='sub':return 'sub.natural',(a+b+a+4*p+2*(m+1),bits(max(x-y,0))),max(x-y,0)
 return ('compare.same-width' if a==b else 'compare.different-width'),(a+b+4+4*p+(2*m if a==b else 0),2),case('order',(0 if x<y else 1 if x==y else 2),tuplev([]))
def pattern(p,v):
 if p[0]=='var':return {p[1]:v}
 if nat(v) or v[0]!='c' or (p[1],p[2])!=(v[1],v[2]):return None
 if not p[3]:return {} if v[3]==tuplev([]) else None
 return pattern(p[3][0],v[3])
class Model:
 def __init__(self,doc):
  self.doc=doc;self.defs=doc['program']['definitions'];self.en=doc['program']['entry'];self.schedule=doc['context']['schedule'];self.sel=doc['selection'];self.grant=[doc['grant']['W'],doc['grant']['C']];self.vis=defaultdict(int);self.act=1;self.rows=[];self.pair=[0,0];self.stop=None
 def is_valid(self):
  s=self.schedule
  if s=='no-external-interruption':return True
  if not isinstance(s,dict) or set(s)!={'selection','after','cause'} or s['after'] not in ('before-quote','hold','commit'):return False
  d,o,v=s['selection']
  if not type(v)==int or v<=0 or d not in self.defs:return False
  if o=='entry':return d==self.en
  return o in self.defs[d]['sites'] and self.defs[d]['sites'][o][0] not in ('let','case_of')
 def frm(self,d,o,what,pos,a):return [d,o,what,pos,a]
 def event(self,d,o,a,row,p,frames,subs,jump=False):
  key=d,o;self.vis[key]+=1;v=self.vis[key];sel=[d,o,v]
  t={'site':sel,'activation':a,'planned_row':row,'price':list(p),'context':frames,'subjects':subs,'jump_candidate':jump}
  if len(self.rows)>=500:raise RuntimeError('CAPPED')
  before=[self.grant[i]-self.pair[i] for i in range(2)]
  s=self.schedule; hit=isinstance(s,dict) and s['selection']==sel
  when=s['after'] if hit else None
  if when=='before-quote':
   t.update(phase=when,requested=None,event_debit=[0,0],outstanding_at_stop=[0,0])
  else:
   assert all(before[i]>=p[i] for i in range(2)),('unfunded',sel,before,p)
   if when=='hold':t.update(phase=when,requested=list(p),event_debit=[0,0],outstanding_at_stop=list(p))
   else:
    self.pair=[self.pair[i]+p[i] for i in range(2)];t.update(phase='commit',requested=list(p),event_debit=list(p),outstanding_at_stop=[0,0])
  t['available_after_settlement']=[self.grant[i]-self.pair[i] for i in range(2)]
  self.rows.append(t)
  if hit:
   self.stop={'after':when,'site':sel,'activation':a,'cause':s['cause'],'committed_prefix':len(self.rows)-(when!='commit'),'committed_pair':self.pair[:],'outstanding_at_stop':t['outstanding_at_stop'],'release_once':list(p) if when=='hold' else None,'outstanding_final':[0,0],'subject_cuts':list(reversed(subs)),'logical_open_context':frames}
   if when!='before-quote':self.stop['scheduled_stage']='after_full_hold' if when=='hold' else 'after_commit'
   raise Halt()
 def invoke(self,d,vs,frames,subs,a):
  while True:
   z=self.defs[d]
   if 'root' in z:env={d+'.'+p:v for p,v in zip(z['parameters'],vs)};o=z['root']
   else:
    for j,r in enumerate(z['rules']):
     e={}
     for p,v in zip(r['patterns'],vs):
      h0=pattern(p,v)
      if h0 is None:break
      e.update(h0)
     else:
      env={f'{d}.r{j}.{k}':v for k,v in e.items()};o=r['body'];break
    else:raise Failure(d,vs)
   result=self.eval(d,o,env,frames,subs,a,True)
   if isinstance(result,Jump):vs=result.vs;a=result.a
   else:return result
 def eval(self,d,o,env,frames,subs,a,tail=False):
  z=self.defs[d]['sites'][o];t=z[0]
  def ch(i,which,position,tail0=False,env0=env,subs0=subs):
   return self.eval(d,i,env0,frames+[self.frm(d,o,which,position,a)],subs0,a,tail0)
  if t=='let':
   v=ch(z[1],'let-init',0);return ch(z[2],'let-body',0,tail,{**env,d+'.'+o:v})
  if t=='case_of':
   k=d,o;self.vis[k]+=1;subject=[d,o,self.vis[k],a]
   v=ch(z[1],'subject',0,False,env,subs+[subject])
   if nat(v) or v[0]!='c' or v[1]!=z[2]:return NONE
   for i,(j,b) in enumerate(z[3]):
    if j==v[2]:return ch(b,'arm',i,tail,{**env,f'{d}.{o}.b{i}':v[3]})
   return ch(z[4],'else',0,tail)
  p=(1,0);jump=False
  if t=='local':row='local.read';v=env[z[1]]
  elif t=='literal':row='literal.read';v=poolval(self.doc['pool'],z[1])
  elif t=='prim':v1=ch(z[2][0],'operand',0);v2=ch(z[2][1],'operand',1);row,p,v=arith(z[1],v1,v2)
  elif t=='tuple':
   vs=[ch(x,'field',i) for i,x in enumerate(z[1])];row='tuple.form';p=(sum(map(h,vs))+len(vs)+1,len(vs)+1);v=tuplev(vs)
  elif t=='case':
   v0=ch(z[3],'payload',0);row='case.form';p=(h(v0)+2,2);v=case(z[1],z[2],v0)
  elif t=='length':
   s=ch(z[1],'operand',0)
   if not nat(s) and s[0]=='t':v=len(s[1]);p=(1+bits(v),bits(v));row='length.tuple'
   else:v=NONE;p=(h(s)+1,0);row='length.wrong-kind'
  elif t=='get':
   s=ch(z[1],'operand',0);i=ch(z[2],'operand',1)
   if not nat(s) and s[0]=='t' and nat(i) and i<len(s[1]):v=s[1][i];row='get.inside';p=(2+bits(i),0)
   else:
    row='get.outside' if not nat(s) and s[0]=='t' and nat(i) else 'get.wrong-kind';p=(h(s)+h(i)+1,0);v=NONE
  elif t=='call':
   vs=[ch(x,'argument',i) for i,x in enumerate(z[2])];row='call.ordinary';jump=tail and z[1]==d
   self.event(d,o,a,row,p,frames,subs,jump);self.act+=1
   if jump:return Jump(vs,self.act)
   return self.invoke(z[1],vs,frames+[self.frm(d,o,'callee',0,a)],subs,self.act)
  else:raise AssertionError(t)
  self.event(d,o,a,row,p,frames,subs,jump);return v
 def run(self):
  if not self.is_valid():return {'ending':'tool-error','exit':2,'events':[],'ordinary_projection':None,'linked_projection':None,'balances':None}
  v0=poolval(self.doc['pool'],self.doc['admissions'][self.doc['offered'][0]])
  try:
   self.event(self.en,'entry',1,'top.entry',(1,0),[],[])
   v=self.invoke(self.en,[v0],[],[],1);ending='return';ordinary={'result':wire(v)}
  except Failure as ex:ending='failure';ordinary={'failure':{'definition':ex.d,'arguments':[wire(x) for x in ex.vs],'held':[]}}
  except Halt:ending='interrupt';ordinary={'stop':{'cause':self.stop['cause']}}
  balances=[self.grant[i]-self.pair[i] for i in range(2)]
  paid=len(self.rows)-(ending=='interrupt' and self.stop['after']!='commit')
  sample=next((x for x in self.rows if x['site']==self.sel and x['phase']=='commit'),None)
  ordinary.update(public_actions=[],later_readable_state={})
  linked={**ordinary,'selected_debit':sample['event_debit'] if sample else [0,0],'available':sample['available_after_settlement'] if sample else balances}
  return {'ending':ending,'exit':0,'events':self.rows,'ordinary_projection':ordinary,'linked_projection':linked,'balances':balances,'committed_prefix':paid,'committed_pair':self.pair,'stop':self.stop}
class Jump:
 def __init__(self,vs,a):self.vs,self.a=vs,a
