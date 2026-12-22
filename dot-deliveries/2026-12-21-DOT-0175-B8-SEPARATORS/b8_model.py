#!/usr/bin/env python3
"""Direct desk interpretation of seven pinned B8 documents; no runtime imports."""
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

def run(model,row,observer,mut=None,threshold_probe=False):
 pool,maps,progs,_=model
 pro=progs[row['program']]
 grant=dict(row['grant']); missing=[a for a in 'WC' if a not in grant]
 unresolved=[h for h in row['offers'] if h not in maps[row['map']]]
 if mut=='ZERO_IS_ABSENT':missing.extend(a for a,n in grant.items() if n==0)
 if mut=='MISSING_WORK_IS_ZERO':grant.setdefault('W',0);grant.setdefault('C',0);missing=[]
 sel=row['selection']; ss=pro['sites'].get(sel[1]); defects=[]
 if observer=='linked-exact':
  if sel[0]!='d0' or ss is None:defects.append(('configuration','unknown occurrence'))
  elif sel[2]==0:defects.append(('configuration','visit zero'))
  elif ss[0] in ('let','case_of'):defects.append(('admission','structural selection'))
 issues=[('configuration','missing grant '+a) for a in missing]+[('admission','unresolved handle '+h) for h in unresolved]+defects
 if issues:
  causes=[{'kind':a,'cause':b} for a,b in issues]
  return {'report':{'subject':row['program'],'alternatives':causes,**({'offered_selection':sel} if defects else {})},
          'reached':[],'attempts':[],'commits':[],'tags':(['preentry']+(['missing_grant'] if missing else [])+(['unresolved_handle'] if unresolved else []))}
 assert len(row['offers'])==1
 origin=pool[maps[row['map']][row['offers'][0]]]; tags={'valid_entry'}
 rem=[grant['W'],grant['C']];vis=Counter();reached=[];attempts=[];commits=[];schedule=row['schedule'];sample=None
 refused=None;last=None;entry='[entry]'
 def hit(s,k):
  vis[s]+=1
  o=[s,vis[s],k,list(rem)]
  reached.append(o); assert len(reached)<=64
  return vis[s]
 def stop(a,kind,cause,stage):
  nonlocal refused
  refused={'kind':kind,'cause':cause}
  a['terminal']={'kind':kind,'cause':cause,'at':stage}
  raise Terminal()
 def new(s,k,v,suffix=''):
  return PoolValue(k,v,f'built:{s}:{vis[s]}{suffix}',f'{s}:{vis[s]}',bits(v) if k=='natural' else 1)
 def phase(a,n):a['phases'].append(n)
 def attempt(s,v,arm,args,widths,w,c,make,ct=None,meta=None,price=None):
  nonlocal sample,last
  selhere=sel==['d0',s,v];before=list(rem)
  a={'definition':'d0','activation':'entry:d0:1','site':s,'visit':v,'row':arm,'args':[x.rep() for x in args],
     'widths':widths,'prefix_paid_before':[grant['W']-rem[0],grant['C']-rem[1]],'before':before,'work':w,'phases':['Quote'],'debit':[0,0],'after':before,'holds':[],'reads':['validated metadata only at Quote']}
  if meta:a['dispatch']=meta
  if s in pro['sites'] and pro['sites'][s][0]=='prim':a['ordered_operand_sites']=pro['sites'][s][2]
  if price:a['price_components']=price
  attempts.append(a);tags.add(arm)
  if mut=='QUOTE_PAYLOAD' and arm in ('funded','short','cmp_equal','cmp_different','zero'):
   a['reads'].append('altered: payload at quote')
  if mut=='WRONG_KIND_CLASSIFIES' and arm=='wrong' and meta.get('primitive')=='divmod':a['reads'].append('altered: classify right before kind-domain check')
  if c is not None:a['quoted_construction']=c
  if threshold_probe and selhere:
   raise ReachedSelection((sum(x['debit'][0] for x in commits),sum(x['debit'][1] for x in commits),w,
                           c if c is not None else 3+sum(bits(z) for z in ct())))
  wd=max(0,w-rem[0])
  if arm=='funded':
   phase(a,'WorkCheck')
   if wd and mut!='SIZE_ON_UNPAID':
    tags.add('funded_work_refusal')
    lo,hi=meta['size_enclosure']
    image=[max(0,lo-rem[1]),max(0,hi-rem[1])]
    a['deficits']={'W':wd,'construction_enclosure':image,'sign':'sufficient' if image[1]==0 else 'short' if image[0]>0 else 'undetermined'}
    if image[0]==image[1]:a['deficits']['C']=image[0]
    if mut!='NO_SYMBOLIC_BIND' and not (mut=='DROP_EXACT_BIND' and 'C' in a['deficits']):
     a['symbolic_deficit']={'descriptor':'K0/T0','row':'funded','site':s,'visit':v,'effective_construction':rem[1],
       'ordered_identities':[x.id for x in args],'equation':'max(0,3+bits(q)+bits(r)-C); n=dq+r, 0<=r<d'}
    if mut=='NO_INTERVAL' and image[0]!=image[1]:a['deficits'].pop('construction_enclosure')
    if mut=='COERCE_INTERVAL' and image[0]!=image[1]:a['deficits']['C']=image[1]
    stop(a,'allowance','work','WorkCheck')
   phase(a,'WorkHold');a['holds'].append([w,0])
   if rem[1]==0:tags.add('funded_zero_construction')
   if mut=='NO_SIZE_AT_ZERO' and rem[1]==0:
    a['deficits']={'W':0,'C':meta['size_enclosure'][0]};phase(a,'ConstructionCheck');phase(a,'Release')
    stop(a,'allowance','construction','ConstructionCheck')
   phase(a,'SizePass');a['reads'].append('size: bounded operand digits under work hold')
   q,r=ct();c=3+bits(q)+bits(r)
   if mut=='FUNDED_BOUND_AS_CHARGE':c=meta['size_enclosure'][1]
   if mut=='FUNDED_SPEND_FIVE':c=5
   a['measured_widths']=[bits(q),bits(r)];a['measured_construction']=c
   if wd:
    a['deficits']={'W':wd,'C':max(0,c-rem[1])};phase(a,'Release');stop(a,'allowance','work','WorkCheck')
   phase(a,'ConstructionCheck')
   if rem[1]<c:
    tags.add('funded_construction_refusal')
    a['deficits']={'W':0,'C':c-rem[1]}
    if mut=='KEEP_WORK_ON_C_REFUSAL':rem[0]-=w;a['after']=list(rem)
    else:phase(a,'Release');a['released']=[w,0]
    if selhere and mut=='SAMPLE_BEFORE_RELEASE':sample={'debit':[0,0],'available':[before[0]-w,before[1]]}
    stop(a,'allowance','construction','ConstructionCheck')
  else:
   phase(a,'WorkCheck' if arm in ('entry','literal','local','wrong') else 'PairCheck')
   cd=max(0,c-rem[1]); check=a['phases'][-1]
   if wd or cd:
    tags.add('ordinary_refusal')
    a['deficits']={'W':wd,'C':cd}
    if wd and cd:tags.add('simultaneous_shortage')
    if mut=='OMIT_OTHER_DEFICIT' and wd:a['deficits'].pop('C')
    if mut=='REFUSE_STAGE':phase(a,'Stage');a['staged']='altered: inadmissible on refusal'
    stop(a,'allowance','construction' if cd and (not wd or mut=='CONSTRUCTION_FIRST') else 'work',check)
  phase(a,'FullHold');a['holds'].append([w,c])
  match=schedule is not None and schedule['site']==s and schedule['visit']==v
  if match and schedule['stage']=='after_full_hold' and mut!='IGNORE_HOLD_STOP':
   tags.add('host_hold')
   if mut=='STAGE_BEFORE_HOST':phase(a,'Stage');a['staged']='altered: before host cut'
   phase(a,'HostStop');phase(a,'Release');a['released']=[w,c]
   if selhere and mut=='SAMPLE_BEFORE_RELEASE':sample={'debit':[0,0],'available':[before[0]-w,before[1]-c]}
   if mut=='HOST_CHARGES_HOLD':rem[0]-=w;rem[1]-=c;a['after']=list(rem)
   stop(a,'physical',schedule['cause'],'after_full_hold')
  phase(a,'Stage')
  out=make(a)
  a['staged']={**out.rep(),'content':out.public()}
  phase(a,'Commit')
  rem[0]-=w;rem[1]-=c;a['debit']=[w,c];a['after']=list(rem)
  commits.append({'site':s,'visit':v,'debit':[w,c],'after':list(rem),'result':{**out.rep(),'content':out.public()}})
  if selhere: sample={'debit':[w,c],'available':list(rem)};tags.add('selected_commit')
  last=[s,v]
  if match and schedule['stage']=='after_commit' and mut!='IGNORE_COMMIT_STOP':
   tags.add('host_commit');phase(a,'HostStop');stop(a,'physical',schedule['cause'],'after_commit')
  return out
 def ev(s,env):
  a=pro['sites'][s];k=a[0];v=hit(s,k);tags.add(k)
  if k=='local':
   ref=env[a[1]]
   return attempt(s,v,k,[ref],[],0 if mut=='FREE_LOCAL' else 1,0,lambda _:ref)
  if k=='literal':
   ref=pool[a[1]]
   return attempt(s,v,k,[ref],[],0 if mut=='FREE_LITERAL' else 1,0,lambda _:ref)
  if k=='let':
   ref=ev(a[1],env)
   if mut=='LET_CHARGES':ref=attempt(s,v,'local',[ref],[],1,0,lambda _:ref)
   return ev(a[2],{**env,'d0.'+s:ref})
  if k=='case_of':
   ref=ev(a[1],env)
   if ref.k!='case' or ref.val[0]!=a[2]:tags.add('case_other_kind');return pool['u1']
   for i,(ord_,body) in enumerate(a[3]):
    if ord_==ref.val[1]:
     tags.add('case_matched')
     payload=pool['u1'] if mut=='WRONG_BRANCH_PAYLOAD' else ref.val[2]
     return ev(body,{**env,f'd0.{s}.b{i}':payload})
   if a[4] is None:raise ValueError('Unprovided case fallback')
   tags.add('case_else');return ev(a[4],env)
  if k=='tuple':
   args=[ev(t,env) for t in a[1]]
   c=len(args)+1;w=sum(x.width for x in args)+c
   if mut=='TUPLE_CHARGE_UNIQUE':w=sum(x.width for x in {q.id:q for q in args}.values())+c
   if mut=='REVERSE_TUPLE_FIELDS':args.reverse()
   return attempt(s,v,'tuple_form',args,[x.width for x in args],w,c,lambda _:new(s,'tuple',tuple(args)))
  if k=='case':
   ref=ev(a[3],env)
   return attempt(s,v,'case_form',[ref],[ref.width],ref.width+2,1 if mut=='CASE_FORM_ONE' else 2,
                 lambda _:new(s,'case',(a[1],a[2],ref)))
  assert k=='prim';op=a[1];sites=a[2]
  if mut=='REVERSE_OPERAND_ORDER':
   r=ev(sites[1],env);l=ev(sites[0],env)
  else:
   l=ev(sites[0],env)
   alias=(pro['sites'][sites[0]]==pro['sites'][sites[1]] and pro['sites'][sites[0]][0]=='local')
   r=l if mut=='ALIAS_READ_ONCE' and alias else ev(sites[1],env)
  args=[l,r];aa,bb=l.width,r.width
  widths=[aa,bb]
  naturals=l.k==r.k=='natural'
  if not naturals:
   tags.add('wrong_domain')
   if not (mut=='ZERO_BEFORE_KIND' and op=='divmod' and r.id=='v0'):
    return attempt(s,v,'wrong',args,widths,aa+bb+(0 if mut=='WRONG_PRICE_NO_UNIT' else 1),0,
                   lambda _:pool['u0'] if mut=='WRONG_RESULT_TUPLE' else pool['u1'],meta={'primitive':op})
  canon=r.id=='v0'
  if op=='divmod':
   if bb==1:tags.add('width_one')
   if canon:tags.add('zero_divisor')
   else:tags.add('positive_divisor')
   identity={'method':'bounded canonical identity' if bb==1 else 'width certificate','zero':canon,'divisor':r.id,'canonical':'K0:zero'}
   zero=canon if mut!='WIDTH_ONE_IS_ZERO' else bb==1
   if zero:
    def zout(rec):
     z=pool['v0']
     origin=PoolValue(z.k,z.val,z.id,'descriptor:K0:zero',z.width)
     if mut=='ZERO_USE_OPERAND_ORIGIN':origin=r
     rec['chosen_origins']=[origin.rep(),l.rep()]
     return new(s,'tuple',(origin,l))
    return attempt(s,v,'zero',args,widths,aa+bb+(3 if mut=='ZERO_OMIT_ASSEMBLY' else 4),3,zout,meta=identity,price=[aa+bb,3,0,1])
   p=bits(2*(aa+bb+2));rbound=3+max(1,aa-bb+1)+min(aa,bb)
   short=aa<bb and mut!='ALWAYS_FUNDED'
   if aa==bb:tags.add('equal_division_width')
   if aa<bb:tags.add('narrow_dividend')
   if bb==1:tags.add('positive_width_one')
   if short or aa<bb: enc=[aa+4,aa+4]
   elif bb==1:enc=[aa+4,aa+4]
   else:enc=[5,rbound]
   identity['size_enclosure']=enc
   if short: t,g=8*p,2*rbound
   else:t,g=bb+1+8*p,8*aa*(bb+1)+2*rbound
   w=aa+bb+rbound+t+g
   if mut=='FUNDED_DROP_WORK_SWEEP' and not short:w-=8*aa*(bb+1)
   def pairout(rec):
    q,z=(0,l.val) if short else ct()
    q2,z2=(z,q) if mut=='SWAP_QR' else (q,z)
    rec['logical_child_widths']=[bits(q2),bits(z2)]
    rec['reads'].append('emission: copy remainder' if short else 'emission: funded digit replay')
    return new(s,'tuple',(new(s,'natural',q2,':q'),new(s,'natural',z2,':r')))
   def ct():
    q,z=long_div(l.val,r.val)
    assert (q,z)==divmod(l.val,r.val)
    return q,z
   return attempt(s,v,'short' if short else 'funded',args,widths,w,aa+4 if short else None,pairout,ct,identity,[aa+bb,rbound,t,g])
  m=max(widths);p=bits(2*(aa+bb+2));gamma=1 if aa!=bb else 1+2*m
  w=aa+bb+3+4*p+gamma
  if mut=='COMPARE_BOUND_THREE':cw=3
  else:cw=2
  if mut=='COMPARE_EQUAL_WIDTH_DISCOUNT' and aa==bb:w-=2*m
  def cout(rec):
   relation,witness=digits_relation(l,r,widths)
   assert relation==(l.val>r.val)-(l.val<r.val)
   if mut=='REVERSE_COMPARE':relation=-relation
   if mut=='COMPARE_EQUAL_WIDTH_ASSUMED_EQUAL' and aa==bb:relation=0
   ord_=relation+1
   if mut=='COMPARE_ORDINAL_SHIFT':ord_=(ord_+1)%3
   if mut=='COMPARE_WRONG_PAYLOAD':payload=pool['u1']
   else:payload=pool['u0']
   if aa==bb:rec['reads'].append('order proof under full hold')
   rec['witness']=witness
   return new(s,'case',('order',ord_,payload))
  return attempt(s,v,'cmp_equal' if aa==bb else 'cmp_different',args,widths,w,cw,cout,meta={'kind':'naturals'},price=[aa+bb,3,4*p,gamma])
 try:
  v=hit(entry,'entry'); attempt(entry,v,'entry',[origin],[],0 if mut=='FREE_ENTRY' else 1,0,lambda _:origin)
  out=ev(pro['root'],{'d0.p0':origin});public={'return':out.public()}
 except Terminal:
  public={'stop':refused}
 public.update({'actions':[],'later_readable_state':[]})
 if sample is None:
  tags.add('no_selected_commit')
  sample={'debit':[0,0],'available':list(rem)}
  if mut=='OMIT_UNCOMMITTED_SAMPLE':sample={}
  if mut=='PRIOR_DEBIT_FOR_UNCOMMITTED' and commits:sample['debit']=commits[-1]['debit']
 else:
  if last is not None and last!=[sel[1],sel[2]]:tags.add('postselected_commit')
  if mut=='SAMPLE_AT_END':sample['available']=list(rem)
 if mut=='OMIT_EARLIER_DEBIT' and commits:
  if observer=='linked-exact' and sample:sample['available']=[sample['available'][0]+commits[0]['debit'][0],sample['available'][1]]
 if observer=='linked-exact' and sample:public['purchased']=sample
 cumulative=[sum(x['debit'][i] for x in commits) for i in range(2)]
 if mut not in ('KEEP_WORK_ON_C_REFUSAL','HOST_CHARGES_HOLD'):
  assert [x+y for x,y in zip(cumulative,rem)]==[grant['W'],grant['C']]
 return {'projection':public,'reached':reached,'attempts':attempts,'commits':commits,'prefix_paid':cumulative,'final_available':rem,'tags':sorted(tags)}
