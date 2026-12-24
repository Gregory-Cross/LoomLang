"""Record witness checker; no evaluator import, no expected record or corpus hash."""
import json,sys,collections
from admission import validate,DocError
from document import decode,places
from arithmetic import bits,h,quote,ranges,widths,deficit
sys.set_int_max_str_digits(0);sys.setrecursionlimit(20000)
class Reject(Exception):pass
def same(x,y):
 if type(x)!=type(y):return False
 if isinstance(x,dict):return x.keys()==y.keys() and all(same(x[k],y[k]) for k in x)
 if isinstance(x,(list,tuple)):return len(x)==len(y) and all(same(a,b) for a,b in zip(x,y))
 return x==y
def eq(x,y,item):
 if not same(x,y):raise Reject(item)
def keys(x,names,item):eq(set(x),set(names.split()),item)
def require(x,item):
 if not x:raise Reject(item)
def parse(b):
 def obj(p):
  d={}
  for k,v in p:
   if k in d:raise Reject('1 duplicate JSON key')
   d[k]=v
  return d
 return json.loads(b,object_pairs_hook=obj,parse_float=lambda x: (_ for _ in ()).throw(Reject('1 noninteger')),parse_constant=lambda x: (_ for _ in ()).throw(Reject('1 non-JSON constant')))
def wire(x):return (json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True)+'\n').encode()
def refkey(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
Z=['canonical','natural-zero'];NONE=['builtin','none'];EMPTY=['builtin','empty-tuple']
def nk(x):return ('natural',x)
def tk(x):return ('tuple',tuple(x))
def ck(choice,count,alt,payload):return ('case',choice,count,alt,payload)
OPS=set('add sub compare mul divmod shl shr and or xor'.split())
def header(v):
 return {'kind':'natural'} if v[0]=='natural' else {'kind':'tuple','arity':len(v[1])} if v[0]=='tuple' else dict(kind='case',choice=v[1],count=v[2],alternative=v[3])
def place(d,o):return {'definition':d,'occurrence':o,'site':d+'.'+o}
def add(x,y):return [a+b for a,b in zip(x,y)]
def sub(x,y):return [a-b for a,b in zip(x,y)]
def children(n):
 op=n[0]
 if op=='prim' or op=='call':return n[2]
 if op=='tuple':return n[1]
 if op=='case':return [n[3]]
 if op=='get':return n[1:3]
 if op=='length':return [n[1]]
 return []
def render(v,V,obs,acc,failure_argument=None,r=None):
 # v is reference, recursive certified catalogue, not materializing new Loom objects
 val=V[refkey(v)]
 extra={} if failure_argument is None else {'failure_argument':failure_argument}
 if val[0]=='natural':
  acc.append(dict(access='natural-payload',observer=obs,phase='Projection',reference=v,**extra));return val[1]
 acc.append(dict(access='construction-header',observer=obs,phase='Projection',reference=v,**extra))
 slots=val[1] if val[0]=='tuple' else [val[4]]
 texts=[]
 for i,ch in enumerate(slots,1):
  acc.append(dict(access='construction-slot',observer=obs,phase='Projection',reference=v,position=i,obtained_reference=ch,**extra))
  texts.append(str(render(ch,V,obs,acc,failure_argument)))
 return '⟨'+','.join(texts)+'⟩' if val[0]=='tuple' else f'{val[1]}.{val[3]}({texts[0]})'
class Check:
 def __init__(self,d,obs,lines,resolution):
  self.d=d;self.resolution=resolution;self.obs=obs;self.lines=lines;self.i=0;self.V={refkey(Z):nk(0)}
  self.defs=d['program']['definitions'];self.entry=d['program']['entry'];self.pool=d['pool'];self.grant=[d['grant'][k] for k in ['W','C']]
  self.bal=self.grant.copy();self.cum=[0,0];self.prefix=0;self.last=[0,0];self.name=0;self.act=0
  self.pay={};self.payref={};self.bare_pay={};self.env={};self.stops=[];self.vis=collections.Counter();self.avis=collections.Counter();self.selected=None
  choices={'option':2,'order':3,'truth':2};choices.update(dict(d['declarations']));self.choices=choices
  def resolve(l):
   z=self.pool[l];v=nk(z) if type(z)==int else nk(int(z[2][::-1],2)) if z[0]=='natural' else tk([resolve(t) for t in z[1]]) if z[0]=='tuple' else ck(z[1],z[2],z[3],resolve(z[4]))
   r=Z if v==nk(0) else l;self.V[refkey(r)]=v;return r
  self.r={l:resolve(l) for l in self.pool}
  hnd=d['offered'][0];self.input=self.r[d['admissions'][hnd]]
  roots=[d['admissions'][hnd]]+d['builtin_pool']+[n[1] for de in self.defs.values() for n in de['sites'].values() if n[0]=='literal']
  live=set()
  def visit(r):
   k=refkey(r)
   if k in live:return
   live.add(k);v=self.V[k]
   for ch in v[1] if v[0]=='tuple' else [v[4]] if v[0]=='case' else []:visit(ch)
  for l in roots:visit(self.r[l])
  self.empty=next((z for z in self.r.values() if refkey(z) in live and self.V[refkey(z)]==tk([])),EMPTY)
  self.V[refkey(self.empty)]=tk([])
  self.none=next((z for z in self.r.values() if refkey(z) in live and self.V[refkey(z)]==ck('option',2,0,self.empty)),NONE)
  self.V[refkey(self.none)]=ck('option',2,0,self.empty)
  manifest={f:('all-variable-head' if any(all(p[0]=='var' for p in rule['patterns']) for rule in de['rules']) else 'coverage-unestablished') for f,de in self.defs.items() if 'rules' in de}
  self.context={**d['context'],'admitted_input':self.input,'choices':choices,'entry':self.entry,'grant':d['grant'],'meaning_manifest':{'head_coverage':manifest,'possible_effects':['unmatched-call'] if 'coverage-unestablished' in manifest.values() else []},'offered':d['offered'],'selection':d['selection']}
  if any(r==Z for r in self.r.values()):self.context['canonical_zero']=Z
  self.last_return=None;self.failure=None;self.pending={"pending_arguments":[],"pending_primitives":[],"pending_construction":[]}
 def v(self,r):return self.V[refkey(r)]
 def line(self,kind):
  require(self.i<len(self.lines),'2 missing line');x=self.lines[self.i];self.i+=1
  eq(x['kind'],kind,'2 unexpected line kind')
  for k,v in [('batch',self.d['batch']),('start',self.d['start']),('observer',self.obs)]:eq(x[k],v,'3 envelope identity')
  if kind.startswith('private-'):eq(x['start_context'],self.context,'3 start context')
  return x
 def arguments(self,vals):
  return [dict(position=i,reference=r,paid_event=self.bare_pay[refkey(p)] if 'origin' in p else p,**({'origin':p} if 'origin' in p else {})) for i,(r,p) in enumerate(vals,1)]
 def origin(self,p,r=None):
  if p is None:return
  if 'commit_ordinal' in p:
   k=p['commit_ordinal'];require(k in self.pay,'4 missing paid origin');eq(p,self.pay[k],'4 origin identity')
   if r is not None and k in self.payref:eq(r,self.payref[k],'4 origin value')
 def formed(self,r,v):
  self.name+=1;eq(r,['formed',self.name],'5 formation order');self.V[refkey(r)]=v
 def source_event(self,x,d,o,a,op,n,vals):
  eq((x['definition'],x['occurrence'],x['site'],x['activation'],x['event']),(d,o,d+'.'+o,a,op),'6 control site/activation')
  self.vis[(d,o)]+=1;eq(x['visit'],self.vis[(d,o)],'6 visit ordinal')
  src=x['source']
  # vals contain (reference,origin) returned by checked child derivations
  if op=='entry':eq(src,dict(binder=d+'.'+self.defs[d]['parameters'][0],handle=self.d['offered'][0],reference=self.input),'7 entry source')
  elif op=='literal':eq(src,dict(literal=n[1],reference=self.r[n[1]]),'7 literal source')
  elif op=='local':eq(src,self.env[(a,self.resolution[d,o])],'7 lexical binding')
  elif op=='call':eq(src,dict(child_sites=n[2],formals=[n[1]+'.'+p for p in self.defs[n[1]]['parameters']],target=n[1]),'7 call source')
  else:
   ops=[]
   for j,((r,p),child) in enumerate(zip(vals,children(n)),1):
    ops.append(dict(position=j,reference=r,site=place(d,child),**({'origin':p} if 'origin' in p else {'paid_event':p})))
    self.origin(p,r)
   expected={'operands':ops}
   if op=='case':expected.update(choice=n[1],alternative=n[2],count=self.choices[n[1]])
   eq(src,expected,'7 operand / origin')
 def event(self,d,o,a,op,n,vals):
  x=self.line('private-event');self.source_event(x,d,o,a,op,n,vals)
  fixed=set('activation attempted_debit balances_before batch committed_pair committed_prefix_after committed_prefix_before debit_attempted deficits definition event event_debit fragments held_account holds_consumed holds_reached holds_released initial kind latest_debit observer occurrence outstanding pending_arguments phase request_prefix requested settled site source start start_context terminal trail_prefix visit'.split())
  before=x['phase']=='HostStop' and not x['fragments']
  if self.pending['pending_primitives'] or before:fixed.add('pending_primitives')
  if self.pending['pending_construction']:fixed.add('pending_construction')
  if before:fixed.add('pending_loops');eq(x['pending_loops'],[],'21 pending loops')
  if op in OPS and not before:fixed.add('primitive')
  eq(set(x),fixed,'21 exact event members')
  for name,frames in self.pending.items():eq(x.get(name,[]),frames,'21 pending frame proof')
  refs=[z[0] for z in vals];v=[self.v(r) for r in refs];W,C=self.bal
  eq(x['initial'],self.grant,'8 initial');eq(x['balances_before'],self.bal,'8 balance before');eq(x['committed_prefix_before'],self.prefix,'8 prefix')
  for k in ('held_account','request_prefix','trail_prefix'):eq(x[k],[],'8 empty account')
  eq(x['outstanding'],[0,0],'8 outstanding')
  fs=x['fragments'];ph=[f['phase'] for f in fs];by={f['phase']:f for f in fs};require(len(by)==len(fs),'9 repeated phase')
  schedule=self.d['context']['schedule'];when=schedule['after'] if isinstance(schedule,dict) and schedule['selection']==[d,o,x['visit']] else None
  paid=False;requested=None;delta=None;holds=[];released=[];stop=None;resultref=None
  if when=='before-quote':eq(ph,[],'9 before quote');stop='host'
  else:
   q,w,c,typ,S,num=quote(op,v,refs,W)
   require('Quote' in by,'9 quote absent')
   f=by['Quote']
   for k,vv in q.items():eq(f.get(k),vv,'10 quote formula')
   if op in OPS|{'length','get'}:
    headers=[]
    for j,(r,z) in enumerate(zip(refs,v),1):
     hh=dict(access='operand-header',contribution=h(z),kind=z[0],phase='Quote',position=j,reference=r)
     if z[0]=='natural':hh['width']=h(z)
     if op=='length' and z[0]=='tuple':hh['arity']=len(z[1])
     headers.append(hh)
    eq(f['operand_headers'],headers,'10 operand header')
   if op in ['tuple','case']:
    eq(f['arity'],len(v),'10 tuple arity')
    eq(f['contribution_reads'],[dict(access='argument-contribution',contribution=h(z),phase='OperandObtained',position=i,reference=r) for i,(r,z) in enumerate(zip(refs,v),1)],'10 contributions')
   if op=='call':
    eq(f['prepayment'],self.arguments(vals),'10 call prepayment')
   expected_keys=set(q)|{'phase'}
   if op in OPS|{'length','get'}:expected_keys.add('operand_headers')
   if op in ['tuple','case']:expected_keys.update(['arity','contribution_reads'])
   if op=='call':expected_keys.add('prepayment')
   eq(set(f),expected_keys,'10 Quote exact members')
   req=[w,c]
   # failure axis and exact phase sequence
   phases=['Quote','PairCheck' if typ=='pair' else 'WorkCheck']
   if typ=='pair':
    eq(by['PairCheck'],dict(phase='PairCheck',work_affordable=w<=W,construction_affordable=c<=C),'11 paired check')
   else:
    check=by['WorkCheck'];eq(check['affordable'],w is not None and w<=W,'11 work check')
    k='phase affordable' + (' size_pass width_evidence' if (w is None or w>W) and S is not None else '') + (' work_certificate' if w is None else '')
    keys(check,k,'11 WorkCheck members')
    if 'size_pass' in check:eq(check['size_pass'],'unreached','11 size pass unreachable')
   if w is None or w>W:
    stop='work';delta=[None if w is None else w-W,max(0,c-C) if typ=='pair' else 0]
    if S is not None:
     D=deficit(S,C);lo,hi=widths(D);l,u=widths(S);ex=lo if lo==hi else None;ew=l if l==u else None
     e=by['WorkCheck']['width_evidence'];keys(e,'classification deficit_image exact_deficit exact_width minimum possible_widths symbolic_deficit','11 width evidence members')
     for k,z in dict(classification='sufficient' if hi==0 else 'undetermined' if lo==0 else 'short',deficit_image=D,exact_deficit=ex,exact_width=ew,minimum=lo,possible_widths=S).items():eq(e[k],z,'11 width evidence')
     expr={'add':'bits(left+right)','sub':'bits(max(left-right,0))','mul':'bits(left*right)','divmod':'3+bits(quotient)+bits(remainder)','shl':'bits(left<<right)','shr':'bits(left>>right)','and':'bits(left&right)','or':'bits(left|right)','xor':'bits(left^right)'}[op]
     row=op if op in ('add','sub') else q['e4_price']['route']
     eq(e['symbolic_deficit'],dict(**place(d,o),C=C,visit=x['visit'],expression='max(0,'+expr+'-C)',operands=refs,price_row=row,profile='a4-pair'),'11 symbolic deficit')
     if w is None:
      wc=by['WorkCheck']['work_certificate'];b=h(v[1])
      eq(wc,dict(available=W,power=b-1,width=b,row='shl.natural',symbolic_deficit=dict(**place(d,o),W=W,expression='a+b+R+T+gamma-W',operands=refs,price_row='shl.natural',profile='a4-pair',visit=x['visit'])),'11 certificate')
     req=[w,ew] if w is not None else [None,None];delta=[None if w is None else w-W,ex]
   elif typ=='pair' and c>C:stop='construction';delta=[0,c-C]
   else:
    if typ in ['sized','far']:
     phases+=['WorkHold'];holds.append([w,0])
     eq(by['WorkHold'],dict(phase='WorkHold',pair=[w,0],unreserved=[W-w,C]),'12 work hold')
     if typ=='sized':
      phases+=['SizePass'];z=by['SizePass'];keys(z,'phase construction digit_ranges'+(' widths' if op=='divmod' else ''),'12 size members');eq(z['construction'],c,'12 measured width')
      if op=='divmod':eq(z['widths'],dict(quotient=bits(num[0]),remainder=bits(num[1])),'12 division widths')
      eq(z['digit_ranges'],ranges(op,v,refs,c,False,num),'12 size ranges')
    if c>C:
     phases+=['ConstructionCheck','Release'];stop='construction';delta=[0,c-C];released=[[w,0]]
     eq(by['ConstructionCheck'],dict(phase='ConstructionCheck',affordable=False,deficit=c-C),'12 construction cut')
    else:
     phases+=['FullHold'];holds.append(req);delta=[0,0]
     full=dict(phase='FullHold',pair=req,unreserved=[W-w,C-c])
     if typ in ['sized','far']:full['replaces']=[w,0]
     eq(by['FullHold'],full,'12 full hold')
     if when=='hold':
      phases+=['HostStop','Release'];stop='host';released=[req]
      eq(by['HostStop'],dict(phase='HostStop',after='hold',cause=schedule['cause'],outstanding=req),'12 host hold stop')
     else:
      if op=='get' and v[0][0]=='tuple' and v[1][0]=='natural':
       phases+=['PositionCheck'];z=by['PositionCheck'];j=len(v[0][1]);i=v[1][1]
       acc=[dict(access='index-value',phase='PositionCheck',position=2,reference=refs[1],value=i)] if j>=1 and bits(i)<=bits(j) else []
       eq(z,dict(phase='PositionCheck',arity=j,index=refs[1],tuple=refs[0],in_range=i<j,accesses=acc),'12 get position')
      phases+=['Stage','Commit'];paid=True
      stage={k:z for k,z in by['Stage'].items() if k!='phase'};commit=by['Commit'];eq(commit['publication'],stage,'13 stage publication')
      keys(commit,'phase debit paid_event publication','13 Commit exact members');eq(commit['debit'],req,'13 commit debit')
      p={**place(d,o),'activation':1 if a is None else a,'commit_ordinal':self.prefix+1,'visit':x['visit']}
      eq(commit['paid_event'],p,'13 paid identity')
      resultref=self.publication(stage,op,n,v,refs,c,num,x)
      if when=='commit':stop='host'
   requested=req;eq(ph,phases,'9 exact phase order')
  if released:eq(by['Release'],dict(phase='Release',pair=released[0]),'12 release')
  eq(x['holds_reached'],holds,'12 holds reached');eq(x['holds_released'],released,'12 holds released');eq(x['holds_consumed'],[requested] if paid else [],'12 holds consumed')
  eq(x['requested'],requested,'10 requested');eq(x['deficits'],delta,'11 deficits')
  if op in OPS and not before:
   prim=x['primitive']
   if not paid:
    route='unreached'
    if when=='hold' and op in ['add','sub'] and all(z[0]=='natural' for z in v) and stop=='host':route='natural-'+op
    eq(prim,dict(position_check='unreached',result_source='unreached',route=route),'22 uncommitted primitive')
   else:
    wrong=any(z[0]!='natural' for z in v)
    route=('wrong-kind' if wrong else 'natural-'+op) if op in ('add','sub','compare') else q['e4_price']['route']
    kind='admitted-none' if wrong else {'add':'constructed-sum','sub':'constructed-difference','compare':'order-case','mul':'constructed-product','divmod':'formed-tuple','shl':'constructed-shift','shr':'constructed-shift','and':'constructed-bits','or':'constructed-bits','xor':'constructed-bits'}[op]
    expect=dict(result_source=dict(kind=kind,reference=resultref),route=route)
    if op!='compare' or wrong:expect['position_check']='unreached'
    eq(prim,expect,'22 committed primitive')
  eq(x['attempted_debit'],requested if paid else None,'13 attempted debit');eq(x['debit_attempted'],paid,'13 debit attempted')
  debit=requested if paid else [0,0];eq(x['event_debit'],debit,'13 event debit')
  if paid:
   self.prefix+=1;self.cum=add(self.cum,debit);self.bal=sub(self.bal,debit);self.last=debit
   self.pay[self.prefix]=p
   if resultref is not None:self.payref[self.prefix]=resultref
   if [d,o,x['visit']]==self.d['selection']:self.selected=(debit,self.bal.copy())
  eq(x['latest_debit'],self.last,'13 latest debit');eq(x['committed_pair'],self.cum,'13 cumulative debit');eq(x['committed_prefix_after'],self.prefix,'13 prefix after');eq(x['settled'],self.bal,'13 settled')
  terminal=x['terminal'];keys(terminal,('commit ' if paid else '')+('stop' if stop else ''),'14 terminal members');eq(terminal.get('commit'),p if paid else None,'13 terminal commit')
  if stop:
   s=terminal['stop'];eq({k:s[k] for k in place(d,o)},place(d,o),'14 stop identity');eq(s['visit'],x['visit'],'14 stop visit')
   if stop=='host':
    keys(s,'after cause committed_pair committed_prefix definition occurrence outstanding_at_stop phase site visit'+(' scheduled_stage' if when in ('hold','commit') else ''),'14 interrupted stop members')
    eq(s['phase'],'HostStop','14 stopped phase')
    if when in ('hold','commit'):eq(s['scheduled_stage'],'after_full_hold' if when=='hold' else 'after_commit','14 scheduled stage')
    eq(s['after'],when,'14 schedule edge');eq(s['cause'],schedule['cause'],'14 schedule cause')
    eq(s['committed_pair'],self.cum,'14 stop cumulative');eq(s['committed_prefix'],self.prefix,'14 stop prefix')
    eq(s['outstanding_at_stop'],requested if when=='hold' else [0,0],'14 stop hold')
   else:
    keys(s,'axis definition limiting_scope occurrence phase site visit','14 refused stop members');eq(s['limiting_scope'],'serial-root','14 limiting scope')
    eq(s['axis'],stop,'14 stop axis');eq(s['phase'],ph[-2] if ph[-1]=='Release' else ph[-1],'14 stop phase')
   eq(x['phase'],'Commit' if paid else ('HostStop' if stop=='host' else s['phase']),'14 event phase')
   self.stops.append(s)
  else:eq(x['phase'],'Commit','14 event phase');require('stop' not in terminal,'14 spurious stop')
  return resultref,p if paid else None,x
 def publication(self,z,op,n,v,refs,c,num,x):
  if op in ['entry','call']:
   keys(z,'activation bindings definition','15 call Stage members')
   self.act+=1;eq(z['activation'],self.act,'15 activation');target=self.entry if op=='entry' else n[1]
   eq(z['definition'],target,'15 call target')
   args=[self.input] if op=='entry' else refs
   bindings=[dict(binder=target+'.'+p,bound_by_commit=self.prefix+1,reference=r) for p,r in zip(self.defs[target]['parameters'],args)]
   eq(z['bindings'],bindings,'15 call bindings')
   for j,b in enumerate(bindings):self.env[(self.act,('parameter',target,j))]=b
   return None
  r=z['reference']
  if op in ('literal','local'):keys(z,'reference','15 read Stage');eq(r,x['source']['reference'],'15 read result')
  elif op=='tuple' or op=='case':
   keys(z,'header reference slots','15 formation Stage');val=tk(refs) if op=='tuple' else ck(n[1],self.choices[n[1]],n[2],refs[0])
   eq(z['header'],header(val),'15 formation header');eq(z['slots'],refs,'15 formation slots');self.formed(r,val)
  elif op=='length':
   if v[0][0]=='tuple':
    keys(z,'accesses arity reference result_source route width','15 length Stage')
    eq(z,dict(accesses=[],arity=num,reference=r,result_source=dict(kind='arity',reference=r),route='tuple',width=bits(num)),'15 length');self.formed(r,nk(num))
   else:eq(z,dict(accesses=[],reference=self.none,result_source=dict(kind='admitted-none',reference=self.none),route='wrong-kind'),'15 wrong kind')
  elif op=='get':
   kind=v[0][0]=='tuple' and v[1][0]=='natural';inside=kind and v[1][1]<len(v[0][1])
   result=v[0][1][v[1][1]] if inside else self.none
   acc=[dict(access='field-slot',index=v[1][1],obtained_reference=result,phase='Stage',position=1,reference=refs[0])] if inside else []
   eq(z,dict(reference=result,accesses=acc,result_source=dict(kind='field-slot' if inside else 'admitted-none',reference=result),route='in-range' if inside else 'out-of-range' if kind else 'wrong-kind'),'15 get result and access')
  elif any(t[0]!='natural' for t in v):eq(z,dict(construction=0,reference=self.none),'15 primitive wrong kind')
  elif op=='divmod':
   if v[1][1]==0:
    keys(z,'construction header reference slot_origins slots','16 zero Stage');eq(z['slots'],[Z,refs[0]],'16 zero divisor slots');eq(z['construction'],3,'16 zero divisor c');eq(z['slot_origins'],[dict(reference=Z,source='descriptor-canonical-zero'),dict(reference=refs[0],source='obtained-dividend')],'16 zero divisor origins');self.formed(r,tk(z['slots']))
   else:
    keys(z,'construction digit_ranges header natural_stages reference slots widths','16 division Stage');ns=z['natural_stages'];require(len(ns)==2,'16 two natural stages')
    q,s=[t['natural'] for t in ns];require(type(q)==int and type(s)==int and q>=0 and 0<=s<v[1][1] and v[1][1]*q+s==v[0][1],'16 division equation')
    for item,role in zip(ns,['quotient','remainder']):
     keys(item,'binary_digits natural reference role width','16 natural stage');eq(item['role'],role,'16 formation role');self.natural(item);self.formed(item['reference'],nk(item['natural']))
    eq(z['slots'],[t['reference'] for t in ns],'16 slots');eq(z['widths'],dict(quotient=bits(q),remainder=bits(s)),'16 widths');eq(z['construction'],c,'16 c')
    eq(z['digit_ranges'],ranges(op,v,refs,c,True,(q,s)),'16 digit ranges');self.formed(r,tk(z['slots']))
   eq(z['header'],dict(kind='tuple',arity=2),'16 div header')
  elif op=='compare':
   keys(z,'construction header order_witness payload_source reference slots','16 compare Stage');val=ck('order',3,num,self.empty);eq(z['header'],header(val),'16 compare order');eq(z['slots'],[self.empty],'16 compare slots')
   eq(z['construction'],2,'16 compare construction');eq(z['payload_source'],dict(kind='admitted-empty-tuple',reference=self.empty),'16 compare payload')
   a,b=map(h,v);xv,yv=[vv[1] for vv in v]
   ww=dict(method='width',widths=[a,b],digit_ranges=[]) if a!=b else dict(method='digits',first_difference=bits(xv^yv)-1 if xv!=yv else None,digit_ranges=ranges('compare',v,refs,c,True,num))
   eq(z['order_witness'],ww,'16 compare witness');self.formed(r,val)
  else:
   keys(z,'binary_digits digit_ranges natural reference width','16 natural Stage');self.natural(z);got=z['natural']
   if op=='shl':
    _,a,b=num
    require(got==0 if a==0 else bits(got)==bits(a)+b and got>>b==a and (got & ((1<<b)-1))==0,'16 shift equation')
   else:eq(got,num,'16 arithmetic equation')
   eq(z['digit_ranges'],ranges(op,v,refs,c,True,num),'16 digit ranges')
   eq(bits(got),c,'16 construction');self.formed(r,nk(got))
  return r
 def natural(self,z):
  n=z['natural'];require(type(n)==int and n>=0,'16 natural');eq(z['width'],bits(n),'16 natural width');eq(z['binary_digits'],format(n,'b'),'16 natural bits')
 def structure_members(self,z,extra):
  keys(z,'activation available batch committed_prefix definition kind observer occurrence site start start_context transition '+extra,'17 structure exact members')
 def structure(self,d,o,a,transition):
  x=self.line('private-structure')
  eq((x['definition'],x['occurrence'],x['site'],x['activation'],x['transition']),(d,o,d+'.'+o,a,transition),'17 structure locus/order')
  eq(x['available'],self.bal,'17 structure balance');eq(x['committed_prefix'],self.prefix,'17 structure prefix')
  return x
 def evaluate(self,d,o,a):
  n=self.defs[d]['sites'][o];op=n[1] if n[0]=='prim' else n[0]
  if op=='let':
   r,p=self.evaluate(d,n[1],a)
   if self.stops or self.failure:return r,p
   z=self.structure(d,o,a,'let-extension')
   expected=dict(activation=a,binder=d+'.'+o,bound_at_prefix=self.prefix,let_site=place(d,o),reference=r)
   expected['initializer_origin' if 'origin' in p else 'initializer_paid_event']=p
   self.structure_members(z,' '.join(k for k in expected if k!='activation'))
   for k,v in expected.items():eq(z.get(k),v,'17 let binding')
   self.env[(a,('let',d,o))]=expected
   return self.evaluate(d,n[2],a)
  if op=='case_of':
   z=self.structure(d,o,a,'analysis-enter');self.avis[(d,o)]+=1;vis=self.avis[(d,o)]
   eq(z['visit'],vis,'17 analysis visit');eq(z['choice'],[n[2],self.choices[n[2]]],'17 analysis choice')
   before=self.prefix;eq(z['subject_prefix_before'],before,'17 subject prefix')
   self.structure_members(z,'choice subject_prefix_before subject_site visit');eq(z['subject_site'],place(d,n[1]),'17 subject site')
   shared={k:z[k] for k in ('choice','subject_prefix_before','subject_site','visit')}
   r,p=self.evaluate(d,n[1],a)
   if self.stops:
    cut=self.structure(d,o,a,'analysis-subject-cut');self.structure_members(cut,'choice stop subject_prefix_before subject_site visit');eq(cut['stop'],self.stops[-1],'17 subject cut');eq({k:cut[k] for k in shared},shared,'17 cut identity');return r,p
   if self.failure:return r,p
   z=self.structure(d,o,a,'analysis-select');eq(z['visit'],vis,'17 select visit');eq(z['subject_reference'],r,'17 subject ref');eq(z['subject_origin'],p,'17 subject origin')
   self.structure_members(z,'accesses choice selection subject_header subject_origin subject_prefix_before subject_reference subject_site visit');eq({k:z[k] for k in shared},shared,'17 select identity')
   val=self.v(r);eq(z['subject_header'],header(val),'17 subject header')
   sel=z['selection'];branch=next(((j,b) for j,(tag,b) in enumerate(n[3]) if val[0]=='case' and val[1]==n[2] and val[3]==tag),None)
   acc=[dict(access='subject-header',phase='AnalysisSelection',reference=r)]
   if branch is not None:acc.append(dict(access='payload-reference',obtained_reference=val[4],phase='AnalysisSelection',reference=r))
   eq(z['accesses'],acc,'17 analysis accesses')
   if val[0]!='case' or val[1]!=n[2]:
    eq(sel,dict(kind='Q-CaseNone',reference=self.none),'17 wrong subject')
    origin={**place(d,o),'activation':a,'origin':'Q-CaseNone','visit':vis}
    self.bare_pay[refkey(origin)]=self.bare_pay[refkey(p)] if 'origin' in p else p
    return self.none,origin
   if branch is not None:
    keys(sel,'binding body kind position','17 branch members');j,b=branch;eq(sel['kind'],'branch','17 branch kind');eq(sel['position'],j,'17 branch number');eq(sel['body'],place(d,b),'17 branch body')
    binder=d+'.'+o+'.b'+str(j);expected=dict(activation=a,analysis_site=place(d,o),analysis_visit=vis,binder=binder,bound_at_prefix=self.prefix,branch_position=j,reference=val[4],subject_origin=p,subject_reference=r)
    eq(sel['binding'],expected,'17 branch binding');self.env[(a,('arm',d,o,j))]=expected
   else:
    b=n[4];eq(sel,dict(kind='else',body=place(d,b)),'17 else body')
   return self.evaluate(d,b,a)
  vals=[]
  for j,ch in enumerate(children(n),1):
   family='pending_arguments' if op=='call' else 'pending_construction' if op in ('tuple','case') else 'pending_primitives'
   completed=[]
   for k,((r,p),prev) in enumerate(zip(vals,children(n)),1):
    payload=dict(position=k,reference=r,**({'origin':p} if 'origin' in p else {'paid_event':p}))
    if op!='call':payload['site']=place(d,prev)
    completed.append(payload)
   frame={**place(d,o),'activation':a,'child':ch,'completed':completed,'position':j}
   if op=='call':frame['target']=n[1]
   else:frame['event']=op
   if family=='pending_construction':frame['contribution_reads']=[dict(access='argument-contribution',contribution=h(self.v(r)),phase='OperandObtained',position=i,reference=r) for i,(r,p) in enumerate(vals,1)]
   self.pending[family].append(frame)
   z=self.evaluate(d,ch,a);self.pending[family].pop();vals.append(z)
   if self.stops or self.failure:return z
  r,p,x=self.event(d,o,a,op,n,vals)
  if op!='call':return r,p
  target=n[1];de=self.defs[target];act=self.act
  if 'rules' in de and (not self.stops or (p is None and self.stops[-1].get('axis')=='work')):
   z=self.structure(d,o,a,'rule-selection');eq(z['target'],target,'18 rule target');eq(z['visit'],x['visit'],'18 rule visit')
   args=self.arguments(vals)
   eq(z['ready_arguments'],args,'18 ready arguments')
   if p is None:
    self.structure_members(z,'phase ready_arguments selection target visit');eq(z['phase'],'WorkCheck','18 refused phase')
    eq(z['selection'],'unreached','18 refused call');return None,None
   eq(z['phase'],'RuleSelection','18 paid selection phase');eq(z['call_commit_ordinal'],p['commit_ordinal'],'18 call ordinal')
   eq(z['callee_activation'],act,'18 callee activation')
   def match(pattern,ref,bindings,accesses,j,i,depth=0):
    val=self.v(ref);arg=args[i-1]
    if pattern[0]=='var':
     binding=dict(activation=act,argument_paid_event=arg['paid_event'],argument_reference=arg['reference'],binder=target+'.r'+str(j)+'.'+pattern[1],bound_at_prefix=self.prefix,parameter_position=i,payload_depth=depth,reference=ref,rule=j)
     if 'origin' in arg:binding['argument_origin']=arg['origin']
     bindings.append(binding);return None
    common=dict(parameter_position=i,payload_depth=depth,phase='RuleSelection',reference=ref)
    accesses.append(dict(access='pattern-header',header=header(val),**common))
    if val[0]!='case':return dict(payload_depth=depth,reason='non-case')
    expected=[pattern[1],self.choices[pattern[1]],pattern[2]];observed=list(val[1:4])
    if observed!=expected:return dict(payload_depth=depth,reason='different-tag',expected=expected,observed=observed)
    child=val[4];accesses.append(dict(access='pattern-payload-reference',obtained_reference=child,**common))
    if pattern[3]:return match(pattern[3][0],child,bindings,accesses,j,i,depth+1)
    accesses.append(dict(access='empty-payload-header',header=header(self.v(child)),parameter_position=i,payload_depth=depth+1,phase='RuleSelection',reference=child))
    return None if self.v(child)==tk([]) else dict(payload_depth=depth+1,reason='non-empty-payload')
   winner=None;rejected=[]
   for j,rule in enumerate(de['rules']):
    binds=[];access=[]
    for i,(pat,arg) in enumerate(zip(rule['patterns'],vals),1):
     failure=match(pat,arg[0],binds,access,j,i)
     if failure is not None:
      rejected.append(dict(accesses=access,discarded_bindings=binds,failing_position=i,failure=failure,rule=j));break
    else:winner=(j,rule,binds,access);break
   eq(z['rejected'],rejected,'18 rejected witnesses')
   common='call_commit_ordinal callee_activation phase ready_arguments rejected selection target visit'
   if winner is None:
    self.structure_members(z,common+' failure');eq(z['selection'],'unmatched','18 unmatched')
    eq(z['failure'],dict(argument_references=[v[0] for v in vals],definition=target,held=[]),'18 unmatched failure')
    self.failure=(target,[v[0] for v in vals]);return None,None
   j,rule,binds,access=winner;self.structure_members(z,common+' selected');eq(z['selection'],'matched','18 matched')
   eq(z['selected'],dict(rule=j,body=place(target,rule['body']),substitution=binds,accesses=access),'18 winning witness')
   for b in binds:self.env[(act,('rule',target,j,b['binder'].split('.')[-1]))]=b
   body=rule['body']
  else:body=de.get('root')
  if self.stops:return r,p
  result,_=self.evaluate(target,body,act)
  if p is not None and result is not None:self.payref[p['commit_ordinal']]=result
  return result,p
 def run(self):
  _,p,x=self.event(self.entry,'entry',None,'entry',None,[])
  ref=None
  if not self.stops:ref,_=self.evaluate(self.entry,self.defs[self.entry]['root'],1)
  x=self.line('public-projection');keys(x,'batch kind observer private_projection_accesses projection start','19 projection members');proj=x['projection'];acc=[]
  if self.stops:
   s=self.stops[-1];expected={'stop':{'axis':s['axis']} if 'axis' in s else {'cause':s['cause']}}
  elif self.failure:
   target,rs=self.failure;expected={'failure':{'held':[],'payload':{'definition':target,'arguments':[render(r,self.V,self.obs,acc,i) for i,r in enumerate(rs,1)]}}}
  else:
   expected={'result':render(ref,self.V,self.obs,acc)}
  expected.update(later_readable_state={},public_actions=[])
  if self.obs=='linked-exact':
   paid,avail=self.selected or ([0,0],self.bal)
   expected.update(selected_debit=paid,available=avail)
  eq(proj,expected,'19 projection');eq(x['private_projection_accesses'],acc,'19 projection accesses');eq(self.i,len(self.lines),'2 extra lines')
def classify_start(start,observer):
 # This is admission alone: never sees a record. Structured reason separate from record verdict.
 try:
  if observer not in ('ordinary','linked-exact'):return 'INVALID','observer',None,None
  d=decode(start);resolution=places(d);grounds=validate(d,observer)
  if not grounds and d['context']['descriptors']['profile']!='a4-pair':return 'UNVERIFIED','E3 entered-record profile not implemented',None,None
  status='ADMITTED' if not grounds else 'PRE_ENTRY_ONE' if len(grounds)==1 else 'PRE_ENTRY_MULTIPLE'
  return status,grounds,d,resolution
 except DocError as e:return 'DOCUMENT_REFUSED',str(e) or 'document/catalogue/B14',None,None
 except (ValueError,KeyError,TypeError,IndexError,RecursionError,MemoryError) as e:return 'UNVERIFIED',type(e).__name__,None,None
def read(start,record,observer):
 checker=None
 try:
  lines=[]
  kind,grounds,d,resolution=classify_start(start,observer)
  if kind=='UNVERIFIED':return 'UNVERIFIED',0,'START '+str(grounds)
  if kind in ('DOCUMENT_REFUSED','INVALID'):
   return ('YES',0,'START_REFUSED '+str(grounds)) if kind=='DOCUMENT_REFUSED' and not record else ('NO',1,'START_REFUSED '+str(grounds))
  for l in record.split(b'\n')[:-1]:
   x=parse(l);eq(wire(x),l+b'\n','1 canonical record');lines.append(x)
  require(not record or record.endswith(b'\n'),'1 truncated final line')
  if kind=='PRE_ENTRY_MULTIPLE':
   eq(lines,[],'20 multiple grounds');return 'YES',0,'START_MULTIPLE_GROUNDS'
  if kind=='PRE_ENTRY_ONE':
   eq(lines,[dict(batch=d['batch'],start=d['start'],observer=observer,kind='pre-entry',report=grounds[0])],'20 sole ground report');return 'YES',1,'START_ONE_GROUND'
  require(lines,'20 missing admitted record')
  require(lines[0]['kind']!='pre-entry','20 spurious report')
  checker=Check(d,observer,lines,resolution);checker.run();return 'YES',checker.i,''
 except (Reject,ValueError,KeyError,IndexError,TypeError,RecursionError) as e:return 'NO',(checker.i if checker else len(locals().get('lines',[]))+1),str(e)
if __name__=='__main__':
 if len(sys.argv)!=4:raise SystemExit('usage: reader.py START RECORD OBSERVER')
 start=open(sys.argv[1],'rb').read()
 print('start:',classify_start(start,sys.argv[3])[0])
 print('record:',read(start,open(sys.argv[2],'rb').read(),sys.argv[3]))
