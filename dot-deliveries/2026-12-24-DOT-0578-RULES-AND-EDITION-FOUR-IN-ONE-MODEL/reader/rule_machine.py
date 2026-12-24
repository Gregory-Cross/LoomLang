"""R+ macro-model: owner tickets, blocks/slot refs, call producers and subject capacity.
Not C helper microinstructions, full record printer or full R+ proof.
"""
import collections
import e4math
from rule_printer import Printer,Unsupported,site,header
from machine0553 import Unknown,Cut,bits,is_case,is_tuple,pub,op_value,EMPTY,NONE,resolve
MAX=2**62-1
class Unmatched(Exception):pass
class Heap:
 def __init__(self,capacity):
  self.capacity=capacity;self.blocks={};self.tickets={};self.generations={};self.next=0;self.formed=0
 def alloc(self,value,slots=(),pool=False,name=None):
  self.next+=1;b=self.next
  if not pool:self.formed+=1;name=['formed',self.formed]
  self.blocks[b]=dict(value=value,slots=tuple(slots),pool=pool,refs=int(pool),name=name)
  for c in slots:self.blocks[c]['refs']+=1
  return b
 def new(self,b,holder,meta):
  sl=next((j for j in range(self.capacity) if j not in self.tickets),None)
  if sl is None:raise Unknown('ticket stage capacity')
  g=(self.generations.get(sl,0)+1)%2**32;self.generations[sl]=g
  self.tickets[sl]=dict(gen=g,block=b,holder=holder,**meta);self.blocks[b]['refs']+=1
  return sl,g
 def get(self,t):
  sl,g=t;x=self.tickets.get(sl)
  if x is None or x['gen']!=g:raise Unknown('stale ticket generation')
  return x
 def move(self,t,src,dst):
  x=self.get(t)
  if x['holder']!=src:raise Unknown('ticket holder/source mismatch')
  x['holder']=dst
 def dec(self,b):
  x=self.blocks[b];x['refs']-=1
  if x['refs']<0:raise Unknown('refcount underflow')
  if x['refs']==0:
   if x['pool']:raise Unknown('pool freed')
   del self.blocks[b]
   for c in x['slots']:self.dec(c)
 def drop(self,t,holder):
  x=self.get(t)
  if x['holder']!=holder:raise Unknown('retire wrong holder')
  del self.tickets[t[0]];self.dec(x['block'])
 def value(self,t):return self.blocks[self.get(t)['block']]['value']
 def check(self,holders):
  if len(holders)!=len(self.tickets) or len(set(holders.values()))!=len(holders):raise Unknown('ticket-owner bijection')
  for holder,t in holders.items():
   x=self.get(t)
   if x['holder']!=holder:raise Unknown('ticket holder invariant')
   if x['block'] not in self.blocks:raise Unknown('dead block')
  refs=collections.Counter()
  for b,x in self.blocks.items():
   refs[b]+=int(x['pool'])
   for c in x['slots']:
    if c not in self.blocks or c>=b:raise Unknown('dead/cyclic slot')
    refs[c]+=1
   if x['slots']:
    vals=[self.blocks[c]['value'] for c in x['slots']]
    if is_tuple(x['value']) and tuple(vals)!=x['value'][1]:raise Unknown('tuple slot contents')
    if is_case(x['value']) and vals!=[x['value'][3]]:raise Unknown('case slot contents')
  for x in self.tickets.values():refs[x['block']]+=1
  if any(x['refs']!=refs[b] or refs[b]<=0 for b,x in self.blocks.items()):raise Unknown('block owner/slot count')
class Machine:
 def __init__(self,m,d,limit=2000):
  self.m=m;self.d=d;self.rows=m['rows'];self.heap=Heap(m['caps'][0]);self.grant=(d['grant']['W'],d['grant']['C']);self.spent=[0,0];self.events=[];self.paid=[];self.visits=collections.Counter();self.mirror={};self.frames=[];self.transit={};self.proj=None;self.accesses=[];self.limit=limit;self.steps=0;self.axis=None;self.sample=None;self.activation=0;self.frameid=0;self.nextpass=0;self.sets=[];self.subjects=[];self.pool={};self.latest=(0,0);self.prefix=0;self.witness=[];self.counts=collections.Counter();self.peaks=[0,0,0,0]
  self.schedule=d['context']['schedule'];self.host=None;self.pending_after=False
  if len(d['offered'])!=1:raise Unknown('unary offered')
  self.input_label=d['admissions'][d['offered'][0]];self.sel=d.get('selection')
  def seed(k):
   if k in self.pool:return self.pool[k]
   v=d['pool'][k];slots=[]
   if type(v)==list and v[0]=='tuple':slots=[seed(x) for x in v[1]]
   elif type(v)==list and v[0]=='case':slots=[seed(v[4])]
   val=resolve(d['pool'],k);name=['canonical','natural-zero'] if val==0 else k
   b=self.heap.alloc(val,slots,True,name);self.pool[k]=b;return b
  roots={self.input_label,*d['builtin_pool'],*[r['literal'] for r in self.rows if r['literal'] is not None]}
  roots|={k for k,v in d['pool'].items() if type(v)==int or type(v)==list and v[0]=='natural'}
  for k in d['pool']:
   if k in roots:seed(k)
  self.empty=next((b for b,x in self.heap.blocks.items() if x['value']==EMPTY),None)
  if self.empty is None:self.empty=self.heap.alloc(EMPTY,(),True,['builtin','empty-tuple'])
  self.none=next((b for b,x in self.heap.blocks.items() if x['value']==NONE),None)
  if self.none is None:self.none=self.heap.alloc(NONE,(self.empty,),True,['builtin','none'])
  self.zero=next((b for b,x in self.heap.blocks.items() if x['name']==['canonical','natural-zero']),None)
  if self.m['profile']=='a4-pair' and self.zero is None:self.zero=self.heap.alloc(0,(),True,['canonical','natural-zero'])
  self.printer=Printer(self)
 def holder(self,f,c):return ('frame',f['id'],c)
 def nexttransit(self):self.nextpass+=1;return ('transit',self.nextpass)
 def inv(self):
  self.steps+=1
  if self.steps>self.limit:raise Unknown('instruction budget')
  owners={self.holder(f,c):t for f in self.frames for c,t in f['cells'].items()};owners.update(self.transit)
  if self.proj is not None:owners['projection']=self.proj
  self.heap.check(owners);self.counts['heap']+=1
  for f in self.frames:
   for c,t in f['cells'].items():
    x=self.heap.get(t)
    if not 0<=c<f['F'] or x['act']!=f['act']:raise Unknown('frame holder/activation')
  T,S,P,Q=self.m['caps'];p=sum(len(a['positions']) for a in self.sets);q=len(self.subjects)
  if len(self.heap.tickets)>T or len(self.sets)>S or p>P or q>Q:raise Unknown('dynamic table capacity')
  if any(not 0<=a<=g<=MAX for a,g in zip(self.spent,self.grant)):raise Unknown('meter envelope')
  if self.activation>MAX or self.prefix>MAX or self.heap.formed>self.prefix*(3 if self.m['profile']=='a4-pair' else 1) or any(v>MAX for v in self.visits.values()):raise Unknown('counter range')
  if self.prefix!=len(self.paid)-int(bool(self.paid) and self.paid[-1] is None):raise Unknown('paid prefix')
  if self.latest!=(self.events[-1][2] if self.events and self.paid[-1] is not None else self.latest):raise Unknown('latest debit')
  # Validate positions positive only where already provisionally landed.
  for a in self.sets:
   if any(v is not None and not 0<v[0]<=self.prefix for v in a['positions']):raise Unknown('producer ordinal range')
  self.peaks=[max(a,b) for a,b in zip(self.peaks,(len(self.heap.tickets),len(self.sets),p,q))];self.counts['capacity']+=1
 def reach(self,i):
  fr=self.m['first'][i];self.visits[fr]+=1;v=self.visits[fr];self.mirror[i]=v;return v
 def land(self,f,i,paid):
  # Climb all analysis positions and let-body positions, to nearest waiting call.
  j=i
  while self.rows[j]['parent']:
   a=self.rows[j];p=a['parent'];r=self.rows[p]
   if r['op']=='CALL':
    s=next((s for s in reversed(self.sets) if s['owner']==f['id'] and s['row']==p),None)
    if s is None:raise Unknown('no waiting producer set')
    s['positions'][a['position']-1]=paid;return
   if r['op']=='ANALYSIS' or r['op']=='LET' and a['position']==2:j=p
   else:return
 def pay(self,f,i,price,args=()):
  self.printer.begin(f,i,price,args)
  r=self.rows[i];v=self.reach(i);op=r['op'];location=r['site'];act=f['act'] if op!='ENTRY' else 1;ordinal=self.prefix+1;paid=(ordinal,act,location,v)
  hit=isinstance(self.schedule,dict) and self.schedule['selection']==[r['definition'],r['occ'],v];after=self.schedule['after'] if hit else None
  if after=='before-quote':self.host=self.schedule['cause'];self.printer.finish(stop=after);raise Cut
  if op=='CALL':
   if not self.sets:raise Unknown('missing call set')
   s=self.sets[-1]
   if s['owner']!=f['id'] or s['row']!=i or len(args)!=len(s['positions']) or len(set(args))!=len(args):raise Unknown('call set identity')
   for t,e in zip(args,s['positions']):
    x=self.heap.get(t)
    if x['assigned'] or x['paid']!=e or e is None or e[0]<=0:raise Unknown('argument producer/assignment')
    x['assigned']=True
   self.counts['producer_check']+=len(args)
  axis='work' if self.spent[0]+price[0]>self.grant[0] else 'construction' if self.spent[1]+price[1]>self.grant[1] else None
  if axis:
   self.events.append((location,op.lower(),(0,0),tuple(self.spent)));self.paid.append(None);self.axis=axis;self.printer.finish(stop=axis)
   if op=='CALL' and self.rows[self.m['roots'][r['callee']]]['op']=='RULES':
    self.printer.structure(f,i,'rule-selection',visit=v,target=r['callee'],phase='WorkCheck',ready_arguments=[self.printer.operand(t,j,ready=True) for j,t in enumerate(args,1)],selection='unreached')
   raise Cut
  if after=='hold':self.host=self.schedule['cause'];self.printer.finish(stop='hold');raise Cut
  if op=='CALL' and not self.current_tail and len(self.frames)>=64:raise Unknown('physical depth guard before commit')
  self.pending_after=after=='commit'
  self.witness.append(dict(paid=paid,operands=[(self.heap.get(t)['paid'],self.heap.blocks[self.heap.get(t)['block']]['name']) for t in args],formation=None));self.prefix=ordinal;self.spent=[a+b for a,b in zip(self.spent,price)];self.latest=price;self.events.append((location,op.lower(),price,tuple(self.spent)));self.paid.append(paid)
  if self.sel==[r['definition'],r['occ'],v]:self.sample=(price,tuple(g-s for s,g in zip(self.spent,self.grant)))
  if op in ('CALL','ENTRY'):self.activation+=1
  self.land(f,i,paid);return paid
 def meta(self,f,paid,role='temporary',origin=None,bound=0,assigned=False):return dict(act=f['act'],paid=paid,role=role,origin=origin,bound=bound,assigned=assigned,payer=None)
 def analysis_line(self,f,i,q,t,k):
  r=self.rows[i];pr=self.printer;z=pr.snap(t);ref=z['ref'];v=z['value'];_,_,visit,prefix=q;origin=pr.origin(z);access=[dict(access='subject-header',phase='AnalysisSelection',reference=ref)]
  if k is None:sel=dict(kind='Q-CaseNone',reference=self.heap.blocks[self.none]['name'])
  elif k<len(r['arms']):
   _,c,binder=r['arms'][k];bt=f['cells'][c];br=self.heap.blocks[self.heap.get(bt)['block']]['name'];binding=dict(binder=binder,reference=br,activation=f['act'],analysis_site=site(r),analysis_visit=visit,branch_position=k,bound_at_prefix=self.prefix,subject_reference=ref,subject_origin=origin);self.heap.get(bt)['branch_binding']=binding;access.append(dict(access='payload-reference',phase='AnalysisSelection',reference=ref,obtained_reference=br));sel=dict(kind='branch',position=k,binding=binding,body=site(self.rows[r['children'][k+1]]))
  else:sel=dict(kind='else',body=site(self.rows[r['children'][k+1]]))
  pr.structure(f,i,'analysis-select',visit=visit,choice=list(self.m['choices'][r['choice']]),subject_site=site(self.rows[r['children'][0]]),subject_prefix_before=prefix,accesses=access,selection=sel,subject_header=header(v,self.m['choices']),subject_origin=origin,subject_reference=ref)
 def run_body(self,name,incoming=(),call_witness=None,frame_call=None):
  if len(self.frames)>=64:raise Unknown('physical depth guard')
  self.frameid+=1;F=self.m['bodies'][name][0];top=name=='root';f=dict(id=self.frameid,act=0 if top else self.activation,F=F,cells={},call=frame_call or call_witness,rule_call=call_witness);self.frames.append(f);cells=f['cells'];plan=self.m['plans'][name];pc=0;pending=None;ret=None;last=[];body_start=next((i for i,(a,_) in enumerate(plan) if a=='body'),0);branches={};stack=[]
  for k,(a,i) in enumerate(plan):
   if (a=='select' and self.rows[i]['arity']>1) or a=='match':stack.append([k,i,[]])
   elif a=='arm':stack[-1][2].append(k)
   elif a=='join':sel,ri,ar=stack.pop();branches[sel]=(ar,k)
  if stack:raise Unknown('branch plan')
  def at(c):
   if c not in cells:raise Unknown('empty cell')
   return cells[c]
  def take(c):return cells.pop(c),self.holder(f,c)
  def put(c,t,source):
   if c in cells or not 0<=c<F:raise Unknown('destination range/occupied')
   self.heap.move(t,source,self.holder(f,c));cells[c]=t
  def new(c,b,meta):
   if c in cells or not 0<=c<F:raise Unknown('fresh destination occupied/range')
   cells[c]=self.heap.new(b,self.holder(f,c),meta)
  def transfer(c):
   t,src=take(c);dst=self.nexttransit();self.heap.move(t,src,dst);self.transit[dst]=t;return dst,t
  def receive(c,z,activation):
   dst,t=z;self.transit.pop(dst);x=self.heap.get(t);x['payer']=x['act'];x['act']=activation;x['bound']=self.prefix;x['role']='parameter';put(c,t,dst)
  self.inv()
  while pc<len(plan):
   a,i=plan[pc];pc+=1;r=self.rows[i] if 0<=i<len(self.rows) else None
   if a=='open':self.sets.append(dict(owner=f['id'],row=i,positions=[None]*r['arity']))
   elif a=='receive':receive(i,incoming[i],f['act'])
   elif a=='close':
    if any(z in self.transit for z,t in incoming) or not self.sets or self.sets[-1]['row']!=call_witness[0]:raise Unknown('close transit/set')
    self.sets.pop()
   elif a=='enter':
    sv=self.reach(i);self.subjects.append((f['id'],i,sv,self.prefix));self.printer.structure(f,i,'analysis-enter',visit=sv,choice=list(self.m['choices'][r['choice']]),subject_site=site(self.rows[r['children'][0]]),subject_prefix_before=self.prefix)
   elif a=='body':pass
   elif a in ('step','tail'):
    op=r['op'];ch=r['children'];args=[at(self.rows[j]['dest']) for j in ch];vs=[self.heap.value(t) for t in args];dst=r['dest'];b=None
    if op=='ENTRY':b=self.pool[self.input_label];price=(1,0)
    elif op=='LOCAL':b=self.heap.get(at(r['binding']))['block'];price=(1,0)
    elif op=='LITERAL':b=self.pool[r['literal']];price=(1,0)
    elif op=='CALL':price=(1,0)
    elif op in e4math.OPS:
     info=e4math.quote(op,vs,self.grant[0]-self.spent[0],self.grant[1]-self.spent[1]);v,price=info['v'],info['price']
    else:v,price=op_value(op,vs,r,self.m['choices'])
    self.current_tail=a=='tail';paid=self.pay(f,i,price,args)
    if op=='ENTRY':f['act']=self.activation
    if op!='CALL':
     if b is None:
      if op=='GET' and is_tuple(vs[0]) and type(vs[1])==int and 0<=vs[1]<len(vs[0][1]):b=self.heap.blocks[self.heap.get(args[0])['block']]['slots'][vs[1]]
      elif price[1]==0:b=self.none
      else:
       slots=[self.heap.get(t)['block'] for t in args] if op in ('TUPLE','CASE') else [self.empty] if op=='COMPARE' else []
       if op=='DIVMOD':
        if vs[1]==0:slots=[self.zero,self.heap.get(args[0])['block']]
        else:slots=[self.heap.alloc(n) for n in v[1]]
       b=self.heap.alloc(v,slots);self.witness[-1]['formation']=self.heap.blocks[b]['name']
     new(dst,b,self.meta(f,paid,'parameter' if op=='ENTRY' else 'temporary',bound=self.prefix if op=='ENTRY' else 0));self.printer.finish(b,stop='commit' if self.pending_after else None)
    else:
     self.printer.finish(stop='commit' if self.pending_after else None)
     if a=='tail' and not self.pending_after:pending=[transfer(self.rows[j]['dest']) for j in ch];reserved=self.activation
    if self.pending_after:self.host=self.schedule['cause'];raise Cut
   elif a=='pass':
    witness=self.paid[-1];ts=[transfer(self.rows[j]['dest']) for j in r['children']];self.inv();retz=self.run_body('definition_'+r['formals'][8:],ts,(i,witness));key,t=retz;self.transit.pop(key);x=self.heap.get(t)
    if x['assigned']:raise Unknown('assigned return ticket')
    x['act']=f['act'];x['paid']=witness;x['role']='temporary';x['origin']=None;put(r['dest'],t,key)
   elif a=='hand':
    if cells or pending is None or not self.sets or self.sets[-1]['row']!=i:raise Unknown('handover transfer')
    self.frames.pop()
    return self.run_body('definition_'+r['formals'][8:],pending,(i,self.paid[-1]),f['call'])
   elif a=='jump':
    if cells or pending is None or not self.sets or self.sets[-1]['row']!=i:raise Unknown('tail transfer')
    f['rule_call']=(i,self.paid[-1]);f['act']=reserved
    for j,z in enumerate(pending):receive(j,z,f['act'])
    self.sets.pop();pending=None;pc=body_start;last=[]
   elif a=='bind':
    c=self.rows[r['children'][0]]['dest'];t,src=take(c);x=self.heap.get(t);z=self.heap.blocks[x['block']];kw=dict(binder=r['site'],bound_at_prefix=self.prefix,let_site=site(r),reference=z['name']);
    if x['origin'] is not None:kw['initializer_origin']=self.printer.origin(self.printer.snap(t))
    else:kw['initializer_paid_event']=self.printer.paid(x['paid'])
    self.printer.structure(f,i,'let-extension',**kw);x['bound']=self.prefix;x['role']='let';put(r['binding'],t,src)
   elif a=='release':t,src=take(i);self.heap.drop(t,src)
   elif a=='match':
    call_i,pw=f['rule_call'];caller_act=pw[1];pr=self.printer;ready=[];ts=[at(j) for j in range(r['choice'])];blocks=[self.heap.get(t)['block'] for t in ts]
    for j,t in enumerate(ts,1):
     x=self.heap.get(t);z=pr.snap(t);row={'position':j,'reference':z['ref'],'paid_event':pr.paid(z['paid'])}
     if z['origin'] is not None:
      z['act']=caller_act;row['origin']=pr.origin(z)
     ready.append(row)
    rejected=[];selected=None;bound=[]
    for k,head in enumerate(r['heads']):
     accesses=[];subs=[];bindings=[];failure=None
     for j,(p,b,raw) in enumerate(zip(head,blocks,ready),1):
      tags,c,binder=p;ref=lambda b:self.heap.blocks[b]['name']
      for depth,(ch,tag) in enumerate(tags):
       x=self.heap.blocks[b];v=x['value'];h=header(v,self.m['choices']);accesses.append(dict(access='pattern-header',phase='RuleSelection',parameter_position=j,payload_depth=depth,reference=ref(b),header=h))
       if not is_case(v):failure={'payload_depth':depth,'reason':'non-case'};break
       expected=[*self.m['choices'][ch],tag];observed=[v[1],dict(self.m['choices'])[v[1]],v[2]]
       if expected!=observed:failure={'payload_depth':depth,'reason':'different-tag','expected':expected,'observed':observed};break
       b1=x['slots'][0];accesses.append(dict(access='pattern-payload-reference',phase='RuleSelection',parameter_position=j,payload_depth=depth,reference=ref(b),obtained_reference=ref(b1)));b=b1
      if failure:break
      depth=len(tags)
      if binder is None:
       x=self.heap.blocks[b];accesses.append(dict(access='empty-payload-header',phase='RuleSelection',parameter_position=j,payload_depth=depth,reference=ref(b),header=header(x['value'],self.m['choices'])))
       if x['value']!=EMPTY:failure={'payload_depth':depth,'reason':'non-empty-payload'};break
      else:
       row=dict(binder=binder,reference=ref(b),rule=k,parameter_position=j,payload_depth=depth,activation=f['act'],bound_at_prefix=pw[0],argument_reference=raw['reference'],argument_paid_event=raw['paid_event'])
       if 'origin'in raw:row['argument_origin']=raw['origin']
       subs.append(row);bindings.append((c,b,row))
     if failure:rejected.append(dict(rule=k,failing_position=j,accesses=accesses,discarded_bindings=subs,failure=failure))
     else:
      selected=dict(rule=k,body=site(self.rows[r['children'][k]]),accesses=accesses,substitution=subs);bound=bindings;break
    call_r=self.rows[call_i];cf={'act':caller_act}
    if selected is None:
     pr.structure(cf,call_i,'rule-selection',visit=pw[3],target=r['definition'],phase='RuleSelection',ready_arguments=ready,selection='unmatched',callee_activation=f['act'],call_commit_ordinal=pw[0],rejected=rejected,failure=dict(definition=r['definition'],argument_references=[a['reference'] for a in ready],held=[]))
     # Failure keeps the original argument vector while all enclosing frames unwind.
     self.failure=dict(payload=dict(definition=r['definition'],arguments=[pub(self.heap.blocks[b]['value']) for b in blocks]),held=[])
     def visit(b,pos):
      x=self.heap.blocks[b];self.accesses.append(dict(access='natural-payload' if type(x['value'])==int else 'construction-header',reference=x['name'],phase='Projection',failure_argument=pos))
      for j,c in enumerate(x['slots'],1):
       self.accesses.append(dict(access='construction-slot',reference=x['name'],obtained_reference=self.heap.blocks[c]['name'],position=j,phase='Projection',failure_argument=pos));visit(c,pos)
     for j,b in enumerate(blocks,1):visit(b,j)
     raise Unmatched
    for c,b,row in bound:
     new(c,b,self.meta(f,None,'rule',bound=self.prefix));self.heap.get(cells[c])['rule_binding']=row
    pr.structure(cf,call_i,'rule-selection',visit=pw[3],target=r['definition'],phase='RuleSelection',ready_arguments=ready,selection='matched',callee_activation=f['act'],call_commit_ordinal=pw[0],rejected=rejected,selected=selected)
    starts,after=branches[pc-1];pc=starts[selected['rule']]+1;last.append(after)
   elif a=='select':
    if not self.subjects or self.subjects[-1][:2]!=(f['id'],i):raise Unknown('subject nesting')
    q=self.subjects.pop();c=self.rows[r['children'][0]]['dest'];t=at(c);x=self.heap.get(t);v=self.heap.value(t);ar=r['arms'];k=None
    if is_case(v) and v[1]==self.m['choices'][r['choice']][0]:
     k=next((j for j,z in enumerate(ar) if z[0]==v[2]),None)
     if k is not None:new(ar[k][1],self.heap.blocks[x['block']]['slots'][0],self.meta(f,None,'branch',q,bound=self.prefix))
     elif len(r['children'])==len(ar)+2:k=len(ar)
    if k is None:new(r['dest'],self.none,self.meta(f,x['paid'],'bare-none',q))
    # Structural branch record separately emitted by page-based printer.
    self.analysis_line(f,i,q,t,k)
    # Crucially new owner acquired *while subject remains owned*: check peak.
    self.inv();t,src=take(c);self.heap.drop(t,src)
    if pc-1 in branches:
     starts,after=branches[pc-1]
     if k is None:pc=after+1
     else:pc=starts[k]+1;last.append(after)
   elif a=='arm':
    if not last:raise Unknown('arm with no select')
    pc=last.pop()+1
   elif a=='join':
    if not last or last.pop()!=pc-1:raise Unknown('join')
   elif a in ('return','move'):
    t=at(i);x=self.heap.get(t)
    if x['assigned']:raise Unknown('return assigned ticket')
    if a=='move':t,src=take(i);self.heap.move(t,src,'projection');x['act']=0;self.proj=t
    else:ret=transfer(i)
   elif a=='project':
    self.result=self.heap.value(self.proj)
    def visit(b):
     x=self.heap.blocks[b];self.accesses.append(dict(access='natural-payload' if type(x['value'])==int else 'construction-header',reference=x['name'],phase='Projection'))
     for j,c in enumerate(x['slots'],1):self.accesses.append(dict(access='construction-slot',reference=x['name'],obtained_reference=self.heap.blocks[c]['name'],position=j,phase='Projection'));visit(c)
    visit(self.heap.get(self.proj)['block'])
   elif a=='release_projection':self.heap.drop(self.proj,'projection');self.proj=None
   elif a=='finish':
    if cells:raise Unknown('finish live frame')
    self.frames.pop();self.inv();return ret
   else:raise Unknown('instruction '+a)
   self.inv()
  raise Unknown('no finish')
 def run(self):
  try:self.run_body('root');end=('result',pub(self.result))
  except Unmatched:
   # No subject-cut on unmatched; projection witnesses already recorded while owned.
   for f in reversed(self.frames):
    for c in sorted(f['cells'],reverse=True):self.heap.drop(f['cells'][c],self.holder(f,c))
    f['cells'].clear()
   for k,t in self.transit.items():self.heap.drop(t,k)
   self.transit.clear();self.frames.clear();self.sets.clear();self.subjects.clear();end=('failure',self.failure);self.inv()
  except Cut:
   stop=next(x['terminal']['stop'] for x in reversed(self.printer.lines) if 'terminal'in x and 'stop'in x['terminal'])
   for fid,i,v,prefix in reversed(self.subjects):
    f=next(f for f in self.frames if f['id']==fid);r=self.rows[i];self.printer.structure(f,i,'analysis-subject-cut',visit=v,choice=list(self.m['choices'][r['choice']]),subject_site=site(self.rows[r['children'][0]]),subject_prefix_before=prefix,stop=stop)
   # Macro cleanup: retire each actual holder; no raw C dying cursor proof.
   for f in reversed(self.frames):
    for c in sorted(f['cells'],reverse=True):self.heap.drop(f['cells'][c],self.holder(f,c))
    f['cells'].clear()
   for k,t in self.transit.items():self.heap.drop(t,k)
   self.transit.clear();self.frames.clear();self.sets.clear();self.subjects.clear()
   if self.proj is not None:self.heap.drop(self.proj,'projection');self.proj=None
   end=('host',self.host) if self.host is not None else ('stop',self.axis);self.inv()
  sample=self.sample or ((0,0),tuple(g-s for s,g in zip(self.spent,self.grant)))
  return self.events,end,sample,self.steps
