#!/usr/bin/env python3
"""R2 finite desk interpretation of seven pinned B8 documents; no runtime imports."""
from dataclasses import dataclass
from collections import Counter, defaultdict
from pathlib import Path
import hashlib, itertools, json, re, sys

def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d: raise ValueError("duplicate JSON key: "+k)
  d[k]=v
 return d

def read_json(s): return json.loads(s,object_pairs_hook=unique)
def snip(t): return read_json(t.removeprefix('`').removesuffix('`'))
def insert(d,k,v):
 if k in d: raise ValueError("duplicate table key: "+k)
 d[k]=v
def bits(n): return max(1,n.bit_length())
def graph_children(s):
 k=s[0]
 return {"local":lambda:[],"literal":lambda:[],"prim":lambda:s[2],"tuple":lambda:s[1],"case":lambda:[s[3]],
 "let":lambda:s[1:],"case_of":lambda:[s[1]]+[x[1] for x in s[3]]+([s[4]] if s[4] else [])}[k]()
def validate_program(sites,root,pool,choices):
 seen=set()
 def walk(s,env):
  if s in seen: raise ValueError("non-tree or duplicate occurrence")
  seen.add(s)
  a=sites[s];k=a[0]
  if k=='local': assert a[1] in env
  if k=='literal': assert a[1] in pool
  if k=='prim': assert a[1] in {'divmod','compare'} and len(a[2])==2
  if k=='case': assert type(a[2]) is int and 0<=a[2]<choices[a[1]]
  if k=='let':
   walk(a[1],env);walk(a[2],env|{'d0.'+s});return
  if k=='case_of':
   assert len(a)==5 and len({x[0] for x in a[3]})==len(a[3])
   walk(a[1],env)
   for i,(ord_,body) in enumerate(a[3]):
    assert type(ord_) is int and 0<=ord_<choices[a[2]]
    walk(body,env|{f'd0.{s}.b{i}'})
   if a[4] is not None: walk(a[4],env)
   return
  for child in graph_children(a):walk(child,env)
 walk(root,{'d0.p0'})
 assert seen==set(sites)
 return len(seen)

@dataclass(frozen=True)
class PoolValue:
 k:str
 val:object
 id:str
 producer:str
 width:int
 def rep(self):return {'reference':self.id,'producer':self.producer,'kind':self.k,'width':self.width}
 def public(self):
  if self.k=='natural':return {'kind':self.k,'value':str(self.val)}
  if self.k=='tuple':return {'kind':self.k,'fields':[x.public() for x in self.val]}
  if self.k=='none':return {'kind':'case','choice':'option','ordinal':0,'payload':{'kind':'tuple','fields':[]}}
  return {'kind':'case','choice':self.val[0],'ordinal':self.val[1],'payload':self.val[2].public()}
def parse(path):
 pool={};maps={};progs={};rows={}; choices=None
 for i,l in enumerate(path.read_text().splitlines(),1):
  if l.startswith("Built-in choice descriptors "):choices=snip(l.split('`')[1])
  if not l.startswith('|'):continue
  a=[s.strip() for s in l.strip('|').split('|')];k=a[0]
  if re.fullmatch(r'v[0-9]+',k):
   assert a[1]=='natural'
   n,w=map(int,a[2:4]); assert n>=0 and bits(n)==w
   insert(pool,k,PoolValue('natural',n,k,'pool:'+k,w))
  if k in ('u0','u1'):
   v=snip(a[1]); assert v==({'kind':'tuple','fields':[]} if k=='u0' else {'kind':'case','choice':'option','ordinal':0,'payload':'u0'})
   if k=='u1': assert 'u0' in pool
   insert(pool,k,PoolValue('tuple' if k=='u0' else 'none',(),k,'pool:'+k,1))
  if re.fullmatch(r'A\d\d',k):
   v=snip(a[1]); assert isinstance(v,dict) and all(x in pool for x in v.values())
   insert(maps,k,v)
  if re.fullmatch(r'P\d\d',k):
   assert a[1:6]==['`[]`','d0','d0','p0',a[5]]
   v=snip(a[6]); c=validate_program(v,a[5],pool,choices)
   insert(progs,k,{'root':a[5],'sites':v,'nodes':c,'line':i})
  if re.fullmatch(r'G\d\d',k):
   g=snip(a[4]); stop=None if a[5]=='—' else snip(a[5])
   assert set(g)<=set('WC') and all(type(n) is int and n>=0 for n in g.values())
   assert a[1] in progs and a[3] in maps and a[2].split()==['h0']
   if stop is not None:
    assert set(stop)=={'kind','cause','site','definition','visit','stage'}
    assert stop['kind']=='host_stop' and stop['definition']=='d0' and stop['site'] in progs[a[1]]['sites']
    assert progs[a[1]]['sites'][stop['site']][0]=='prim' and type(stop['visit']) is int and stop['visit']>0 and stop['stage'] in ('after_full_hold','after_commit')
   insert(rows,k,{'key':k,'program':a[1],'map':a[3],'offers':a[2].split(),'grant':g,'schedule':stop,'selection':['d0','n0',1],'line':i})
 assert choices=={'order':3,'truth':2,'option':2}
 assert list(progs)==[f'P{i:02}' for i in range(1,14)] and list(rows)==[f'G{i:02}' for i in range(1,52)]
 assert set(maps)=={f'A{i:02}' for i in range(1,9)} and len(pool)==11
 return pool,maps,progs,rows

RUN_STATS={'purchases':0,'max_reaches':0}
class Terminal(Exception):pass
class ReachedSelection(Exception):pass

def digits_relation(x,y,widths):
 if widths[0]!=widths[1]:
  return (-1 if widths[0]<widths[1] else 1),{'method':'width','widths':widths}
 if x.id==y.id:return 0,{'method':'qualified identity','left':x.id,'right':y.id}
 for i in reversed(range(widths[0])):
  p,q=(x.val>>i)&1,(y.val>>i)&1
  if p!=q:return (-1 if p<q else 1),{'method':'digit','first_different_position':i,'digits':[p,q],'higher_positions_equal':widths[0]-1-i}
 return 0,{'method':'digit','complete_equal_positions':widths[0]}

def long_div(n,d):
 q=r=0
 for i in reversed(range(bits(n))):
  r=2*r+((n>>i)&1)
  if r>=d:r-=d;q|=1<<i
 assert n==q*d+r and 0<=r<d
 return q,r

def run(model,row,observer,mut=None,threshold_probe=False,focus=None):
 """Finite interpreter for the published trees. focus=(layer,site,visit) gates
 the one selected altered rule; logging a fault is not itself a distinction."""
 RUN_STATS['purchases']+=1
 pool,maps,progs,_=model
 pro=progs[row['program']]
 grant=dict(row['grant'])
 missing=[a for a in 'WC' if a not in grant]
 unresolved=[h for h in row['offers'] if h not in maps[row['map']]]
 sel=row['selection']
 ss=pro['sites'].get(sel[1])
 faults=[]
 def change(name,layer,site='',visit=0):
  key=(layer,site,visit)
  if name==mut and (focus is None or focus==key):
   if key not in faults:faults.append(key)
   return True
  return False
 def pre(name):return change(name,'pre')
 def evmut(name,s,v):return change(name,'event',s,v)
 def sam(name):return change(name,'sample',sel[1],sel[2])
 resolved_handle=not unresolved
 if not missing and 0 in grant.values() and pre('ZERO_IS_ABSENT'):
  missing=[a for a,n in grant.items() if n==0]
 if missing and pre('MISSING_WORK_IS_ZERO'):
  for a in missing:grant[a]=0
  missing=[]
 if unresolved and pre('UNRESOLVED_AS_ZERO'):unresolved=[]
 defects=[]
 if observer=='linked-exact':
  if sel[0]!='d0' or ss is None:defects.append(('configuration','unknown occurrence'))
  elif sel[2]==0:defects.append(('configuration','visit zero'))
  elif ss[0] in ('let','case_of'):defects.append(('admission','structural selection'))
 issues=[('configuration','missing grant '+a) for a in missing]+[('admission','unresolved handle '+h) for h in unresolved]+defects
 if issues:
  result={'report':{'subject':row['program'],'alternatives':[{'kind':a,'cause':b} for a,b in issues],**({'offered_selection':sel} if defects else {})},
          'reached':[],'attempts':[],'commits':[],'flow':[],'faults':faults}
  if pre('PROJECT_PREENTRY'):result['projection']={'stop':{'kind':'allowance','cause':'work'},'actions':[],'later_readable_state':[]}
  return result
 assert len(row['offers'])==1
 origin=pool[maps[row['map']][row['offers'][0]]] if resolved_handle else pool['v0']
 rem=[grant['W'],grant['C']]
 vis=Counter()
 reached=[];attempts=[];commits=[];flow=[]
 schedule=row['schedule'];sample=None;sample_at=None
 refused=None; entry='[entry]'
 suppressed_commits=set()
 committed_result_omissions=set()
 rollback=[0,0]
 selected_paid_stop=False
 def hit(s,k):
  vis[s]+=1
  if len(reached)>=64:raise ValueError('CAPPED occurrence count')
  reached.append([s,vis[s],k,list(rem)])
  RUN_STATS['max_reaches']=max(RUN_STATS['max_reaches'],len(reached))
  return vis[s]
 def stop(a,kind,cause,stage):
  nonlocal refused
  refused={'kind':kind,'cause':cause}
  a['terminal']={'kind':kind,'cause':cause,'at':stage}
  raise Terminal()
 def new(s,k,v,suffix=''):
  return PoolValue(k,v,f'built:{s}:{vis[s]}{suffix}',f'{s}:{vis[s]}',bits(v) if k=='natural' else 1)
 def source(ref):
  if ref.producer.startswith('pool:'):return {'kind':'admitted_pool','site':None,'reference':ref.rep()}
  if ref.producer.startswith('descriptor:'):return {'kind':'descriptor','site':None,'reference':ref.rep()}
  site,visit=ref.producer.split(':')
  return {'kind':'paid_occurrence','site':['d0',site,int(visit)],'reference':ref.rep()}
 def phase(a,n):a['phases'].append(n)
 def attempt(s,v,arm,args,widths,w,c,make,ct=None,meta=None,price=None,read_witness=None):
  nonlocal sample,sample_at,selected_paid_stop
  selhere=sel==['d0',s,v]
  before=list(rem)
  f=lambda n:evmut(n,s,v)
  if arm in ('entry','literal','local','wrong') and f('UNEARNED_SELECTION_C'):
   c+=1
  a={'definition':'d0','activation':'entry:d0:1','site':s,'visit':v,'row':arm,
     'args':[x.rep() for x in args],'widths':widths,
     'prefix_paid_before':[grant['W']-rem[0],grant['C']-rem[1]],'before':before,'work':w,
     'phases':['Quote'],'debit':[0,0],'after':before,'holds':[],
     'reads':['validated metadata only at Quote']}
  if s in pro['sites'] and pro['sites'][s][0]=='prim':a['ordered_operand_sites']=pro['sites'][s][2]
  if len(args)==2 and f('DROP_RIGHT_PRODUCER'):a['args'][1].pop('producer')
  if commits and f('PREFIX_FORGET_ENTRY'):a['prefix_paid_before'][0]-=commits[0]['debit'][0]
  if meta:a['dispatch']=meta
  if price:a['price_components']=price
  attempts.append(a)
  if arm in ('funded','short','cmp_equal','cmp_different','zero') and f('QUOTE_PAYLOAD'):
   a['reads'].append({'at':'Quote','operand':args[-1].id,'digit_0':args[-1].val&1})
  if arm=='wrong' and meta.get('primitive')=='divmod' and f('WRONG_KIND_CLASSIFIES'):
   a['reads'].append({'at':'Quote','wrong_domain_classification':args[-1].id=='v0'})
  if arm=='wrong' and meta.get('primitive')=='compare' and f('WRONG_COMPARE_SCANS'):
   a['reads'].append({'at':'Quote','inadmissible_digit_request':next(x.id for x in args if x.k!='natural')})
  if c is not None:a['quoted_construction']=c
  if threshold_probe and selhere:
   raise ReachedSelection((sum(x['debit'][0] for x in commits),sum(x['debit'][1] for x in commits),w,
                           c if c is not None else 3+sum(bits(z) for z in ct())))
  # One compound PairCheck in the inherited record. Comparing C first is
  # a deliberately inert-on-that-record fault; no extra order token is logged.
  if arm in ('short','zero','cmp_equal','cmp_different','tuple_form','case_form') and f('REVERSE_PAIR_TESTS_ONLY'):
   early_cd=max(0,c-rem[1])
   wd=max(0,w-rem[0])
  else:
   early_cd=None
   wd=max(0,w-rem[0])
  match=schedule is not None and schedule['site']==s and schedule['visit']==v
  if match and (wd or (c is not None and c>rem[1])) and f('INTERVENE_BEFORE_ALLOWANCE'):
   phase(a,'HostStop')
   stop(a,'physical',schedule['cause'],'quote_override')
  if arm=='funded':
   phase(a,'WorkCheck')
   if wd:
    lo,hi=meta['size_enclosure']
    if meta.get('identity_equal') is False and widths[1]==1 and f('DEMAND_GENERIC_AT_ONE'):lo,hi=5,meta['bound']['R']
    if widths[1]>=2 and f('DEMAND_LOWER_SIX'):lo=6
    if widths[1]>=2 and f('DEMAND_UPPER_PLUS_ONE'):hi+=1
    image=[max(0,lo-rem[1]),max(0,hi-rem[1])]
    if rem[1]>0 and f('UNCLIPPED_IMAGE'):image=[lo-rem[1],hi-rem[1]]
    sign='sufficient' if image[1]==0 else 'short' if image[0]>0 else 'undetermined'
    if sign=='undetermined' and f('FALSE_SUFFICIENT_SIGN'):sign='sufficient'
    if sign=='short' and f('FALSE_SHORT_SIGN'):sign='undetermined'
    if sign=='sufficient' and f('FALSE_ZERO_SIGN'):sign='undetermined'
    a['cheap_size_evidence']={'demand':[lo,hi],'certified_result_lower_bound':lo}
    if f('OMIT_CERTIFIED_LOWER'):del a['cheap_size_evidence']['certified_result_lower_bound']
    a['deficits']={'W':wd,'construction_enclosure':image,'sign':sign}
    if image[0]==image[1]:a['deficits']['C']=image[0]
    omit=(f('NO_SYMBOLIC_BIND') or (image[0]==image[1] and f('DROP_EXACT_BIND')) or (lo==hi and f('DROP_EXACT_DEMAND_BIND')))
    if not omit:
     sym={'descriptor':'K0/T0','row':'funded','definition':'d0','site':s,'visit':v,'effective_construction':rem[1],
          'ordered_identities':[x.id for x in args],'equation':'max(0,3+bits(q)+bits(r)-C); n=dq+r, 0<=r<d'}
     for name,key in [('DROP_SYM_DESCRIPTOR','descriptor'),('DROP_SYM_ROW','row'),('DROP_SYM_SITE','site'),
       ('DROP_SYM_VISIT','visit'),('DROP_SYM_BALANCE','effective_construction'),('DROP_SYM_EQUATION','equation')]:
      if f(name):del sym[key]
     if f('SWAP_SYM_ROLES'):sym['ordered_identities'].reverse()
     a['symbolic_deficit']=sym
    if image[0]!=image[1] and f('NO_INTERVAL'):a['deficits'].pop('construction_enclosure')
    if image[0]!=image[1] and f('COERCE_INTERVAL'):a['deficits']['C']=image[1]
    if f('SIZE_ON_UNPAID'):
     # Only the unauthorized read/size fragment; all normative cheap
     # evidence, deficit bounds, reservations and terminal fields stay put.
     nn,dn=ct()
     phase(a,'SizePass')
     a['reads'].append('altered: read-only size without any work hold')
     a['altered_size_only']=[bits(nn),bits(dn)]
    if f('HOLD_ON_REFUSAL'):
     phase(a,'WorkHold');a['holds'].append([w,0])
    if f('REFUSE_STAGE'):
     phase(a,'Stage');a['staged']='altered: inadmissible on refusal'
    stop(a,'allowance','work','WorkCheck')
   phase(a,'WorkHold');a['holds'].append([w,0])
   if rem[1]==0 and f('NO_SIZE_AT_ZERO'):
    a['deficits']={'W':0,'C':meta['size_enclosure'][0]};phase(a,'ConstructionCheck');phase(a,'Release')
    a['released']=[w,0]
    stop(a,'allowance','construction','ConstructionCheck')
   phase(a,'SizePass');a['reads'].append('size: bounded operand digits under work hold')
   q,r=ct();c=3+bits(q)+bits(r)
   if f('FUNDED_BOUND_AS_CHARGE'):c=meta['bound']['R']
   if f('FUNDED_SPEND_FIVE'):c=5
   a['measured_widths']=[bits(q),bits(r)]
   a['measured_construction']=c
   phase(a,'ConstructionCheck')
   if rem[1]<c:
    a['deficits']={'W':0,'C':c-rem[1]}
    if f('KEEP_WORK_ON_C_REFUSAL'):rem[0]-=w;a['after']=list(rem)
    elif not f('FUNDED_FORGET_RELEASE'):phase(a,'Release');a['released']=[w,0]
    if selhere and sam('SAMPLE_BEFORE_RELEASE'):
     sample={'debit':[0,0],'available':[before[0]-w,before[1]]};sample_at={'when':'before_release','site':s,'visit':v}
    stop(a,'allowance','construction','ConstructionCheck')
   if f('PAID_SIZE_CHECK_EXTRA'):
    if rem[0]<=w:
     a['deficits']={'W':1,'C':0};phase(a,'Release');a['released']=[w,0]
     stop(a,'allowance','work','extra_paid_construction_check')
    extra=f'[extra-size-check:{s}:{v}]'
    attempt(extra,hit(extra,'altered_paid'),'altered_extra',[],[],1,0,lambda _:args[0])
    a['extra_paid_check_work']=1
  else:
   phase(a,'WorkCheck' if arm in ('entry','literal','local','wrong') else 'PairCheck')
   cd=early_cd if early_cd is not None else max(0,c-rem[1]); check=a['phases'][-1]
   if wd or cd:
    a['deficits']={'W':wd,'C':cd}
    if wd and f('OMIT_OTHER_DEFICIT'):a['deficits'].pop('C')
    if check in ('PairCheck','WorkCheck') and f('HOLD_ON_REFUSAL'):phase(a,'FullHold');a['holds'].append([w,c])
    if check=='PairCheck' and f('RELEASE_ON_PAIR_REFUSAL'):phase(a,'Release');a['released']=[w,c]
    if f('REFUSE_STAGE'):phase(a,'Stage');a['staged']='altered: inadmissible on refusal'
    alternate_primary=wd and cd and f('CONSTRUCTION_FIRST')
    stop(a,'allowance','construction' if cd and (not wd or alternate_primary) else 'work',check)
  out=None; early_witness=None
  if read_witness is not None and f('ORDER_PROOF_BEFORE_FULL_HOLD'):
   early_witness=read_witness();a['witness_obtained_at']='before full hold'
  if f('STAGE_BEFORE_FULL_HOLD'):
   phase(a,'Stage')
   out=make(a,early_witness) if read_witness is not None else make(a)
   a['staged']={**out.rep(),'content':out.public()}
  phase(a,'FullHold');a['holds'].append([w,c])
  if match and schedule['stage']=='after_full_hold' and not f('IGNORE_HOLD_STOP'):
   if f('STAGE_BEFORE_HOST'):
    phase(a,'Stage');a['staged']='altered: before host cut'
   phase(a,'HostStop')
   if not f('HOST_FORGET_RELEASE'):phase(a,'Release');a['released']=[w,c]
   if selhere and sam('SAMPLE_BEFORE_RELEASE'):
    sample={'debit':[0,0],'available':[before[0]-w,before[1]-c]};sample_at={'when':'before_release','site':s,'visit':v}
   if f('HOST_CHARGES_HOLD'):rem[0]-=w;rem[1]-=c;a['after']=list(rem)
   stop(a,'physical',schedule['cause'],'after_full_hold')
  if arm in ('short','zero','cmp_equal','cmp_different') and f('SPURIOUS_SIZE_PASS'):
   phase(a,'SizePass');a['reads'].append('altered: size pass on fixed construction row')
  if out is None:
   phase(a,'Stage')
   out=make(a,early_witness) if read_witness is not None else make(a)
   a['staged']={**out.rep(),'content':out.public()}
  phase(a,'Commit')
  rem[0]-=w;rem[1]-=c;a['debit']=[w,c];a['after']=list(rem)
  commits.append({'site':s,'visit':v,'debit':[w,c],'after':list(rem),'result':{**out.rep(),'content':out.public()}})
  if selhere:
   sample={'debit':[w,c],'available':list(rem)}
   sample_at={'when':'commit','site':s,'visit':v,'ordinal':len(commits)}
  if match and schedule['stage']=='after_commit' and not f('IGNORE_COMMIT_STOP'):
   # Evidence retention is distinct from rollback and from sampled fields.
   if f('DROP_REQUIRED_COMMIT_RECORD'):suppressed_commits.add((s,v))
   if f('HOST_DROP_PAID_RESULT'):committed_result_omissions.add((s,v))
   if f('HOST_ROLL_BACK_SETTLED_DEBIT'):
    for i,n in enumerate(commits[-1]['debit']):
     rem[i]+=n
     rollback[i]+=n
   if selhere:selected_paid_stop=True
   phase(a,'HostStop');stop(a,'physical',schedule['cause'],'after_commit')
  if arm in ('funded','short','zero') and f('DUPLICATE_DIVISION_EVENT'):
   extra='[extra:'+s+':'+str(v)+']'
   attempt(extra,hit(extra,'altered_paid'), 'altered_extra', [out], [],1,0,lambda _:out)
  return out

 def ev(s,env):
  a=pro['sites'][s];k=a[0];v=hit(s,k)
  f=lambda n:evmut(n,s,v)
  def child(t,eb):
   try:return ev(t,eb)
   except Terminal:
    cut=next(x for x in reversed(attempts) if 'terminal' in x)
    detail={'site':cut['site'],'visit':cut['visit'],'terminal':cut['terminal']}
    if f('WRAP_CHILD_STOP'):detail['reported_site']=s
    flow.append({'site':s,'visit':v,'kind':'structural_child_cut','child':t,'child_cut':detail})
    raise
  if k in ('literal','local'):
   ref=env[a[1]] if k=='local' else pool[a[1]]
   return attempt(s,v,k,[ref],[],0 if f('FREE_'+k.upper()) else 1,0,lambda _:ref)
  if k=='let':
   ref=child(a[1],env)
   if f('LET_INIT_TWICE'):ref=child(a[1],env)
   flow.append({'site':s,'visit':v,'kind':'let_extend','binder':'d0.'+s,'input_site':a[1],'input':source(ref)})
   if f('LET_CHARGES'):ref=attempt(s,v,'local',[ref],[],1,0,lambda _:ref)
   return child(a[2],{**env,'d0.'+s:ref})
  if k=='case_of':
   ref=child(a[1],env)
   if ref.k!='case' or ref.val[0]!=a[2]:
    flow.append({'site':s,'visit':v,'kind':'case_wrong_choice_or_kind','subject':source(ref)})
    return pool['u1']
   for i,(ord_,body) in enumerate(a[3]):
    if ord_==ref.val[1]:
     payload=pool['u1'] if f('WRONG_BRANCH_PAYLOAD') else ref.val[2]
     binder=f'd0.{s}.b{i}'
     flow.append({'site':s,'visit':v,'kind':'case_match','subject_site':a[1],'selected_ordinal':ord_,
       'body_site':body,'binder':binder,'input':source(payload)})
     if f('CASE_ANALYSIS_CHARGE'):payload=attempt(s,v,'local',[payload],[],1,0,lambda _:payload)
     return child(body,{**env,binder:payload})
   if a[4] is None:raise ValueError('Unprovided case fallback')
   flow.append({'site':s,'visit':v,'kind':'case_else','body_site':a[4]})
   return child(a[4],env)
  if k=='tuple':
   if len(a[1])>1 and f('REVERSE_TUPLE_EVAL'):args=list(reversed([child(t,env) for t in reversed(a[1])]))
   else:args=[child(t,env) for t in a[1]]
   c=len(args)+1;w=sum(x.width for x in args)+c
   uniq={q.id:q for q in args}
   if len(uniq)<len(args) and f('TUPLE_CHARGE_UNIQUE'):w=sum(x.width for x in uniq.values())+c
   if len(uniq)<len(args) and f('TUPLE_COUNT_UNIQUE_CELLS'):c=len(uniq)+1
   if len(args)>1 and f('REVERSE_TUPLE_FIELDS'):args.reverse()
   def tuple_out(rec):
    rec['field_sources']=[source(x) for x in args]
    return new(s,'tuple',tuple(args))
   return attempt(s,v,'tuple_form',args,[x.width for x in args],w,c,tuple_out,meta={'ordered_field_sites':a[1]})
  if k=='case':
   ref=child(a[3],env)
   def form_case(rec):
    rec['payload_origin']={'selected_from':source(ref),'selection_at':['d0',s,v],'payload_expression_site':a[3]}
    ordinal=(a[2]+1)%{'order':3,'option':2,'truth':2}[a[1]] if f('CASE_STAGE_ORDINAL_ONLY') else a[2]
    return new(s,'case',(a[1],ordinal,ref))
   return attempt(s,v,'case_form',[ref],[ref.width],ref.width+2-int(f('CASE_FORM_LESS_WORK')),1 if f('CASE_FORM_ONE') else 2,form_case)
  assert k=='prim'
  op=a[1];sites=a[2]
  alias=(pro['sites'][sites[0]]==pro['sites'][sites[1]] and pro['sites'][sites[0]][0]=='local')
  visit_order=list(reversed(sites)) if f('REVERSE_OPERAND_ORDER') else sites
  rec={'site':s,'visit':v,'kind':'primitive_operands','operation':op,'written_sites':sites,'actual_visits':[],'alias':alias}
  flow.append(rec)
  held={}
  for ix,t in enumerate(visit_order):
   if ix==1 and alias and f('ALIAS_READ_ONCE'):
    held[t]=held[visit_order[0]];continue
   rec['actual_visits'].append(t)
   try:held[t]=ev(t,env)
   except Terminal:
    cut=next(x for x in reversed(attempts) if 'terminal' in x)
    rec['child_cut']={'site':cut['site'],'visit':cut['visit'],'terminal':cut['terminal']}
    for earlier in rec['actual_visits'][:-1]:
     # An earlier written operand which actually returned from its paid root.
     # Leave the first cut's already recorded WorkCheck pair untouched.
     prior=next((p for p in reversed(commits) if p['site']==earlier),None)
     if prior is None:continue
     key=(prior['site'],prior['visit'])
     if evmut('DROP_REQUIRED_COMMIT_RECORD',*key):suppressed_commits.add(key)
     if evmut('ROLL_BACK_PRIOR_OPERAND',*key):
      for j,n in enumerate(prior['debit']):
       rem[j]+=n
       rollback[j]+=n
    if f('WRAP_CHILD_STOP'):rec['child_cut']['reported_site']=s
    if ix+1<len(visit_order) and f('REACH_LATER_AFTER_CHILD_CUT'):
     suppressed=visit_order[ix+1];hit(suppressed,pro['sites'][suppressed][0]);rec['actual_visits'].append(suppressed)
    if f('QUOTE_AFTER_CHILD_CUT'):rec['unauthorized_quote']={'site':s,'visit':v,'has_obtained_pair':False}
    raise
  l,r=[held[t] for t in sites]
  args=[l,r]; aa,bb=l.width,r.width; widths=[aa,bb]
  rec['ordered_obtained']=[source(l),source(r)]
  naturals=l.k==r.k=='natural'
  zero_before=(mut=='ZERO_BEFORE_KIND' and not naturals and op=='divmod' and r.id=='v0' and f('ZERO_BEFORE_KIND'))
  if not naturals and not zero_before:
   return attempt(s,v,'wrong',args,widths,aa+bb+(0 if f('WRONG_PRICE_NO_UNIT') else 1),0,
                  lambda _:pool['u0'] if f('WRONG_RESULT_TUPLE') else pool['u1'],meta={'primitive':op})
  if op=='divmod':
   width_one=bb==1
   if width_one and f('WIDTH_ONE_IS_ZERO'):
    zero=True
    identity={'method':'width-only classification','identity_test_performed':False,'zero':True,'divisor':r.id,'canonical':'K0:zero'}
   else:
    eq=(r.id=='v0') if width_one else None
    ignore=width_one and f('WIDTH_ONE_IGNORE_IDENTITY')
    zero=True if ignore else eq is True
    identity={'method':'bounded canonical identity' if width_one else 'width certificate',
              'identity_test_performed':width_one,'identity_equal':eq,'identity_used':width_one and not ignore,
              'zero':zero,'divisor':r.id,'canonical':'K0:zero'}
   if zero:
    def zout(rec):
     z=pool['v0']
     origin=PoolValue(z.k,z.val,z.id,'descriptor:K0:zero',z.width)
     if f('ZERO_USE_OPERAND_ORIGIN'):origin=r
     remainder=r if f('ZERO_REMAINDER_FROM_DIVISOR') else l
     rec['chosen_origins']=[origin.rep(),remainder.rep()]
     rec['field_sources']=[source(origin),source(remainder)]
     return new(s,'tuple',(origin,remainder))
    assembly=0 if f('ZERO_OMIT_ASSEMBLY') else 1
    alpha=aa+bb
    if any(x.k=='natural' and x.val==0 for x in args) and f('ZERO_WIDTH_BILL'):
     alpha-=sum(x.k=='natural' and x.val==0 for x in args)
    c=(2 if f('ZERO_BOUND_TWO') else 3)+int(f('ZERO_SELECTED_CHILD_CELL'))
    return attempt(s,v,'zero',args,widths,alpha+3+assembly,c,zout,
                   meta=identity,price=[alpha,3,0,assembly])
   p=bits(aa+bb+2) if f('P_UNDO_DOUBLE') else bits(2*(aa+bb+2))
   K=max(1,aa-bb+1)
   if f('K_UNCLAMPED'):K=aa-bb+1
   if f('K_LOSE_BIT'):K=max(1,aa-bb)
   L=aa if f('L_IGNORE_DIVISOR_WIDTH') else min(aa,bb)
   R=3+K+L-int(f('R_OMIT_TUPLE_CELL'))
   short=(aa<bb and not f('ALWAYS_FUNDED')) or (aa==bb and f('FORCE_EQUAL_WIDTH_SHORT'))
   if bb==1 or (short and aa<bb):enc=[aa+4,aa+4]
   else:enc=[5,R]
   identity['size_enclosure']=enc
   identity['bound']={'K':K,'L':L,'p':p,'R':R}
   alpha=aa+bb-(bb if f('DIVISION_ALPHA_DROP_RIGHT') else 0)
   if short:t,g=0 if f('SHORT_TEMP_OMIT_CURSOR') else 8*p,0 if f('SHORT_GAMMA_DROP') else 2*R
   else:
    t=(0 if f('FUNDED_TEMP_MINUS_B') else bb+1)+8*p
    g=(0 if f('FUNDED_DROP_WORK_SWEEP') else 8*aa*(bb+1))+(0 if f('FUNDED_GAMMA_DROP_RESULT') else 2*R)
   measured=[]
   def ct():
    q,z=long_div(l.val,r.val)
    assert (q,z)==divmod(l.val,r.val)
    if not measured:measured.append((q,z))
    return q,z
   def pairout(rec):
    if short:
     q,z=0,l.val
     rec['reads'].append('emission: copy remainder')
    elif f('REUSE_SIZE_OUTPUT'):
     q,z=measured[0]
     rec['reads'].append('altered: reused size output instead of funded emission replay')
    else:
     q,z=ct()
     rec['reads'].append('emission: funded digit replay')
    q2,z2=(z,q) if f('SWAP_QR') else (q,z)
    rec['logical_child_widths']=[bits(q2),bits(z2)]
    if short and f('SHORT_SELECT_INPUTS'):children=(pool['v0'],l)
    else:children=(new(s,'natural',q2,':q'),new(s,'natural',z2,':r'))
    rec['field_sources']=[source(x) for x in children]
    return new(s,'tuple',children)
   c=(5 if f('SHORT_FIXED_FIVE') else aa+4) if short else None
   return attempt(s,v,'short' if short else 'funded',args,widths,alpha+R+t+g,c,pairout,ct,identity,[alpha,R,t,g])
  m=max(widths)
  p=bits(aa+bb+2) if f('P_UNDO_DOUBLE') else bits(2*(aa+bb+2))
  gamma=(1-int(f('COMPARE_UNEQUAL_ZERO_GAMMA'))) if aa!=bb else (1 if f('COMPARE_EQUAL_WIDTH_DISCOUNT') else 1+2*m)
  alpha=aa+bb-(bb if f('COMPARE_ALPHA_DROP_RIGHT') else 0)
  R=3-int(f('COMPARE_R_DROP_BOUND_CELL'))
  T=(3 if f('COMPARE_T_DROP_CURSOR') else 4)*p
  w=alpha+R+T+gamma
  cw=3 if f('COMPARE_BOUND_THREE') else 2
  def witness():
   if aa==bb and f('COMPARE_EQUAL_WIDTH_ASSUMED_EQUAL'):
    return 0,{'method':'assumed equal; no comparison or identity proof'}
   relation,data=digits_relation(l,r,widths)
   assert relation==(l.val>r.val)-(l.val<r.val)
   if data['method']=='digit' and 'higher_positions_equal' in data and f('OMIT_HIGHER_EQUALITY'):del data['higher_positions_equal']
   missing_right=data['method']=='qualified identity' and f('OMIT_IDENTITY_BINDING')
   if missing_right:del data['right']
   data['ordered_inputs']=[{'site':['d0',t,vis[t]],'value_source':source(z)} for t,z in zip(sites,args)]
   if missing_right:data['ordered_inputs'].pop()
   return relation,data
  def cout(rec,early):
   relation,proof=early if early is not None else witness()
   if f('REVERSE_COMPARE'):relation=-relation
   ord_=relation+1
   if f('COMPARE_ORDINAL_SHIFT'):ord_=(ord_+1)%3
   if f('COMPARE_WRONG_PAYLOAD'):payload=pool['u1']
   elif f('COMPARE_FRESH_SAME_PAYLOAD'):payload=new(s,'tuple',(),':payload')
   else:payload=pool['u0']
   if proof['method'].startswith('assumed equal'):rec['reads'].append('altered: no comparison performed')
   elif aa==bb:rec['reads'].append('order proof before full hold' if early is not None else 'order proof under full hold')
   rec['witness']=proof
   rec['witness_obtained_at']='before full hold' if early is not None else 'under full hold'
   rec['payload_origin']={'selected_from':source(payload),'selection_at':['d0',s,v],
                          'choice':'order','ordinal':ord_,'acquisition':'admit and select' if payload is pool['u0'] else
                          ('construct anew' if payload.k=='tuple' else 'wrong admission selection')}
   return new(s,'case',('order',ord_,payload))
  return attempt(s,v,'cmp_equal' if aa==bb else 'cmp_different',args,widths,w,cw,cout,
                 meta={'kind':'naturals','bound_p':p},price=[alpha,R,T,gamma],read_witness=witness)
 try:
  v=hit(entry,'entry')
  attempt(entry,v,'entry',[origin],[],0 if evmut('FREE_ENTRY',entry,v) else 1,0,lambda _:origin)
  out=ev(pro['root'],{'d0.p0':origin})
  public={'return':out.public()}
 except Terminal:public={'stop':refused}
 public.update({'actions':[],'later_readable_state':[]})
 result_anchor=('[entry]',1)
 if evmut('ADD_INACTIVE_SLOT_NULL',*result_anchor):public['stop' if 'return' in public else 'return']=None
 if evmut('OMIT_ACTIONS',*result_anchor):public.pop('actions')
 if evmut('OMIT_LATER_STATE',*result_anchor):public.pop('later_readable_state')
 selected_reached=any(a[0]==sel[1] and a[1]==sel[2] for a in reached)
 selected_attempted=any(a['site']==sel[1] and a['visit']==sel[2] for a in attempts)
 if sample is None:
  sample={'debit':[0,0],'available':list(rem)}
  sample_at={'when':'admitted_end','site':sel[1],'visit':sel[2]}
  if observer=='linked-exact':
   if sam('OMIT_UNCOMMITTED_SAMPLE'):sample={}
   if sample and commits and sam('PRIOR_DEBIT_FOR_UNCOMMITTED'):sample['debit']=commits[-1]['debit']
   if not selected_attempted and sam('FABRICATE_SELECTED_QUOTE'):
    flow.append({'site':sel[1],'visit':sel[2],'kind':'fabricated_quote_after_end'})
 elif observer=='linked-exact' and sample_at['when']=='commit' and sam('SAMPLE_AT_END'):
  sample['available']=list(rem);sample_at={'when':'end_not_commit','site':sel[1],'visit':sel[2]}
 if observer=='linked-exact':
  if commits and sample and sam('OMIT_EARLIER_DEBIT'):sample['available']=[sample['available'][0]+commits[0]['debit'][0],sample['available'][1]]
  if sample_at['when']=='commit':
   if sam('ALTER_SELECTED_COMMIT_DEBIT'):
    sample['debit']=[sample['debit'][0]+1,sample['debit'][1]]
   if selected_paid_stop and sam('HOST_DROP_SELECTED_SAMPLE'):
    sample={}
  if sample:public['purchased']=sample
 cumulative=[sum(x['debit'][i] for x in commits)-rollback[i] for i in range(2)]
 if mut not in ('KEEP_WORK_ON_C_REFUSAL','HOST_CHARGES_HOLD'):
  assert [x+y for x,y in zip(cumulative,rem)]==[grant['W'],grant['C']]
 if suppressed_commits or committed_result_omissions:
  commits=[({k:v for k,v in x.items() if k!='result'} if (x['site'],x['visit']) in committed_result_omissions else x)
           for x in commits if (x['site'],x['visit']) not in suppressed_commits]
 return {'projection':public,'reached':reached,'attempts':attempts,'commits':commits,'flow':flow,'prefix_paid':cumulative,
         'final_available':rem,'selection':{'definition':sel[0],'site':sel[1],'visit':sel[2],
         'syntax_reached':selected_reached,'attempted':selected_attempted,'sample_at':sample_at if observer=='linked-exact' else None},'faults':faults}
