"""Independent E3 page model. Exact logical records; no physical failure injection."""
import json,sys,copy,collections,re
def obj(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError("duplicate member")
  d[k]=v
 return d
def parse(b):
 s=b.decode('utf8')
 if '\\' in s:raise ValueError("escapes")
 d=json.loads(s,object_pairs_hook=obj,parse_float=lambda x:(_ for _ in ()).throw(ValueError("float")),parse_constant=lambda x:(_ for _ in ()).throw(ValueError("constant")))
 def check(x,n=0):
  if type(x) in (dict,list):
   if n>=64:raise ValueError("depth")
   for v in (x.values() if type(x)==dict else x):check(v,n+1)
  elif x is not None and type(x)!=str and (type(x)!=int or x<0):raise ValueError("scalar")
 check(d);return d
def line(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n'
def site(d,o):return dict(definition=d,occurrence=o,site=d+'.'+o)
def bits(x):return max(1,x.bit_length())
def req(ok): 
 if not ok:raise ValueError("document")
def fields(x,ks):req(type(x)==dict and set(x)==set(ks.split()))
def name(s):req(type(s)==str and s and '.' not in s and s!='entry')
def nat(x):req(type(x)==int and x>=0)
class V:
 def __init__(self,r,h,s=(),n=None):self.r=r;self.h=h;self.s=s;self.n=n
 def contribution(self):return bits(self.n) if self.n is not None else 1
 def content(self):return self.n if self.n is not None else (tuple(self.h.items()),tuple(v.content() for v in self.s))
 def render(self):
  if self.n is not None:return str(self.n)
  if self.h['kind']=='tuple':return '⟨'+','.join(v.render() for v in self.s)+'⟩'
  return self.h['choice']+'.'+str(self.h['alternative'])+'('+self.s[0].render()+')'
def tup(r,s):return V(r,dict(kind='tuple',arity=len(s)),s)
def case(r,c,n,j,v):return V(r,dict(kind='case',choice=c,count=n,alternative=j),(v,))
def number(r,n):return V(r,dict(kind='natural'),n=n)
class Stop(Exception):
 def __init__(self,s,fail=None):self.s=s;self.fail=fail
class Run:
 def __init__(self,d,observer):
  self.d=d; self.ob=observer; self.lines=[]; self.ctx=d['context'];self.profile=self.ctx['descriptors']['profile'];self.defs=d['program']['definitions'];self.entry=d['program']['entry'];self.g=d['grant'];self.grounds=[];self.vs={};self.vis=collections.Counter();self.frames=[];self.n=0;self.act=0;self.form=0;self.last=[0,0];self.sample=None;self.used=set()
  self.validate()
 def emit(self,x):self.lines.append(copy.deepcopy(dict(batch=self.d['batch'],start=self.d['start'],observer=self.ob,**x)))
 def ground(self,category,cause,kind,loc,**extra):self.grounds.append(dict(category=category,cause=cause,detail=cause,phase='pre-entry',subject=dict(kind='program',program=self.ctx['program']),locus=dict(kind=kind,**loc),**extra))
 def validate(self):
  d=self.d;c=self.ctx
  fields(d,'batch start context pool admissions offered grant declarations program selection builtin_pool');req(type(d['batch']) is str and type(d['start']) is str)
  fields(c,'admission admission_map build descriptors export program schedule scope');fields(c['descriptors'],'canonical hash profile');req(all(type(c[k]) is str for k in ('admission','admission_map','build','export','program','scope')))
  req(c['descriptors']['canonical']=='K0' and c['descriptors']['hash']=='H0' and self.profile in ('a3a-pair','a3b-pair') and c['export']=='b' and c['scope']=='serial-root')
  fields(d['program'],'entry definitions'); req(self.entry in self.defs and len(d['offered'])==1);req(set(self.g)<= {'W','C'})
  for n in self.g.values():nat(n)
  if len(self.g)!=2:self.ground('configuration','missing-required-grant','export',dict(export=c['export']))
  self.choices=dict(option=2,order=3,truth=2);seen=set();amb=set()
  for pos,(k,v) in enumerate(d['declarations'].items() if type(d['declarations'])==dict else d['declarations']):
   nat(v); req(not any(t in k for t in '.(),⟨⟩'))
   if k in seen:self.ground('admission','duplicate-choice-declaration','declaration',dict(declaration_position=pos),choice=k);amb.add(k)
   if k in ('option','order','truth'):self.ground('admission','built-in-choice-redeclared','declaration',dict(declaration_position=pos),choice=k);amb.add(k)
   seen.add(k);self.choices[k]=v
  for k in amb:self.choices.pop(k,None)
  self.amb=amb; pool=d['pool']; visiting=set()
  def decode(k):
   req(k in pool and k not in visiting)
   if k in self.vs:return self.vs[k]
   visiting.add(k);x=pool[k]
   if type(x)==int:nat(x);v=number(k if x else ['canonical','natural-zero'],x)
   elif x[0]=='natural':
    _,w,b=x;req(w==len(b) and w>0 and set(b)<=set('01') and (w==1 or b[-1]=='1'));n=int(b[::-1],2);v=number(k if n else ['canonical','natural-zero'],n)
   elif x[0]=='tuple':req(len(x)==2);v=tup(k,[decode(a) for a in x[1]])
   else:
    req(x[0]=='case' and len(x)==5);_,ch,c,j,r=x;nat(c);nat(j);v=case(k,ch,c,j,decode(r))
   visiting.remove(k);self.vs[k]=v;return v
  for k in pool:decode(k)
  cs=[v.content() for v in self.vs.values()];req(len(set(cs))==len(cs))
  for k in d['admissions'].values():req(k in pool)
  h=d['offered'][0];self.input=self.vs.get(d['admissions'].get(h))
  if self.input is None:self.ground('admission','unadmitted-handle','handle',dict(admission_map=c['admission_map'],offered=d['offered']))
  roots=[]
  if self.input:roots.append((d['admissions'][h],'input',dict(handle=h,reference=d['admissions'][h])))
  roots += [(k,'builtin',dict(reference=k)) for k in d['builtin_pool']]
  def tag(ch,j,loc,kind,pattern=False):
   if ch not in self.choices:
    if ch not in amb:self.ground('admission','undeclared-pattern-choice' if pattern else 'undeclared-choice',kind,loc,**(dict(choice=ch) if pattern else dict(choice=ch,alternative=j)))
   elif j>=self.choices[ch]:self.ground('admission','pattern-alternative-out-of-range' if pattern else 'case-number-out-of-range',kind,loc,choice=ch,alternative=j,count=self.choices[ch])
  self.cover={}
  for dn,f in self.defs.items():
   name(dn);fields(f,'parameters sites '+('root' if 'root'in f else 'rules'));ps=f['parameters'];ss=f['sites'];req(len(ps)==len(set(ps)) and not set(ps)&set(ss))
   for p in ps:name(p)
   for o in ss:name(o)
   visited=set()
   def walk(o,env):
    req(o in ss and o not in visited);visited.add(o);x=ss[o];t=x[0];loc=dict(definition=dn,occurrence=o)
    if t=='local':req(len(x)==2 and env.count(x[1])==1)
    elif t=='literal':req(len(x)==2 and x[1] in pool);roots.append((x[1],'literal',dict(**site(dn,o),reference=x[1])))
    elif t=='let':req(len(x)==3);walk(x[1],env);walk(x[2],env+[dn+'.'+o])
    elif t=='call':
     req(len(x)==3 and x[1] in self.defs and len(x[2])>0 and len(x[2])==len(self.defs[x[1]]['parameters']))
     for a in x[2]:walk(a,env)
    elif t=='tuple':
     req(len(x)==2)
     for a in x[1]:walk(a,env)
    elif t=='case':req(len(x)==4);nat(x[2]);tag(x[1],x[2],loc,'constructor');walk(x[3],env)
    elif t=='case_of':
     ch=x[2];cnt=self.choices.get(ch)
     if cnt is None and ch not in amb:self.ground('admission','undeclared-analysis-choice','occurrence',loc,choice=ch)
     numbers=set();walk(x[1],env)
     for i,(j,b) in enumerate(x[3]):
      nat(j);ex=dict(choice=ch,position=i,alternative=j,**({'count':cnt} if cnt is not None else {}))
      if j in numbers:self.ground('admission','duplicate-branch-number','occurrence',loc,**ex)
      if cnt is not None and j>=cnt:self.ground('admission','branch-number-out-of-range','occurrence',loc,**ex)
      numbers.add(j);walk(b,env+[dn+'.'+o+'.b'+str(i)])
     if x[4] is not None:walk(x[4],env)
     elif cnt is not None and sum(j<cnt for j in numbers)!=cnt:self.ground('admission','incomplete-case-coverage','occurrence',loc)
     if self.profile=='a3a-pair':self.ground('profile','missing-operation-row','occurrence',loc,operation='analysis',profile=self.profile)
    elif t=='prim':
     req(len(x)==3 and x[1] in ('add','sub','compare') and len(x[2])==2)
     for a in dict.fromkeys(x[2]):walk(a,env)
    elif t in ('length','get'):
     req(len(x)==(2 if t=='length' else 3))
     for a in x[1:]:walk(a,env)
    else:req(False)
   if 'root' in f:walk(f['root'],[dn+'.'+p for p in ps])
   else:
    req(dn!=self.entry)
    if self.profile=='a3a-pair':self.ground('profile','missing-operation-row','definition',dict(definition=dn),operation='rule-selection',profile=self.profile)
    if not f['rules']:self.ground('admission','empty-rule-definition','definition',dict(definition=dn))
    self.cover[dn]='all-variable-head' if any(all(p[0]=='var' for p in r['patterns']) for r in f['rules']) else 'coverage-unestablished'
    for i,r in enumerate(f['rules']):
     fields(r,'patterns body');variables=set();pats=r['patterns']
     if len(pats)!=len(ps):self.ground('admission','rule-head-arity','rule-head',dict(definition=dn,rule=i),expected=len(ps),observed=len(pats))
     def pat(p,j,depth):
      loc=dict(definition=dn,rule=i,parameter_position=j,payload_depth=depth)
      if p[0]=='var':
       name(p[1])
       if p[1] in variables:self.ground('admission','duplicate-pattern-variable','rule-head',loc,variable=p[1])
       variables.add(p[1])
      else:
       req(p[0]=='con' and len(p)==4 and len(p[3])<=1);nat(p[2]);tag(p[1],p[2],loc,'rule-head',True)
       for q in p[3]:pat(q,j,depth+1)
     for j,p in enumerate(pats,1):pat(p,j,0)
     walk(r['body'],[dn+'.r'+str(i)+'.'+v for v in variables])
   req(visited==set(ss))
  req(len(self.defs[self.entry]['parameters'])==1)
  rooted=set();vis=0
  def root(k,kind,loc,path):
   nonlocal vis
   req(k in pool);v=self.vs[k];rooted.add(k);vis+=1;req(vis<=200000)
   if v.h['kind']=='case':
    ch=v.h['choice'];count=v.h['count'];j=v.h['alternative'];ex=dict(alternative=j,catalogue_reference=k,choice=ch,count=count,path=path)
    if ch not in amb and self.choices.get(ch)!=count:self.ground('admission','choice-descriptor-outside-program',kind,loc,**ex)
    if j>=count:self.ground('admission','root-case-number-out-of-range',kind,loc,**ex)
   x=pool[k]
   children=x[1] if type(x)==list and x[0]=='tuple' else [x[4]] if type(x)==list and x[0]=='case' else []
   for a in children:root(a,kind,loc,path+[a])
  for k,kind,loc in roots:root(k,kind,loc,[k])
  self.empty=next((self.vs[k] for k in rooted if self.vs[k].h==dict(kind='tuple',arity=0)),tup(['builtin','empty-tuple'],[]))
  self.none=next((self.vs[k] for k in rooted if self.vs[k].h==dict(kind='case',choice='option',count=2,alternative=0) and self.vs[k].s[0].h==dict(kind='tuple',arity=0)),case(['builtin','none'],'option',2,0,self.empty))
  def classify(s):
   dn,o,v=s;nat(v);req(type(dn)==type(o)==str)
   if dn not in self.defs:return 'unknown-occurrence'
   if o=='entry':return None if dn==self.entry else 'structural-selection'
   if o not in self.defs[dn]['sites']:return 'unknown-occurrence'
   return 'structural-selection' if self.defs[dn]['sites'][o][0] in ('let','case_of') else None
  k=classify(d['selection'])
  if self.ob=='linked-exact':
   if not d['selection'][2]:self.ground('configuration','visit-zero','selection',dict(selection=d['selection']))
   if k:self.ground('admission' if k=='structural-selection' else 'configuration',k,'selection',dict(selection=d['selection']))
  self.sched=c['schedule']
  if type(self.sched)==dict:
   fields(self.sched,'selection after cause');req(type(self.sched['cause']) is str);req(classify(self.sched['selection']) is None and self.sched['selection'][2]>0 and self.sched['after'] in ('before-quote','hold','commit'))
  else:req(self.sched=='no-external-interruption')
  if self.grounds:return
  live={self.entry};done=set()
  def screen(dn,o):
   x=self.defs[dn]['sites'][o];t=x[0]
   if t=='call':live.add(x[1]);children=x[2]
   elif t=='prim':children=x[2]
   elif t=='tuple':children=x[1]
   elif t=='case':children=[x[3]]
   elif t=='let':children=x[1:]
   elif t=='case_of':children=[x[1]]+[a[1] for a in x[3]]+([x[4]] if x[4] is not None else [])
   elif t in ('length','get'):children=x[1:]
   else:children=[]
   if t in ('prim','length','get'):
    for a in children:
     z=self.defs[dn]['sites'][a]
     while z[0]=='let':z=self.defs[dn]['sites'][z[2]]
     req(z[0]!='case_of')
   for a in children:screen(dn,a)
  while live-done:
   dn=next(iter(live-done));done.add(dn);f=self.defs[dn]
   if 'root'in f:screen(dn,f['root'])
   else:
    for r in f['rules']:
     screen(dn,r['body'])
     if all(p[0]=='var' for p in r['patterns']):break
  self.sc=dict(c,offered=d['offered'],selection=d['selection'],entry=self.entry,grant=self.g,choices=self.choices,admitted_input=self.input.r)
  if any(v.n==0 for v in self.vs.values()):self.sc['canonical_zero']=['canonical','natural-zero']
  if self.profile=='a3b-pair':self.sc['meaning_manifest']=dict(head_coverage=self.cover,possible_effects=['unmatched-call'] if 'coverage-unestablished' in self.cover.values() else [])
  self.initial=[self.g['W'],self.g['C']];self.av=self.initial[:]
 def prefix(self):return [a-b for a,b in zip(self.initial,self.av)]
 def visit(self,d,o):self.vis[d,o]+=1;return self.vis[d,o]
 def struct(self,d,o,a,t,**x):self.emit(dict(kind='private-structure',start_context=self.sc,**site(d,o),activation=a,transition=t,available=self.av,committed_prefix=self.n,**x))
 def completed(self,v,origin,supply,pos,d,o,call=False,ready=False):
  r=dict(position=pos,reference=v.r)
  if not call:r['site']=site(d,o)
  if origin.get('origin'):
   r['origin']=origin
   if ready:r['paid_event']=supply
  else:r['paid_event']=origin
  return r
 def event(self,d,o,a,t,source,w,c,stage,*,q=None,arith=None,pair=False,primitive=None,position=None):
  v=self.visit(d,o);s=site(d,o);before=self.av[:];n=self.n;fr=[];holds=[];released=[];paid=None;phase='Commit';stop=None;requested=[w,c];deficits=[max(0,w-before[0]),max(0,c-before[1])];schedule=self.sched;after=schedule['after'] if type(schedule)==dict and schedule['selection']==[d,o,v] else None
  def host(out):
   z=dict(**s,visit=v,phase='HostStop',cause=schedule['cause'],after=after,committed_prefix=self.n,committed_pair=self.prefix(),outstanding_at_stop=out)
   if after!='before-quote':z['scheduled_stage']='after_full_hold' if after=='hold' else 'after_commit'
   return z
  if after=='before-quote':stop=host([0,0]);requested=deficits=None;phase='HostStop'
  else:
   fr.append(dict(phase='Quote',requested=[w,None] if arith else requested,**(q or {})))
   ch=dict(phase='PairCheck',work_affordable=before[0]>=w,construction_affordable=before[1]>=c) if pair else dict(phase='WorkCheck',affordable=before[0]>=w)
   fr.append(ch)
   if before[0]<w or pair and before[1]<c:
    axis='work' if before[0]<w else 'construction';phase=ch['phase']
    if arith:
     S,D,ev=arith[1];requested=[w,S[0] if len(S)==1 else None];deficits=[w-before[0],D[0] if len(D)==1 else None];ch.update(size_pass='unreached',width_evidence=ev)
    stop=dict(**s,visit=v,axis=axis,phase=phase,limiting_scope='serial-root')
   else:
    if arith:
     holds.append([w,0]);fr.extend([dict(phase='WorkHold',pair=[w,0],unreserved=[before[0]-w,before[1]]),dict(phase='SizePass',construction=c,digit_reads=arith[0])])
     if before[1]<c:
      phase='ConstructionCheck';released.append([w,0]);fr.extend([dict(phase=phase,affordable=False,deficit=c-before[1]),dict(phase='Release',pair=[w,0])]);stop=dict(**s,visit=v,axis='construction',phase=phase,limiting_scope='serial-root')
    if not stop:
     holds.append([w,c]);fr.append(dict(phase='FullHold',pair=[w,c],unreserved=[before[0]-w,before[1]-c],**({'replaces':[w,0]} if arith else {})))
     if after=='hold':
      phase='HostStop';stop=host([w,c]);released.append([w,c]);fr.extend([dict(phase='HostStop',after='hold',cause=schedule['cause'],outstanding=[w,c]),dict(phase='Release',pair=[w,c])])
     else:
      if position:fr.append(position)
      self.n+=1;self.av=[before[0]-w,before[1]-c];self.last=[w,c]
      newact=stage.get('activation',a);paid=dict(**s,visit=v,activation=newact if t=='entry' else a,commit_ordinal=self.n)
      fr.extend([dict(phase='Stage',**stage),dict(phase='Commit',debit=[w,c],paid_event=paid,publication=stage)])
      if self.d['selection']==[d,o,v]:self.sample=([w,c],self.av[:])
      if after=='commit':stop=host([0,0])
  terminal={}
  if paid:terminal['commit']=paid
  if stop:terminal['stop']=stop
  r=dict(kind='private-event',start_context=self.sc,**s,visit=v,activation=a,event=t,source=source,initial=self.initial,balances_before=before,requested=requested,deficits=deficits,settled=self.av,attempted_debit=[w,c] if paid else None,debit_attempted=bool(paid),event_debit=[w,c] if paid else [0,0],latest_debit=self.last,committed_prefix_before=n,committed_prefix_after=self.n,committed_pair=self.prefix(),fragments=fr,holds_reached=holds,holds_released=released,holds_consumed=[[w,c]] if paid else [],outstanding=[0,0],held_account=[],request_prefix=[],trail_prefix=[],pending_arguments=[f for f in self.frames if 'target'in f],phase=phase,terminal=terminal)
  for k,ts in [('pending_primitives',('add','sub','compare','length','get')),('pending_construction',('tuple','case'))]:
   fs=[f for f in self.frames if f.get('event') in ts]
   if fs or k=='pending_primitives' and after=='before-quote':r[k]=fs
  if after=='before-quote':r['pending_loops']=[]
  elif primitive:
   if paid:r['primitive']=primitive
   else:r['primitive']=dict(position_check='unreached',result_source='unreached',route=primitive['route'] if arith and after=='hold' else 'unreached')
  self.emit(r)
  if stop:raise Stop(stop)
  return paid
 def eval(self,d,o,a,env):
  x=self.defs[d]['sites'][o];t=x[0]
  if t in ('literal','local'):
   if t=='literal':v=self.vs[x[1]];src=dict(literal=x[1],reference=v.r)
   else:v,src=env[x[1]]
   p=self.event(d,o,a,t,src,1,0,dict(reference=v.r));return v,p,p
  if t=='let':
   v,p,s=self.eval(d,x[1],a,env);b=d+'.'+o
   info=dict(binder=b,bound_at_prefix=self.n,let_site=site(d,o),reference=v.r,**({'initializer_origin':p} if p.get('origin') else {'initializer_paid_event':p}))
   self.struct(d,o,a,'let-extension',**info);return self.eval(d,x[2],a,dict(env,**{b:(v,dict(info,activation=a))}))
  if t=='case_of':
   vi=self.visit(d,o);ch=x[2];base=dict(visit=vi,choice=[ch,self.choices[ch]],subject_site=site(d,x[1]),subject_prefix_before=self.n)
   self.struct(d,o,a,'analysis-enter',**base)
   try:v,p,s=self.eval(d,x[1],a,env)
   except Stop as z:
    if z.fail is None:self.struct(d,o,a,'analysis-subject-cut',**base,stop=z.s)
    raise
   access=[dict(access='subject-header',phase='AnalysisSelection',reference=v.r)]
   if v.h['kind']=='case' and v.h['choice']==ch:
    for i,(j,b) in enumerate(x[3]):
     if v.h['alternative']==j:
      name=d+'.'+o+'.b'+str(i);val=v.s[0];binding=dict(binder=name,reference=val.r,activation=a,analysis_site=site(d,o),analysis_visit=vi,branch_position=i,bound_at_prefix=self.n,subject_reference=v.r,subject_origin=p)
      access.append(dict(access='payload-reference',phase='AnalysisSelection',reference=v.r,obtained_reference=val.r))
      sel=dict(kind='branch',position=i,binding=binding,body=site(d,b))
      break
    else:b=x[4];binding=None;sel=dict(kind='else',body=site(d,b))
   else:
    b=x[4];binding=None
    sel=dict(kind='else',body=site(d,b)) if b is not None else dict(kind='Q-CaseNone',reference=self.none.r)
   self.struct(d,o,a,'analysis-select',**base,accesses=access,selection=sel,subject_header=v.h,subject_origin=p,subject_reference=v.r)
   if b is None:return self.none,dict(**site(d,o),visit=vi,activation=a,origin='Q-CaseNone'),s
   return self.eval(d,b,a,dict(env,**({binding['binder']:(val,binding)} if binding else {})))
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
  self.frames.append(frame);values=[];ready=[]
  for i,child in enumerate(children,1):
   frame.update(position=i,child=child)
   v,p,s=self.eval(d,child,a,env);values.append(v)
   frame['completed'].append(self.completed(v,p,s,i,d,child,call=bool(target)))
   if target:ready.append(self.completed(v,p,s,i,d,child,call=True,ready=True))
   if t in ('tuple','case'):frame['contribution_reads'].append(dict(access='argument-contribution',phase='OperandObtained',position=i,reference=v.r,contribution=v.contribution()))
  self.frames.pop()
  if target:
   f=self.defs[target];self.act+=1;na=self.act
   source=dict(target=target,child_sites=children,formals=[target+'.'+p for p in f['parameters']])
   bindings=[dict(binder=b,bound_by_commit=self.n+1,reference=v.r) for b,v in zip(source['formals'],values)]
   try:p=self.event(d,o,a,t,source,1,0,dict(activation=na,definition=target,bindings=bindings),q=dict(prepayment=ready))
   except Stop as z:
    if 'rules'in f and z.s.get('phase')=='WorkCheck':self.struct(d,o,a,'rule-selection',visit=self.vis[d,o],target=target,phase='WorkCheck',ready_arguments=ready,selection='unreached')
    raise
   e={b['binder']:(v,b) for b,v in zip(bindings,values)}
   if 'root'in f:b=f['root']
   else:
    rejected=[];matched=False
    for ri,r in enumerate(f['rules']):
     sub=[];access=[]
     def match(pat,v,pos,depth):
      base=dict(phase='RuleSelection',parameter_position=pos,payload_depth=depth,reference=v.r)
      if pat[0]=='var':
       arg=ready[pos-1];sub.append(dict(binder=target+'.r'+str(ri)+'.'+pat[1],reference=v.r,rule=ri,parameter_position=pos,payload_depth=depth,activation=na,bound_at_prefix=self.n,argument_reference=arg['reference'],argument_paid_event=arg['paid_event'],**({'argument_origin':arg['origin']} if 'origin'in arg else {})));return None
      access.append(dict(access='pattern-header',header=v.h,**base))
      if v.h['kind']!='case':return dict(reason='non-case',payload_depth=depth)
      ex=[pat[1],self.choices[pat[1]],pat[2]];obs=[v.h['choice'],v.h['count'],v.h['alternative']]
      if ex!=obs:return dict(reason='different-tag',payload_depth=depth,expected=ex,observed=obs)
      u=v.s[0];access.append(dict(access='pattern-payload-reference',obtained_reference=u.r,**base))
      if pat[3]:return match(pat[3][0],u,pos,depth+1)
      access.append(dict(access='empty-payload-header',phase='RuleSelection',parameter_position=pos,payload_depth=depth+1,reference=u.r,header=u.h))
      if u.h!=dict(kind='tuple',arity=0):return dict(reason='non-empty-payload',payload_depth=depth+1)
     for i,(pat,v) in enumerate(zip(r['patterns'],values),1):
      failure=match(pat,v,i,0)
      if failure:rejected.append(dict(rule=ri,failing_position=i,accesses=access,discarded_bindings=sub,failure=failure));break
     else:
      matched=True;b=r['body'];selected=dict(rule=ri,body=site(target,b),accesses=access,substitution=sub)
      def find(v,ref):
       if v.r==ref:return v
       for u in v.s:
        z=find(u,ref)
        if z:return z
      e={s['binder']:(find(values[s['parameter_position']-1],s['reference']),s) for s in sub};break
    common=dict(visit=self.vis[d,o],target=target,phase='RuleSelection',ready_arguments=ready,callee_activation=na,call_commit_ordinal=self.n,rejected=rejected)
    if matched:self.struct(d,o,a,'rule-selection',**common,selection='matched',selected=selected)
    else:
     self.struct(d,o,a,'rule-selection',**common,selection='unmatched',failure=dict(definition=target,argument_references=[v.r for v in values],held=[]));raise Stop(None,(target,values))
   v,_,_=self.eval(target,b,na,e);return v,p,p
  src=dict(operands=frame['completed']);q={}; arith=None;pair=False;primitive=None;position=None
  def formed(v):
   v.r=['formed',self.form+1];return v
  if t in ('tuple','case'):
   q=dict(arity=len(values),contribution_reads=frame['contribution_reads'])
   if t=='tuple':v=formed(tup(None,values));c=len(values)+1;w=sum(v.contribution() for v in values)+c
   else:ch=x[1];j=x[2];v=formed(case(None,ch,self.choices[ch],j,values[0]));w=values[0].contribution()+2;c=2;src.update(choice=ch,count=self.choices[ch],alternative=j)
   stage=dict(header=v.h,slots=[s.r for s in v.s],reference=v.r);pair=True
  else:
   q['operand_headers']=[dict(access='operand-header',phase='Quote',position=i,reference=v.r,contribution=v.contribution(),kind=v.h['kind'],**({'width':bits(v.n)} if v.n is not None else {'arity':len(v.s)} if t=='length' and v.h['kind']=='tuple' else {})) for i,v in enumerate(values,1)]
   h=[v.contribution() for v in values];k=[v.h['kind'] for v in values]
   if t=='length':
    if k[0]=='tuple':
     j=len(values[0].s);v=formed(number(None,j));c=bits(j);w=1+c;pair=True;stage=dict(route='tuple',result_source=dict(kind='arity',reference=v.r),arity=j,width=c,reference=v.r,accesses=[])
    else:v=self.none;w=h[0]+1;c=0;stage=dict(route='wrong-kind',result_source=dict(kind='admitted-none',reference=v.r),reference=v.r,accesses=[])
   elif t=='get':
    u,i=values;j=len(u.s)
    if k==['tuple','natural']:
     inside=i.n<j;w=2+bits(i.n) if inside else sum(h)+1;c=0;v=u.s[i.n] if inside else self.none
     position=dict(phase='PositionCheck',arity=j,tuple=u.r,index=i.r,in_range=inside,accesses=[dict(access='index-value',phase='PositionCheck',position=2,reference=i.r,value=i.n)] if j and bits(i.n)<=bits(j) else [])
     route='in-range' if inside else 'out-of-range';kind='field-slot' if inside else 'admitted-none';access=[dict(access='field-slot',phase='Stage',position=1,index=i.n,reference=u.r,obtained_reference=v.r)] if inside else []
    else:w=sum(h)+1;c=0;v=self.none;route='wrong-kind';kind='admitted-none';access=[]
    stage=dict(route=route,result_source=dict(kind=kind,reference=v.r),reference=v.r,accesses=access)
   elif k!=['natural','natural']:
    v=self.none;w=sum(h)+1;c=0;key='b8_price' if t=='compare' else 'wrong_kind_'+t+'_price';q[key]=dict(route='wrong-kind',contributions=h,alpha=sum(h),R=0,T=0,gamma=1)
    stage=dict(construction=0,reference=v.r);primitive=dict(position_check='unreached',route='wrong-kind',result_source=dict(kind='admitted-none',reference=v.r))
   else:
    left,right=values;aa,bb=h;m=max(h);p=bits(2*(aa+bb+2));T=4*p
    def digit(i,j):return dict(position=j,index=i,digit=(values[j-1].n>>i)&1,reference=values[j-1].r)
    if t=='compare':
     gamma=1 if aa!=bb else 1+2*m;w=aa+bb+3+T+gamma;c=2;pair=True
     q['b8_price']=dict(route='natural-compare',a=aa,b=bb,m=m,p=p,alpha=aa+bb,R=3,T=T,gamma=gamma)
     j=0 if left.n<right.n else 1 if left.n==right.n else 2;v=formed(case(None,'order',3,j,self.empty))
     if aa!=bb:ow=dict(method='width',widths=h,digit_reads=[])
     else:
      reads=[];diff=None
      for i in range(m-1,-1,-1):
       ds=[dict(digit(i,j),sweep='compare') for j in (1,2)];reads+=ds
       if ds[0]['digit']!=ds[1]['digit']:diff=i;break
      ow=dict(method='digits',first_difference=diff,digit_reads=reads)
     stage=dict(header=v.h,slots=[self.empty.r],reference=v.r,construction=2,payload_source=dict(kind='admitted-empty-tuple',reference=self.empty.r),order_witness=ow)
     primitive=dict(route='natural-compare',result_source=dict(kind='order-case',reference=v.r))
    else:
     R=m+1 if t=='add' else aa;w=aa+bb+R+T+2*(m+1);n=left.n+right.n if t=='add' else max(0,left.n-right.n);v=formed(number(None,n));c=bits(n)
     q['natural_'+t+'_price']=dict(left_width=aa,right_width=bb,m=m,p=p,T=T,R=R,work=w)
     reads=[digit(i,j) for i in range(m) for j in (1,2) if i<h[j-1]]
     if t=='add':S=[aa+1] if aa==bb and aa>=2 else [m,m+1];kind='set'
     else:
      S=([1] if aa<bb else list(range(1,max(1,aa-1)+1)) if aa==bb else list(range(1,aa+1)) if aa==bb+1 else [aa-1,aa]);kind='set' if aa>=bb+2 else 'interval'
     D=sorted(set(max(0,b-self.av[1]) for b in S))
     def series(s):return dict(kind=kind,members=s) if kind=='set' else dict(kind=kind,lower=min(s),upper=max(s))
     ev=dict(classification='sufficient' if max(D)==0 else 'short' if min(D)>0 else 'undetermined',minimum=min(D),exact_width=S[0] if len(S)==1 else None,exact_deficit=D[0] if len(D)==1 else None,possible_widths=series(S),deficit_image=series(D),symbolic_deficit=dict(**site(d,o),visit=self.vis[d,o]+1,C=self.av[1],operands=[v.r for v in values],profile=self.profile,price_row=t,expression='max(0,bits(left+right)-C)' if t=='add' else 'max(0,bits(max(left-right,0))-C)'))
     arith=(reads,(S,D,ev));stage=dict(natural=n,width=c,binary_digits=bin(n)[2:],reference=v.r,accesses=[dict(access='natural-payload',phase='Stage',position=j,reference=u.r) for j,u in enumerate(values,1)])
     primitive=dict(position_check='unreached',route='natural-'+t,result_source=dict(kind='constructed-sum' if t=='add' else 'constructed-difference',reference=v.r))
  p=self.event(d,o,a,t,src,w,c,stage,q=q,arith=arith,pair=pair,primitive=primitive,position=position)
  if v.r==['formed',self.form+1]:self.form+=1
  return v,p,p
 def run(self):
  if len(self.grounds)>1:raise ValueError(str(len(self.grounds))+' pre-entry faults')
  if self.grounds:self.emit(dict(kind='pre-entry',report=self.grounds[0]));return self.lines
  d=self.entry;self.act=1;b=d+'.'+self.defs[d]['parameters'][0];binding=dict(binder=b,bound_by_commit=1,reference=self.input.r)
  access=[]
  def render(v,i=None):
   base=dict(phase='Projection',observer=self.ob,reference=v.r,**({'failure_argument':i} if i else {}))
   if v.n is not None:access.append(dict(access='natural-payload',**base));return v.n
   access.append(dict(access='construction-header',**base))
   for j,u in enumerate(v.s,1):access.append(dict(access='construction-slot',position=j,obtained_reference=u.r,**base));render(u,i)
   return v.render()
  projection=dict(public_actions=[],later_readable_state={})
  try:
   self.event(d,'entry',None,'entry',dict(binder=b,handle=self.d['offered'][0],reference=self.input.r),1,0,dict(activation=1,definition=d,bindings=[binding]))
   v,_,_=self.eval(d,self.defs[d]['root'],1,{b:(self.input,binding)});projection['result']=render(v)
  except Stop as z:
   if z.fail:
    target,values=z.fail;projection['failure']=dict(held=[],payload=dict(definition=target,arguments=[render(v,i) for i,v in enumerate(values,1)]))
   else:projection['stop']={k:z.s[k] for k in ('axis','cause') if k in z.s}
  if self.ob=='linked-exact':projection['selected_debit'],projection['available']=self.sample or ([0,0],self.av)
  self.emit(dict(kind='public-projection',projection=projection,private_projection_accesses=access));return self.lines
def evaluate(raw,observer):
 try:return 0,''.join(line(r) for r in Run(parse(raw),observer).run()).encode()
 except (ValueError,KeyError,TypeError,IndexError,RecursionError,AttributeError):return 2,b''
if __name__=='__main__':
 rc,b=evaluate(sys.stdin.buffer.read(),sys.argv[1]);sys.stdout.buffer.write(b);sys.exit(rc)
