"""E3 page-derived record printer. No evaluator or reference capture imports.
Uses parsed row metadata and real macro-machine holder/ticket state snapshots.
"""
import json,copy
import e4math
from machine0553 import bits,is_case,is_tuple,width
class Unsupported(ValueError):pass
def site(r):return dict(definition=r['definition'],occurrence=r['occ'],site=r['site'])
def paid(p):
 if p is None:raise Unsupported('missing paying witness')
 ordinal,act,s,v=p;d,_,o=s.partition('.')
 # definition names may contain periods; use explicit source map in Printer where available.
 return dict(activation=act,commit_ordinal=ordinal,definition=d,occurrence=o,site=s,visit=v)
def header(v,choices):
 if type(v)==int:return {'kind':'natural'}
 if is_tuple(v):return dict(kind='tuple',arity=len(v[1]))
 if is_case(v):return dict(kind='case',choice=v[1],count=dict(choices)[v[1]],alternative=v[2])
 raise Unsupported('header')
def canon(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode()
class Printer:
 def __init__(self,machine):
  self.ma=machine;self.d=machine.d;self.m=machine.m;self.rows=machine.rows;self.lines=[];self.pending=None;self.lookup={r['site']:r for r in self.rows};self.base=dict(batch=self.d['batch'],start=self.d['start']);self.choices=self.m['choices'];self.ctx=dict(self.d['context']);self.ctx.update(offered=self.d['offered'],selection=self.d['selection'],choices=dict(self.choices),entry=self.m['entry'],grant=self.d['grant'],admitted_input=self.ma.heap.blocks[self.ma.pool[self.ma.input_label]]['name'])
  if any(self.ma.heap.blocks[b]['name']==['canonical','natural-zero'] for b in self.ma.pool.values()):self.ctx['canonical_zero']=['canonical','natural-zero']
  if self.m['profile'] in ('a3b-pair','a4-pair'):
   cov={r['definition']:('all-variable-head' if any(all(not tt and b is not None for tt,_,b in h) for h in r['heads']) else 'coverage-unestablished') for r in self.rows if r['op']=='RULES'};self.ctx['meaning_manifest']={'head_coverage':cov,'possible_effects':['unmatched-call'] if 'coverage-unestablished' in cov.values() else []}
 def paid(self,p):
  if p is None:raise Unsupported('no paid event')
  n,a,s,v=p;return dict(**site(self.lookup[s]),activation=a,commit_ordinal=n,visit=v)
 def snap(self,t):
  x=self.ma.heap.get(t);b=self.ma.heap.blocks[x['block']];return dict(ref=copy.deepcopy(b['name']),value=b['value'],paid=x['paid'],role=x['role'],bound=x['bound'],origin=x['origin'],act=x['act'])
 def operand(self,t,pos,child=None,ready=False):
  z=self.snap(t);a={'position':pos,'reference':z['ref']}
  if child is not None:a['site']=site(self.rows[child])
  if z['origin'] is not None and z['paid'] is not None:
   a['origin']=self.origin(z)
   if ready:a['paid_event']=self.paid(z['paid'])
  else:a['paid_event']=self.paid(z['paid'])
  return a
 def origin(self,z):
  if z['origin'] is not None and z['paid'] is not None:
   fid,j,v,p=z['origin'];return dict(**site(self.rows[j]),visit=v,activation=z['act'],origin='Q-CaseNone')
  return self.paid(z['paid'])
 def contribution(self,t,j):
  z=self.snap(t);return dict(access='argument-contribution',phase='OperandObtained',position=j,reference=z['ref'],contribution=width(z['value']))
 def pending_frames(self,f,i):
  # For suspended caller, the enclosing argument of its paid call is still open;
  # paid CALL itself closed before Commit. Ancestor tree paths reconstruct order.
  args=[];prims=[];cons=[]
  for k,fr in enumerate(self.ma.frames):
   j=i if fr is f else self.ma.frames[k+1]['call'][0]
   chain=[]
   while self.rows[j]['parent']:
    child=j;j=self.rows[j]['parent'];p=self.rows[j];pos=self.rows[child]['position']
    if p['op'] not in ('CALL','ADD','SUB','COMPARE','GET','LENGTH','TUPLE','CASE') and p['op'] not in e4math.OPS:continue
    completed=[];reads=[]
    for z,c in enumerate(p['children'][:pos-1],1):
     t=fr['cells'][self.rows[c]['dest']];completed.append(self.operand(t,z,None if p['op']=='CALL' else c));reads.append(self.contribution(t,z))
    d=dict(**site(p),activation=fr['act'],position=pos,child=self.rows[child]['occ'],completed=completed)
    if p['op']=='CALL':d['target']=p['callee'];kind='call'
    elif p['op'] in ('TUPLE','CASE'):d['event']=p['op'].lower();d['contribution_reads']=reads;kind='cons'
    else:d['event']=p['op'].lower();kind='prim'
    chain.append((kind,d))
   for kind,d in reversed(chain):{'call':args,'cons':cons,'prim':prims}[kind].append(d)
  out={'pending_arguments':args}
  if prims:out['pending_primitives']=prims
  if cons:out['pending_construction']=cons
  return out
 def begin(self,f,i,price,args):
  r=self.rows[i];op=r['op'];m=self.ma;vs=[self.snap(t) for t in args];v=m.visits[m.m['first'][i]]+1;before=[g-s for g,s in zip(m.grant,m.spent)];ordinal=m.prefix+1;act=None if op=='ENTRY' else f['act'];source={}
  if op=='ENTRY':source=dict(binder=m.m['binder'],handle=self.d['offered'][0],reference=self.ctx['admitted_input'])
  elif op=='LITERAL':source=dict(literal=r['literal'],reference=m.heap.blocks[m.pool[r['literal']]]['name'])
  elif op=='LOCAL':
   z=self.snap(f['cells'][r['binding']]);n=r['definition']
   if z['role']=='parameter':
    params=self.d['program']['definitions'][n]['parameters'];source=dict(binder=n+'.'+params[r['binding']],bound_by_commit=z['bound'],reference=z['ref'])
   elif z['role']=='let':
    ls=self.rows[r['binder']];source=dict(binder=ls['site'],let_site=site(ls),activation=f['act'],bound_at_prefix=z['bound'],reference=z['ref'])
    if z['origin'] is not None:source['initializer_origin']=self.origin(z)
    else:source['initializer_paid_event']=self.paid(z['paid'])
   elif z['role']=='rule':source=copy.deepcopy(m.heap.get(f['cells'][r['binding']])['rule_binding'])
   elif z['role']=='branch':
    x=m.heap.get(f['cells'][r['binding']]);source=copy.deepcopy(x['branch_binding'])
   else:raise Unsupported('local role '+z['role'])
  elif op=='CALL':source=dict(target=r['callee'],child_sites=[self.rows[c]['occ'] for c in r['children']],formals=r['formal_names'])
  else:
   source['operands']=[self.operand(t,j,c) for j,(t,c) in enumerate(zip(args,r['children']),1)]
   if op=='CASE':nm,count=self.choices[r['choice']];source.update(choice=nm,count=count,alternative=r['alt'])
  line=dict(**self.base,kind='private-event',start_context=self.ctx,**site(r),visit=v,activation=act,event=op.lower(),source=source,initial=list(m.grant),balances_before=before,held_account=[],request_prefix=[],trail_prefix=[],outstanding=[0,0],committed_prefix_before=m.prefix,**self.pending_frames(f,i))
  self.pending=(line,f,i,price,vs,args,ordinal)
 def finish(self,block=None,stop=None):
  line,f,i,price,vs,args,ordinal=self.pending;self.pending=None;r=self.rows[i];op=r['op'];ma=self.ma;w,c=price;W,C=line['balances_before'];a=[width(z['value']) for z in vs];refs=[z['ref'] for z in vs];natural=op in ('ADD','SUB','COMPARE') and all(type(z['value'])==int for z in vs);measured=natural and op in ('ADD','SUB');pair=op in ('TUPLE','CASE') or natural and op=='COMPARE' or op=='LENGTH' and is_tuple(vs[0]['value']);choice=dict(self.choices);req=[w,c];deficits=[max(0,w-W),max(0,c-C)];q=dict(phase='Quote',requested=[w,None] if measured else req);fr=[q];held=[];released=[];consumed=[];primitive=None;phase='Commit';terminal={};host=stop in ('before-quote','hold','commit');axis=stop if stop in ('work','construction') else None
  e4=self.m['profile']=='a4-pair';new=op in e4math.OPS;info=e4math.quote(op,[z['value'] for z in vs],W,C) if new else None
  if new:
   measured=info['mode']=='sized';pair=info['mode']=='pair';q['requested']=[w,None] if measured else req
   if info.get('cert'):q['requested']=[None,None]
   primitive=dict(position_check='unreached',result_source='unreached',route='unreached')
  if op=='CALL':q['prepayment']=[self.operand(t,j,ready=True) for j,t in enumerate(args,1)]
  if op in ('TUPLE','CASE'):q.update(arity=len(args),contribution_reads=[self.contribution(t,j) for j,t in enumerate(args,1)])
  if op in ('ADD','SUB','COMPARE','GET','LENGTH') or new:
   headers=[]
   for j,z in enumerate(vs,1):
    h=header(z['value'],self.choices);d=dict(access='operand-header',phase='Quote',position=j,reference=z['ref'],contribution=width(z['value']),kind=h['kind'])
    if type(z['value'])==int:d['width']=width(z['value'])
    if op=='LENGTH' and is_tuple(z['value']):d['arity']=len(z['value'][1])
    headers.append(d)
   q['operand_headers']=headers
  if op in ('ADD','SUB','COMPARE'):
   primitive=dict(position_check='unreached',result_source='unreached',route='unreached')
   if natural:
    x,y=a;m=max(a);p=bits(2*(x+y+2));T=4*p
    if op in ('ADD','SUB'):q['natural_'+op.lower()+'_price']=dict(left_width=x,right_width=y,m=m,p=p,T=T,R=m+1 if op=='ADD' else x,work=w)
    else:q['b8_price']=dict(route='natural-compare',a=x,b=y,m=m,p=p,alpha=x+y,R=3,T=T,gamma=1+2*m if x==y else 1)
   else:q['b8_price' if op=='COMPARE' else 'wrong_kind_'+op.lower()+'_price']=dict(route='wrong-kind',contributions=a,alpha=sum(a),R=0,T=0,gamma=1)
  if new:
   q['e4_price']=dict(info['q'])
   if op=='DIVMOD' and info['mode']!='work':q['e4_price']['divisor_classification']=dict(classification='zero' if vs[1]['value']==0 else 'positive',method='validated-width' if a[1]>=2 else 'zero-mark',reference=refs[1])
   if info.get('far'):q['header_size']=dict(basis='headers',construction=1,size_pass='unreached')
  if stop=='before-quote':req=deficits=None;fr=[];primitive=None;phase='HostStop';line.setdefault('pending_primitives',[]);line['pending_loops']=[]
  else:
   check=dict(phase='PairCheck',work_affordable=w<=W,construction_affordable=c<=C) if pair else dict(phase='WorkCheck',affordable=w<=W);fr.append(check)
   if axis=='work':
    phase=check['phase']
    if new and measured:
     e=e4math.evidence(info,C,refs,site(r),line['visit'],self.m['profile'])
     req=[w,e['exact_width']];deficits=[w-W,e['exact_deficit']]
     check.update(size_pass='unreached',width_evidence=e)
     if info.get('cert'):
      req=[None,None];deficits=[None,e['exact_deficit']]
      check['work_certificate']=dict(available=W,power=a[1]-1,row='shl.natural',symbolic_deficit=dict(**site(r),visit=line['visit'],W=W,operands=refs,profile=self.m['profile'],price_row='shl.natural',expression='a+b+R+T+gamma-W'),width=a[1])
    elif measured:
     left,right=a;M=max(a)
     if op=='ADD':S=[left+1] if left==right and left>=2 else [M,M+1];kind='set'
     elif left<right:S=[1];kind='interval'
     elif left==right:S=list(range(1,max(1,left-1)+1));kind='interval'
     elif left==right+1:S=list(range(1,left+1));kind='interval'
     else:S=[left-1,left];kind='set'
     D=sorted(set(max(0,x-C) for x in S));form=lambda v:dict(kind='set',members=v) if kind=='set' else dict(kind='interval',lower=v[0],upper=v[-1]);req=[w,S[0] if len(S)==1 else None];deficits=[w-W,D[0] if len(D)==1 else None]
     check.update(size_pass='unreached',width_evidence=dict(classification='sufficient' if D[-1]==0 else 'short' if D[0]>0 else 'undetermined',minimum=D[0],exact_width=req[1],exact_deficit=deficits[1],possible_widths=form(S),deficit_image=form(D),symbolic_deficit=dict(**site(r),visit=line['visit'],C=C,operands=refs,profile=self.m['profile'],price_row=op.lower(),expression='max(0,bits(left+right)-C)' if op=='ADD' else 'max(0,bits(max(left-right,0))-C)')))
   elif axis=='construction' and not measured:phase=check['phase']
   else:
    if measured:
     held.append([w,0]);fr.append(dict(phase='WorkHold',pair=[w,0],unreserved=[W-w,C]));reads=[]
     for k in range(max(a)):
      for j,z in enumerate(vs,1):
       if k<a[j-1]:reads.append(dict(position=j,index=k,digit=(z['value']>>k)&1,reference=z['ref']))
     if e4:
      if not info or not info.get('far'):
       sz=dict(phase='SizePass',construction=c,digit_ranges=e4math.ranges(op,[z['value'] for z in vs],refs,c,info))
       if op=='DIVMOD':sz['widths']=dict(quotient=bits(info['v'][1][0]),remainder=bits(info['v'][1][1]))
       fr.append(sz)
     else:fr.append(dict(phase='SizePass',construction=c,digit_reads=reads))
    if axis=='construction':phase='ConstructionCheck';fr.extend([dict(phase=phase,affordable=False,deficit=c-C),dict(phase='Release',pair=[w,0])]);released.append([w,0])
    else:
     full=dict(phase='FullHold',pair=req,unreserved=[W-w,C-c]);held.append(req)
     if measured:full['replaces']=[w,0]
     fr.append(full)
     if stop!='hold' and op=='GET' and is_tuple(vs[0]['value']) and type(vs[1]['value'])==int:
      ar=len(vs[0]['value'][1]);idx=vs[1]['value'];access=[]
      if ar>0 and bits(idx)<=bits(ar):access=[dict(access='index-value',phase='PositionCheck',position=2,reference=refs[1],value=idx)]
      fr.append(dict(phase='PositionCheck',arity=ar,tuple=refs[0],index=refs[1],in_range=idx<ar,accesses=access))
     if stop=='hold':phase='HostStop';fr.extend([dict(phase='HostStop',after='hold',cause=ma.schedule['cause'],outstanding=req),dict(phase='Release',pair=req)]);released.append(req)
     else:
      if op in ('ENTRY','CALL'):
       target=r['definition'] if op=='ENTRY' else r['callee'];params=[target+'.'+p for p in self.d['program']['definitions'][target]['parameters']];ar=[self.ctx['admitted_input']] if op=='ENTRY' else refs;stage=dict(activation=ma.activation,definition=target,bindings=[dict(binder=p,bound_by_commit=ordinal,reference=ref) for p,ref in zip(params,ar)])
      else:
       B=ma.heap.blocks[block];ref=B['name'];val=B['value'];slots=[ma.heap.blocks[s]['name'] for s in B['slots']]
       if op in ('LITERAL','LOCAL'):stage=dict(reference=ref)
       elif op in ('TUPLE','CASE'):stage=dict(header=header(val,self.choices),slots=slots,reference=ref)
       elif new:
        if info['mode']=='work':stage=dict(construction=0,reference=ref);kind='admitted-none'
        elif op=='DIVMOD':
         stage=dict(construction=c,header=header(val,self.choices),reference=ref,slots=slots)
         if info['row']=='divmod.zero':stage['slot_origins']=[dict(reference=slots[0],source='descriptor-canonical-zero'),dict(reference=slots[1],source='obtained-dividend')]
         else:
          xx,yy=val[1];stage.update(digit_ranges=e4math.ranges(op,[z['value'] for z in vs],refs,c,info,True),natural_stages=[dict(binary_digits=bin(z)[2:],natural=z,reference=s,role=role,width=bits(z)) for z,s,role in zip([xx,yy],slots,['quotient','remainder'])],widths=dict(quotient=bits(xx),remainder=bits(yy)))
         kind='formed-tuple'
        else:
         stage=dict(natural=val,width=bits(val),binary_digits=bin(val)[2:],reference=ref,digit_ranges=e4math.ranges(op,[z['value'] for z in vs],refs,c,info,True));kind='constructed-product' if op=='MUL' else 'constructed-shift' if op in ('SHL','SHR') else 'constructed-bits'
        primitive.update(route=info['row'],result_source=dict(kind=kind,reference=ref))
       elif measured:
        stage=dict(natural=val,width=bits(val),binary_digits=bin(val)[2:],reference=ref,accesses=[dict(access='natural-payload',phase='Stage',position=j,reference=x) for j,x in enumerate(refs,1)]);primitive.update(route='natural-'+op.lower(),result_source=dict(kind='constructed-sum' if op=='ADD' else 'constructed-difference',reference=ref))
        if e4:stage.pop('accesses');stage['digit_ranges']=e4math.ranges(op,[z['value'] for z in vs],refs,c,None,True)
       elif op=='COMPARE' and natural:
        x,y=a;dr=[];diff=None;ow=dict(method='width',widths=a,digit_reads=[])
        if x==y:
         for k in range(x-1,-1,-1):
          ds=[(z['value']>>k)&1 for z in vs];dr.extend(dict(position=j,index=k,digit=d,reference=refs[j-1],sweep='compare') for j,d in enumerate(ds,1))
          if ds[0]!=ds[1]:diff=k;break
         ow=dict(method='digits',first_difference=diff,digit_reads=dr)
        if e4:ow.pop('digit_reads');ow['digit_ranges']=[e4math.rng(j,refs[j-1],x-1,0 if diff is None else diff,'compare') for j in [1,2]] if x==y else []
        stage=dict(header=header(val,self.choices),slots=slots,reference=ref,construction=2,payload_source=dict(kind='admitted-empty-tuple',reference=slots[0]),order_witness=ow);primitive=dict(route='natural-compare',result_source=dict(kind='order-case',reference=ref))
       elif op in ('ADD','SUB','COMPARE'):
        stage=dict(construction=0,reference=ref);primitive.update(route='wrong-kind',result_source=dict(kind='admitted-none',reference=ref))
       elif op=='LENGTH':
        if is_tuple(vs[0]['value']):stage=dict(route='tuple',result_source=dict(kind='arity',reference=ref),arity=val,width=bits(val),reference=ref,accesses=[])
        else:stage=dict(route='wrong-kind',result_source=dict(kind='admitted-none',reference=ref),reference=ref,accesses=[])
       elif op=='GET':
        z,j=vs[0]['value'],vs[1]['value'];inside=is_tuple(z) and type(j)==int and j<len(z[1]);route='in-range' if inside else 'out-of-range' if is_tuple(z) and type(j)==int else 'wrong-kind';stage=dict(route=route,result_source=dict(kind='field-slot' if inside else 'admitted-none',reference=ref),reference=ref,accesses=[dict(access='field-slot',phase='Stage',position=1,index=j,reference=refs[0],obtained_reference=ref)] if inside else [])
       else:raise Unsupported('stage '+op)
      pe=self.paid(ma.paid[-1]);fr.extend([dict(phase='Stage',**stage),dict(phase='Commit',debit=req,paid_event=pe,publication=stage)]);terminal['commit']=pe;consumed.append(req)
  # Hold route of measured arithmetic is visible even though no Commit occurred.
  if stop=='hold' and measured and not new:primitive['route']='natural-'+op.lower()
  if primitive is not None:line['primitive']=primitive
  if axis:terminal['stop']=dict(**site(r),visit=line['visit'],axis=axis,phase=phase,limiting_scope=self.d['context']['scope'])
  if host:
   h=dict(**site(r),visit=line['visit'],phase='HostStop',after=stop,cause=ma.schedule['cause'],committed_prefix=ma.prefix,committed_pair=ma.spent.copy(),outstanding_at_stop=req if stop=='hold' else [0,0]);
   if stop!='before-quote':h['scheduled_stage']='after_full_hold' if stop=='hold' else 'after_commit'
   terminal['stop']=h
  real_paid='commit'in terminal;line.update(requested=req,deficits=deficits,settled=[g-s for g,s in zip(ma.grant,ma.spent)],attempted_debit=req if real_paid else None,debit_attempted=real_paid,event_debit=req if real_paid else [0,0],latest_debit=list(ma.latest),committed_prefix_after=ma.prefix,committed_pair=ma.spent.copy(),fragments=fr,holds_reached=held,holds_released=released,holds_consumed=consumed,phase=phase,terminal=terminal);self.lines.append(line)
 def structure(self,f,i,transition,**kw):
  r=self.rows[i];self.lines.append(dict(**self.base,kind='private-structure',start_context=self.ctx,transition=transition,available=[g-s for g,s in zip(self.ma.grant,self.ma.spent)],committed_prefix=self.ma.prefix,activation=f['act'],**site(r),**kw))
 def render(self,obs,end,sample):
  ma=self.ma;proj=dict(later_readable_state={},public_actions=[]);proj[end[0]]=end[1] if end[0]=='result' else {'axis':end[1]} if end[0]=='stop' else end[1]
  if end[0]=='host':proj.pop('host',None);proj['stop']={'cause':end[1]}
  if obs=='linked-exact':proj.update(selected_debit=list(sample[0]),available=list(sample[1]))
  last=dict(**self.base,kind='public-projection',observer=obs,private_projection_accesses=[dict(x,observer=obs) for x in ma.accesses],projection=proj)
  out=[*(canon(dict(x,observer=obs)) for x in self.lines),canon(last)]
  if max(map(len,out))>4_000_000:raise Unsupported('a line beyond the runtime limit of 4,000,000 bytes')
  return b''.join(out)
