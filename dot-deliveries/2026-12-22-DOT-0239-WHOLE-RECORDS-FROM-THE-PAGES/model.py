"""Card 0239, normalized paper E3 only. No other evaluator imported."""
import json,hashlib
from pathlib import Path
from collections import Counter, defaultdict
from dataclasses import dataclass
GAP="GAP: unsealed REF/A1 wire schema or actual producer evidence"
def enc(o):return json.dumps(o,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()+b'\n'
def sha(o):return hashlib.sha256(enc(o)).hexdigest()
def bits(v):return max(1,v.bit_length())
def h(v):return bits(v) if isinstance(v,int) else 1
def plus(a,b):return [a[i]+b[i] for i in range(2)]
def minus(a,b):return [a[i]-b[i] for i in range(2)]
def debt(q,p):return [max(0,q[i]-p[i]) for i in range(2)]
E=('tuple',()); NONE=('case','option',0,E)
@dataclass(frozen=True)
class R:
 v:object
 name:object
 origin:object
 supplier:int
 def fact(self):return dict(ref=self.name,origin=self.origin,paid_event=self.supplier)
class End(Exception):
 def __init__(self,why,info):self.why=why;self.info=info
class Run:
 def __init__(self,o,grant):
  self.o=o;self.p=list(grant);self.initial=list(grant);self.paid=[0,0];self.count=0;self.last=[0,0]
  self.rows=[];self.vis=defaultdict(int);self.frame=[];self.open=[];self.nextname=1;self.nextact=2;self.used=set();self.sample=None;self.turns=0
  self.defs=o['program']['definitions'];self.choices={'option':2,'order':3,'truth':2,**dict(o['declarations'])}
  prior={}
  def expand(label):
   if label in prior:return prior[label]
   a=o['pool'][label]
   v=a if isinstance(a,int) else ('tuple',tuple(expand(x) for x in a[1])) if a[0]=='tuple' else ('case',a[1],a[3],expand(a[4])) if a[0]=='case' else sum((int(b)<<i) for i,b in enumerate(a[2]))
   prior[label]=v;return v
  for label in o['pool']:expand(label)
  assert len(set(prior.values()))==len(prior)
  self.pool=prior
  # Generated offers root both compound constants through builtin_pool;
  # all catalogue naturals seed, including off root.
  self.names={v:(['canonical','natural-zero'] if v==0 else k) for k,v in prior.items()}
  if E not in self.names:self.names[E]=['builtin','empty-tuple']
  if NONE not in self.names:self.names[NONE]=['builtin','none']
  self.input=self.pool[o['admissions'][o['offered'][0]]]
  self.selection=o['selection']
  self.manifest={k: ('all-variable-head' if any(all(p[0]=='var' for p in r['patterns']) for r in f['rules']) else 'coverage-unestablished') for k,f in self.defs.items() if 'rules' in f}
 def emit(self,kind,**kw):
  self.rows.append(dict(kind=kind,**kw,_wire_gap=GAP));assert len(self.rows)<500
 def locus(self,d,s,a):
  self.vis[d,s]+=1;return [d,s,self.vis[d,s],a]
 def structure(self,sub,loc,**kw):
  self.emit('private-structure',structure=sub,locus=loc,available=list(self.p),committed_prefix=self.count,committed_pair=list(self.paid),**kw)
 def event(self,d,s,a,op,q,operands=(),source=None,effect=None,value=None,formed=False,kind='known',widths=None,extra=None,assign=False,ruled=False):
  loc=self.locus(d,s,a); assert self.count<100
  pre=list(self.p);cp=self.count;last=list(self.last)
  facts=[r.fact() for r in operands]
  row=dict(kind='private-event',locus=loc,site=d+'.'+s,operation=op,source=source,operands=facts,pre=pre,post=pre,prior_prefix=cp,committed_prefix=cp,cumulative=list(self.paid),last_debit=last,requested=list(q),deficits=debt(q,pre),holds=[],releases=[],outstanding=[0,0],fragments=['Quote'],debit=[0,0],ordinal=None,terminal=None,assignments=[],accesses=[],pending=[dict(x) for x in self.frame],pending_subjects=list(self.open),_wire_gap=GAP)
  if extra:row.update(extra)
  if assign:
   ids=[r.supplier for r in operands]
   assert len(ids)==len(set(ids)) and all(0<x<=self.count and x not in self.used for x in ids)
   self.used.update(ids);row['assignments']=ids
  if kind=='sized':
   row['fragments']+=['WorkCheck'];row['accesses']+=['ordered-operand-headers']
   if q[0]>pre[0]:
    lo,hi,shape=widths; dl=max(0,lo-pre[1]);dh=max(0,hi-pre[1]); exact=dl if dl==dh else None
    row.update(requested=[q[0],lo if lo==hi else None],deficits=[q[0]-pre[0],exact],width_evidence=dict(shape=shape,min_width=lo,max_width=hi,min_deficit=dl,max_deficit=dh,status='sufficient' if dh==0 else 'short' if dl>0 else 'undetermined',effective_C=pre[1],exact_deficit=exact,term='max(0,bits(result)-C)'))
   else:
    row['fragments']+=['WorkHold','Size','ConstructionCheck'];row['holds']=[[q[0],0]];row['measured_width']=q[1];row['accesses']+=['ordered-read-only-size']
    if q[1]>pre[1]:row['fragments']+=['Release'];row['releases']=[[q[0],0]]
  else:
   row['fragments'].append('PairCheck' if q[1]>0 else 'WorkCheck')
   if op in ('tuple','case','compare','length') or op.startswith('compare.'):row['fragments'][-1]='PairCheck' if q[1]>0 else 'WorkCheck'
   if operands and op not in ('tuple','case','call'):row['accesses']+=['ordered-operand-headers']
  if any(q[i]>pre[i] for i in range(2)):
   axis='work' if q[0]>pre[0] else 'construction'
   row['terminal']={'stop':{'axis':axis,'locus':loc}}
   self.rows.append(row)
   if ruled:self.structure('rule-selection',loc,selection='unreached',arguments=facts)
   raise End('cut',{'axis':axis,'locus':loc})
  row['fragments']+=['FullHold'];row['holds']+=[list(q)]
  if kind=='sized':row['accesses']+=['ordered-emission']
  if op.startswith('compare.') and all(isinstance(r.v,int) for r in operands) and h(operands[0].v)==h(operands[1].v):
   x,y=(r.v for r in operands);digits=[]
   for i in reversed(range(bits(x))):
    b,c=(x>>i)&1,(y>>i)&1;digits.append([i,b,c])
    if b!=c:break
   row['accesses']+=[['comparison-digits',digits]]
  if op=='get' and operands:
   t,i=(r.v for r in operands)
   if isinstance(t,tuple) and t[0]=='tuple' and isinstance(i,int) and t[1] and bits(i)<=bits(len(t[1])):
    row['accesses']+=['index-check']
    if i<len(t[1]):row['accesses']+=[['slot',i]]
  if formed:
   hit=value in self.names
   if not hit:self.names[value]=['formed',self.nextname];self.nextname+=1
   row['interned']=hit
  if value is not None:row['result_name']=self.names[value]
  self.p=minus(self.p,q);self.paid=plus(self.paid,q);self.count+=1;self.last=list(q)
  row.update(post=list(self.p),debit=list(q),ordinal=self.count,cumulative=list(self.paid),committed_prefix=self.count,deficits=[0,0],terminal={'commit':{'effect':effect,'ordinal':self.count}},fragments=row['fragments']+['Stage','Commit'])
  self.rows.append(row)
  if 'transfer_plan' in row:row['transfer_committed']=True
  if loc[:3]==self.selection:self.sample=[list(q),list(self.p)]
  if value is not None:return R(value,self.names[value],['paid',self.count],self.count)
  return self.count
 def children(self,d,a,s,ids,env,op,depth,creator,tail=False):
  out=[]
  for i,child in enumerate(ids):
   frame=dict(site=d+'.'+s,activation=a,operation=op,position=i,child=child,completed=[r.fact() for r in out],contributions=[h(r.v) for r in out] if op in ('tuple','case') else [])
   self.frame.append(frame)
   try:out.append(self.ev(d,a,child,env,depth,creator,False))
   finally:self.frame.pop()
  return out
 def pattern(self,p,r,position,depth,attempt,bind,d,idx):
  if p[0]=='var':
   bind[d+'.r'+str(idx)+'.'+p[1]]=r;attempt.append(['bind',position,depth,p[1],r.name]);return True
  v=r.v;attempt.append(['header',position,depth,r.name])
  if not(isinstance(v,tuple) and v[0]=='case' and v[1:3]==tuple(p[1:3])):attempt.append(['mismatch','kind-or-tag',position,depth]);return False
  pay=v[3];attempt.append(['payload',position,depth,self.names[pay]])
  if not p[3]:
   attempt.append(['empty-header',position,depth]);return pay==E
  return self.pattern(p[3][0],R(pay,self.names[pay],r.origin,r.supplier),position,depth+1,attempt,bind,d,idx)
 def invoke(self,d,a,rs,depth,creator,incoming,callloc):
  f=self.defs[d]
  if 'root' in f:
   env={d+'.'+p:r for p,r in zip(f['parameters'],rs)}
   return self.ev(d,a,f['root'],env,depth,creator,True)
  attempts=[]
  for idx,rule in enumerate(f['rules']):
   bind={};at=[];ok=True
   for pos,(p,r) in enumerate(zip(rule['patterns'],rs),1):
    if not self.pattern(p,r,pos,0,at,bind,d,idx):ok=False;break
   attempts.append(dict(rule=idx,matched=ok,trace=at,tentative={k:v.fact() for k,v in bind.items()}))
   if ok:
    self.structure('rule-selection',callloc,selection='matched',definition=d,activation=a,rule=idx,attempts=attempts,arguments=[r.fact() for r in rs],substitution={k:v.fact() for k,v in bind.items()},incoming=incoming)
    return self.ev(d,a,rule['body'],bind,depth,creator,True)
  self.structure('rule-selection',callloc,selection='unmatched',definition=d,activation=a,attempts=attempts,arguments=[r.fact() for r in rs],incoming=incoming)
  raise End('failure',dict(definition=d,args=[r.v for r in rs],names=[r.name for r in rs],held=[]))
 def ev(self,d,a,s,env,depth,creator,tail):
  node=self.defs[d]['sites'][s];op=node[0]
  if op=='literal':
   v=self.pool[node[1]];return self.event(d,s,a,op,[1,0],source=node[1],value=v,effect='select')
  if op=='local':
   r=env[node[1]];return self.event(d,s,a,op,[1,0],source=node[1],value=r.v,effect='select',extra={'bound_origin':r.origin,'bound_paid_event':r.supplier})
  if op=='let':
   r=self.ev(d,a,node[1],env,depth,creator,False)
   self.structure('let-extension',[d,s,None,a],binder=d+'.'+s,obtained=r.fact())
   return self.ev(d,a,node[2],{**env,d+'.'+s:r},depth,creator,tail)
  if op=='case_of':
   loc=self.locus(d,s,a);self.structure('analysis-enter',loc,choice=node[2]);self.open.append(loc)
   try:r=self.ev(d,a,node[1],env,depth,creator,False)
   except End as e:
    if e.why=='cut':self.structure('analysis-subject-cut',loc,original_stop=e.info)
    raise
   finally:self.open.pop()
   v=r.v;matches=isinstance(v,tuple) and v[0]=='case' and v[1]==node[2];rows=node[3]
   if not matches:
    self.structure('analysis-select',loc,selection='outside',subject=r.fact(),choice=node[2],accesses=['header'])
    return R(NONE,self.names[NONE],['Q-CaseNone',loc],r.supplier)
   for j,(tag,b) in enumerate(rows):
    if v[2]==tag:
     p=v[3];name=d+'.'+s+'.b'+str(j);br=R(p,self.names[p],r.origin,r.supplier)
     self.structure('analysis-select',loc,selection='branch',choice=node[2],subject=r.fact(),position=j,binder=name,held=br.fact(),accesses=['header','payload-slot'])
     return self.ev(d,a,b,{**env,name:br},depth,creator,tail)
   assert node[4] is not None
   self.structure('analysis-select',loc,selection='else',choice=node[2],subject=r.fact(),accesses=['header'])
   return self.ev(d,a,node[4],env,depth,creator,tail)
  if op=='call':
   rs=self.children(d,a,s,node[2],env,op,depth,creator)
   new=self.nextact;self.nextact+=1;isjump=tail and node[1]==d
   if isjump:self.turns+=1;assert self.turns<=10
   o=self.event(d,s,a,'call',[1,0],rs,source=node[1],effect='ordered-bindings',assign=True,ruled='rules' in self.defs[node[1]],extra=dict(transfer_plan=dict(activation=new,depth=depth+(not isjump),jump=isjump,creator=creator if isjump else 'this-commit',latest_incoming='this-commit'),bindings=[r.fact() for r in rs]))
   loc=[d,s,self.vis[d,s],a]
   r=self.invoke(node[1],new,rs,depth+(not isjump),creator if isjump else o,o,loc)
   return R(r.v,r.name,['paid',o],o)
  if op=='tuple':
   rs=self.children(d,a,s,node[1],env,op,depth,creator)
   return self.event(d,s,a,op,[sum(h(r.v) for r in rs)+len(rs)+1,len(rs)+1],rs,value=('tuple',tuple(r.v for r in rs)),formed=True,effect='form',extra={'contributions':[h(r.v) for r in rs]})
  if op=='case':
   rs=self.children(d,a,s,[node[3]],env,op,depth,creator);v=rs[0].v
   return self.event(d,s,a,op,[h(v)+2,2],rs,value=('case',node[1],node[2],v),formed=True,effect='form',extra={'contributions':[h(v)]})
  ids=node[2] if op=='prim' else node[1:];prim=node[1] if op=='prim' else op
  rs=self.children(d,a,s,ids,env,prim,depth,creator);vs=[r.v for r in rs]
  if prim=='length':
   v=vs[0]
   if isinstance(v,tuple) and v[0]=='tuple':n=len(v[1]);return self.event(d,s,a,prim,[1+bits(n),bits(n)],rs,value=n,formed=True,effect='form')
   return self.event(d,s,a,'length.wrong-kind',[h(v)+1,0],rs,value=NONE,effect='select')
  x,y=vs
  if prim=='get':
   r=x[1][y] if isinstance(x,tuple) and x[0]=='tuple' and isinstance(y,int) and y<len(x[1]) else NONE
   return self.event(d,s,a,prim,[h(x)+h(y)+1,0],rs,value=r,effect='select')
  if not(isinstance(x,int) and isinstance(y,int)):
   return self.event(d,s,a,prim+'.wrong-kind',[h(x)+h(y)+1,0],rs,value=NONE,effect='select')
  u,v=bits(x),bits(y);m=max(u,v);p=bits(2*(u+v+2))
  if prim=='compare':
   z=('case','order',(0 if x<y else 1 if x==y else 2),E)
   return self.event(d,s,a,'compare.same-width' if u==v else 'compare.different-width',[u+v+3+4*p+1+(2*m if u==v else 0),2],rs,value=z,formed=True,effect='form',extra={'reserve':3,'temporary':4*p})
  if prim=='add':
   z=x+y;w=u+v+3*(m+1)+4*p;ww=(u+1,u+1,'points') if u==v and u>=2 else (m,m+1,'points');reserve=m+1
  else:
   assert prim=='sub';z=max(0,x-y);w=2*u+v+4*p+2*(m+1);ww=(1,1,'points') if u<v else (1,max(1,u-1),'interval') if u==v else (1,u,'interval') if u==v+1 else (u-1,u,'points');reserve=u
  return self.event(d,s,a,prim,[w,bits(z)],rs,value=z,formed=True,effect='form',kind='sized',widths=ww,extra={'reserve':reserve,'temporary':4*p})
 def finish(self):
  d=self.o['program']['entry'];f=self.defs[d];ending=None
  try:
   o=self.event(d,'entry',1,'entry',[1,0],effect='bind-input',extra={'admitted_input':self.names[self.input]})
   v=R(self.input,self.names[self.input],['paid',o],o);r=self.ev(d,1,f['root'],{d+'.'+f['parameters'][0]:v},1,None,True);ending=dict(result=r.v,result_name=r.name)
  except End as e:
   ending={'stop':{'axis':e.info['axis']}} if e.why=='cut' else {'failure':e.info}
  assert plus(self.p,self.paid)==self.initial
  assert [r['ordinal'] for r in self.rows if r['kind']=='private-event' and r['ordinal'] is not None]==list(range(1,self.count+1))
  assert not self.frame and not self.open
  ords=dict(ending,public_actions=[],later_readable_state={})
  linked=dict(ords);sample=self.sample or [[0,0],self.p];linked.update(selected_debit=sample[0],available=sample[1])
  context=dict(self.o['context'],offered=self.o['offered'],selection=self.selection,choices=self.choices,entry=d,grant=dict(W=self.initial[0],C=self.initial[1]),admitted_input=self.names[self.input],meaning_manifest={'head_coverage':self.manifest,'possible_effects':['unmatched-call'] if 'coverage-unestablished' in self.manifest.values() else [],'_wire_gap':GAP})
  if any(v==0 for v in self.pool.values()):context['canonical_zero']=['canonical','natural-zero']
  def access(v,path=()):
   out=[list(path)]
   if isinstance(v,tuple):
    if v[0]=='tuple':
     for i,child in enumerate(v[1]):out+=access(child,path+(i,))
    else:out+=access(v[3],path+('payload',))
   return out
  accesses=[]
  if 'result' in ending:accesses=access(ending['result'])
  if 'failure' in ending:
   for j,v in enumerate(ending['failure']['args'],1):accesses += [{'failure_argument':j,'path':p} for p in access(v)]
  # normalized, explicit gap: no actual REF access object or rendering claim.
  rec=dict(start_context=context,rows=self.rows,ordinary={'kind':'public-projection','projection':ords,'logical_access_paths':accesses,'private_projection_accesses':GAP},linked={'kind':'public-projection','projection':linked,'logical_access_paths':accesses,'private_projection_accesses':GAP},paid=self.paid,end_available=self.p,commits=self.count,formation_misses=self.nextname-1)
  return rec
def L(x):return ('lit',x)
def V(x):return ('local',x)
def T(*xs):return ('tuple',*xs)
def C(tag,x,name='a'):return ('case',name,tag,x)
def A(x,branches,else_=None):return ('analysis',x,'a',branches,else_)
def P(op,*xs):return ('prim',op,*xs) if op in ('add','sub','compare') else (op,*xs)
def F(target,*xs):return ('call',target,*xs)
def B(name,x,y):return ('let',name,x,y)
def compile_ast(d,expr,params,rule_env=None,sites=None):
 sites={} if sites is None else sites
 def rec(t,env):
  key='n'+str(len(sites));sites[key]=None;op=t[0]
  if op=='lit':n=['literal',t[1]]
  elif op=='local':n=['local',env[t[1]]]
  elif op=='tuple':n=['tuple',[rec(x,env) for x in t[1:]]]
  elif op=='case':n=['case',t[1],t[2],rec(t[3],env)]
  elif op=='prim':n=['prim',t[1],[rec(x,env) for x in t[2:]]]
  elif op in ('get','length'):n=[op,*[rec(x,env) for x in t[1:]]]
  elif op=='call':n=['call',t[1],[rec(x,env) for x in t[2:]]]
  elif op=='let':n=['let',rec(t[2],env),rec(t[3],{**env,t[1]:d+'.'+key})]
  elif op=='analysis':
   n=['case_of',rec(t[1],env),t[2],[[j,rec(b,{**env,x:d+'.'+key+'.b'+str(i)})] for i,(j,x,b) in enumerate(t[3])],rec(t[4],env) if t[4] is not None else None]
  else:raise ValueError(op)
  sites[key]=n;return key
 return rec(expr,({p:d+'.'+p for p in params} if rule_env is None else rule_env)),sites
def offers():
 for k in range(20):
  for n in range(1,17):
   z=V('z');v=L('v'+str(n));one=L('v1');e=L('e');fs={}
   def plain(name,ps,x):
    root,sites=compile_ast(name,x,ps);fs[name]=dict(parameters=ps,root=root,sites=sites)
   def ruled(name,ps,rows):
    sites={};rules=[]
    for i,(patterns,vars,ast) in enumerate(rows):
     root,sites=compile_ast(name,ast,ps,{x:name+'.r'+str(i)+'.'+x for x in vars},sites)
     rules.append(dict(patterns=patterns,body=root))
    fs[name]=dict(parameters=ps,rules=rules,sites=sites)
   outside=A(z,[(0,'x',V('x'))],one)
   exprs=[v,V('p'),B('y',T(z,z),V('y')),T(z,z),T(),C(1,z),P('add',z,one),P('sub',z,z),P('compare',z,one),P('get',T(z,one),one),P('get',T(),one),P('length',T(z,one)),P('add',T(z),one),A(C(0,z),[(0,'x',V('x'))],one),A(C(1,z),[(0,'x',V('x'))],one),outside,T(outside,z)]
   if k<17:x=exprs[k]
   elif k==17:
    plain('f',['u','v'],T(V('u'),V('v')));x=F('f',T(z),outside)
   elif k==18:
    ruled('f',['p'],[
      ([['con','b',0,[]]],[],e),
      ([['con','a',0,[]]],[],one),
      ([['con','a',1,[['var','x']]]],['x'],V('x'))])
    x=F('f',C(1,z) if n%3==1 else C(0,e) if n%3==2 else z)
   else:
    plain('f',['p'],A(V('p'),[(1,'x',F('f',V('x'))),(0,'x',V('x'))],one))
    x=F('f',C(1,C(1,C(0,z))))
   # deliberately include new top let in every text; no dead/inapplicable locations.
   plain('d',['p'],B('z',v,x));d=fs['d']
   # selection: first priced body occurrence after initializer, incl body if structural follow first priced.
   def priced(s):
    t=d['sites'][s]
    if t[0]=='let':return priced(t[1])
    if t[0]=='case_of':return priced(t[1])
    return s
   select=priced(d['sites'][d['root']][2])
   name=f'S{k:02d}-{n:02d}'
   pool={**{'v'+str(i):i for i in range(1,17)},'e':['tuple',[]],'none':['case','option',2,0,'e']}
   if n%2==0:pool['zero']=0
   yield dict(batch='D239-paper',start=name,context=dict(admission='A0',admission_map='M0',build='B0',descriptors=dict(canonical='K0',hash='H0',profile='a3b-pair'),export='b',program=name,schedule='no-external-interruption',scope='serial-root'),pool=pool,admissions={'h0':'v1'},offered=['h0'],grant={'W':5000,'C':5000},declarations=[['a',2],['b',2]],program={'entry':'d','definitions':fs},selection=['d',select,1],builtin_pool=['e','none'])
def run(o,g):return Run(o,g).finish()
def events(rec):return [r for r in rec['rows'] if r['kind']=='private-event']
def signature(r):return [r['locus'],r['operation'],r['ordinal'],r['debit'],r.get('result_name'),r.get('assignments'),r.get('interned')]
# Streaming, bounded, compact manifests. Can regenerate complete records for any ID.
def write_lines(prefix,records,limit=170000):
 i=0;f=None;size=0
 for x in records:
  b=enc(x);assert len(b)<limit
  if f is None or size+len(b)>limit:
   if f:f.close()
   f=open(f'{prefix}-{i:02d}.jsonl','wb');i+=1;size=0
  f.write(b);size+=len(b)
 if f:f.close()
 return i
SELECTED={'S00-01','S02-02','S03-01','S05-02','S07-01','S07-02','S08-01','S14-01','S16-01','S17-01','S18-03','S19-01'}
def main():
 count=Counter();members=defaultdict(Counter);opcount=Counter();kinds=Counter();hashes=set();docs=[];index=[];examples=[]
 def observe(rec):
  for r in rec['rows']+[rec['ordinary'],rec['linked']]:
   kind=r['kind']+((':'+r['structure']) if 'structure' in r else '');kinds[kind]+=1
   for k,x in r.items():
    cat='null' if x is None else 'bool' if type(x)==bool else 'nat' if type(x)==int else 'empty-list' if x==[] else 'list' if isinstance(x,list) else 'object' if isinstance(x,dict) else 'string'
    members[kind+'.'+k][cat]+=1
   if kind=='private-event':opcount[r['operation']]+=1
 for o in offers():
  count['programs']+=1;hashes.add(sha(o['program']))
  g=run(o,[5000,5000]);base=events(g);exact=g['paid'];assert all(x<=5000 for x in exact);o['grant']=dict(W=exact[0],C=exact[1]);docs.append(o)
  full=run(o,exact);assert full['paid']==exact and 'stop' not in full['ordinary']['projection'];assert [signature(e) for e in events(full)]==[signature(e) for e in base]
  plans={tuple(exact):('exact',None)};prev=[0,0]
  for j,r in enumerate(events(full)):
   q=r['debit'];assert q[0]>0;curr=plus(prev,q)
   plans[(curr[0]-1,exact[1])]=('W',j)
   if q[1]:
    plans[(exact[0],curr[1]-1)]=('C',j)
    plans[(curr[0]-1,curr[1]-1)]=('WC',j)
   else:count['zero-C-debits']+=1
   prev=curr
  for grant,(arm,j) in plans.items():
   r=full if arm=='exact' else run(o,grant);ev=events(r);count['runs']+=1;count[arm]+=1;observe(r)
   if j is not None:
    assert r['ordinary']['projection'].get('stop',{}).get('axis')==('work' if arm in ('W','WC') else 'construction'),(o['start'],grant,arm,j)
    assert len(ev)==j+1 and ev[-1]['locus']==base[j]['locus'] and ev[-1]['debit']==[0,0]
    assert [signature(e) for e in ev[:-1]]==[signature(e) for e in base[:j]]
   count['projections']+=2
   index.append(dict(id=o['start'],grant=list(grant),arm=arm,target=j,record_sha256=sha(r),paid=r['paid'],commits=r['commits'],record_rows=len(r['rows']),ending=('cut' if 'stop' in r['ordinary']['projection'] else 'failure' if 'failure' in r['ordinary']['projection'] else 'return')))
   if o['start'] in SELECTED and arm=='exact':examples.append(dict(id=o['start'],grant=list(grant),arm=arm,record=r))
 assert len(hashes)==320
 count['distinct_programs']=len(hashes)
 for prefix,rs in [('STARTS',docs),('REPLAY',index),('EXAMPLES',examples)]:count[prefix+'-shards']=write_lines(prefix,rs)
 out=dict(counts=dict(count),line_kinds=dict(kinds),operation_counts=dict(opcount),field_value_kinds={k:dict(v) for k,v in sorted(members.items())},selected=sorted(SELECTED),selected_transcripts=len(examples))
 Path('COUNTS.json').write_bytes(enc(out));print(json.dumps(count,sort_keys=True));print('selected',len(examples))
if __name__=='__main__':
 import sys
 if len(sys.argv)==5 and sys.argv[1]=='--replay':
  offer=next(o for f in sorted(Path('.').glob('STARTS-*.jsonl')) for l in f.read_text().splitlines() for o in [json.loads(l)] if o['start']==sys.argv[2])
  sys.stdout.buffer.write(enc(run(offer,[int(sys.argv[3]),int(sys.argv[4])])))
 else:main()
