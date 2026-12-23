"""Page-only generation: 0415's bound finite invoice and record phase logic, generalized to nested primitive trees."""
import json,copy,hashlib,sys,pathlib,itertools
import page_model_0415 as pm
from page_model_0415 import B,loc,paid,Z,N,E,ref,rng,interval,setv,widthset,minmax,image,expr
OPS=('mul','divmod','shl','shr','and','or','xor')
POL=('R+1','2(max+1)')
def canon(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def sha(x):return hashlib.sha256(x).hexdigest()
def invoice(op,x,y,rx,ry,policy,offset=0):
 iv=pm.invoice(op,x,y,rx,ry)
 if type(x)==type(y)==int and op in ('and','or','xor') and policy!=POL[0]:
  g=2*(max(B(x),B(y))+1);iv['w']+=g-iv['price']['gamma'];iv['price']['gamma']=g
 def rename(v):
  if type(v)==list:
   if len(v)==2 and v[0]=='formed' and isinstance(v[1],int) and v[1] in (1,2,3):return ['formed',v[1]+offset]
   return [rename(k) for k in v]
  if type(v)==tuple:return tuple(rename(k) for k in v)
  if type(v)==dict:return {k:rename(q) for k,q in v.items()}
  return v
 # Rename only output formation slots; input references inside Stage or evidence may themselves be formed.
 # Construct output IDs separately by role, not by recursively renaming arbitrary references.
 if iv['c']:
  st=iv['stage'];r=iv['result']
  if iv['row'] in ('divmod.short','divmod.funded'):
   q,rem=r[0];iv['result']=(r[0],['formed',offset+3],[(q,['formed',offset+1]),(rem,['formed',offset+2])])
   st['reference']=['formed',offset+3];st['slots']=[['formed',offset+1],['formed',offset+2]]
   for j,z in enumerate(st['natural_stages'],1):z['reference']=['formed',offset+j]
  elif iv['row']=='divmod.zero':
   iv['result']=(r[0],['formed',offset+1],r[2]);st['reference']=['formed',offset+1]
  else:iv['result']=(r[0],['formed',offset+1]);st['reference']=['formed',offset+1]
 return iv
def doc(op,x,y,label,mode='funded',nested=False,variant='both'):
 pool={'x':x};rr='x' if x==y else 'y'
 if rr=='y':pool['y']=y
 sites={'r':['prim',op,['a','b']],'a':['local','d.p'],'b':['literal',rr]}
 d=dict(batch='E4-0429',start=label,context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair'),export='b',program='P',schedule='no-external-interruption',scope='serial-root'),admissions={'h':'x'},pool=pool,builtin_pool=[],declarations=[],offered=['h'],grant={'W':0,'C':0},program={'entry':'d','definitions':{'d':{'parameters':['p'],'root':'r','sites':sites}}},selection=['d','r',1])
 if nested:
  # Two new operations execute left-to-right; outer wrong-kind mul simply consumes the pair and natural.
  sites.update(r=['prim','mul',['u','v']],u=['prim','divmod',['a','b']],v=['prim',op,['c','e']],c=['local','d.p'],e=['literal',rr])
  d['grant']={'W':1000000,'C':1000000};d['selection']=['d','v',1]
  if mode in ('before-quote','hold','commit'):d['context']['schedule']=dict(selection=['d','v',1],after=mode,cause='test')
  return d
 lo=invoice(op,x,y,ref('x',x),ref(rr,y),POL[0]);hi=invoice(op,x,y,ref('x',x),ref(rr,y),POL[1])
 iv=lo if variant=='low' else hi
 w,c=iv['w'],iv['c'];d['grant']={'W':w+3,'C':c}
 if mode=='work':d['grant']['W']-=1
 elif mode=='construction':d['grant']['C']=max(0,c-1)
 elif mode=='both':d['grant']={'W':w+2,'C':max(0,c-1)}
 elif mode=='entry-cut':d['grant']['W']=0
 elif mode=='left-cut':d['grant']['W']=1
 elif mode=='right-cut':d['grant']['W']=2
 elif mode=='certificate':d['grant']={'W':4,'C':0}
 elif mode in ('before-quote','hold','commit','entry-hold','left-commit','right-before-quote'):
  hook,site=(mode,'r') if mode in ('before-quote','hold','commit') else {'entry-hold':('hold','entry'),'left-commit':('commit','a'),'right-before-quote':('before-quote','b')}[mode]
  d['context']['schedule']=dict(selection=['d',site,1],after=hook,cause='test')
 elif mode=='malformed':sites['r'][1]='not-an-operation'
 elif mode=='old-profile':d['context']['descriptors']['profile']='a3b-pair'
 return d
def starts():
 for op,x,y in itertools.product(OPS,range(16),range(16)):yield doc(op,x,y,f'grid-{op}-{x}-{y}')
 for op in OPS:
  for mode in ('work','construction','both','entry-cut','left-cut','right-cut','before-quote','hold','commit','entry-hold','left-commit','right-before-quote','malformed','old-profile'):
   yield doc(op,7,2,f'control-{op}-{mode}',mode)
  for j,(x,y) in enumerate([(1,2**31-1),(2**31-1,1),(2**32,0),(2**32-1,31),(2**63+1,3),(0,1)]):
   if op=='shl' and y>1024:y=127
   yield doc(op,x,y,f'border-{op}-{j}')
  for mode in ('funded','work','hold'):
   y=['case','option',2,1,'x'] if mode=='hold' else ['tuple',['x']]
   yield doc(op,7,y,f'wrong-{op}-{mode}',mode)
  for j,(x,y) in enumerate([(7,2),(1,4),(7,0),(0,1),(31,1)]):
   yield doc(op,x,y,f'sequence-{op}-{j}',nested=True)
 # 196 extras above, 12 more special controls.
 for j,(op,x,y,mode,variant) in enumerate([
 ('and',1,31,'funded','low'),('and',1,31,'work','low'),('or',7,2,'funded','low'),('or',7,2,'work','low'),('xor',7,7,'funded','low'),('xor',7,7,'work','low'),
 ('shl',1,16,'certificate','both'),('shl',3,16,'certificate','both'),('shr',7,1024,'construction','both'),('divmod',7,0,'construction','both'),('divmod',1,4,'construction','both'),('divmod',7,2,'construction','both')]):
  yield doc(op,x,y,f'special-{j}',mode,variant=variant)
# Exact event constructor derived from bound 0415 page-only author model, generalized below.
def render(d,observer,policy):
 if d['context']['descriptors']['profile']!='a4-pair' or d['program']['definitions']['d']['sites']['r'][1] not in OPS:return 2,[],[]
 sites=d['program']['definitions']['d']['sites'];x=d['pool']['x'];rx=ref('x',x)
 initial=[d['grant']['W'],d['grant']['C']];av=initial[:];last=[0,0];n=0;lines=[];formed=0;selected=None;quotes=[]
 sc=dict(d['context'],admitted_input=rx,entry='d',grant=d['grant'],offered=['h'],selection=d['selection'],choices=dict(option=2,order=3,truth=2),meaning_manifest=dict(head_coverage={},possible_effects=[]))
 if any(type(v)==int and v==0 for v in d['pool'].values()):sc['canonical_zero']=Z
 env=dict(batch=d['batch'],start=d['start'],observer=observer);stop=None
 def event(o,t,source,stage=None,frames=(),iv=None,vals=None):
  nonlocal n,last,av,stop,selected
  x,y,rx,ry=vals or (None,None,None,None)
  before=av[:];prefix=n;w=1 if iv is None else iv['w'];c=0 if iv is None else iv['c'];sized=iv and iv['sized'];pair=iv and iv['pair'];after=d['context']['schedule'].get('after') if type(d['context']['schedule'])==dict and d['context']['schedule']['selection']==['d',o,1] else None
  fr=[];holds=[];released=[];terminal={};req=[w,c];defi=[max(0,w-av[0]),max(0,c-av[1])];phase='Commit';p=None
  def sumspent():return [a-b for a,b in zip(initial,av)]
  def host(h):
   ss=dict(**loc(o),visit=1,phase='HostStop',after=after,cause='test',committed_pair=sumspent(),committed_prefix=n,outstanding_at_stop=h)
   if after!='before-quote':ss['scheduled_stage']='after_full_hold' if after=='hold' else 'after_commit'
   return ss
  def refuse(axis,ph):return dict(**loc(o),visit=1,axis=axis,phase=ph,limiting_scope='serial-root')
  if after=='before-quote':stop=host([0,0]);phase='HostStop';req=defi=None
  else:
   q=dict(phase='Quote',requested=[w,None] if sized else req)
   cert=bool(iv and t=='shl' and type(y)==int and type(x)==int and B(y)>=B(av[0])+2)
   if iv:
    q.update(e4_price=iv['price'],operand_headers=[dict(access='operand-header',phase='Quote',position=j,reference=r,contribution=B(v) if type(v)==int else 1,kind='natural' if type(v)==int else 'case' if isinstance(v,list) and v[0]=='case' else 'tuple',**({'width':B(v)} if type(v)==int else {})) for j,v,r in ((1,x,rx),(2,y,ry))])
    if iv.get('far'):q['header_size']=dict(basis='headers',construction=1,size_pass='unreached')
    if cert:q.update(requested=[None,None],e4_price={k:iv['price'][k] for k in ('a','alpha','b','route')})
   fr.append(q);check=dict(phase='PairCheck',work_affordable=w<=av[0],construction_affordable=c<=av[1]) if pair else dict(phase='WorkCheck',affordable=w<=av[0]);fr.append(check)
   if w>av[0] or pair and c>av[1] or cert:
    phase=check['phase'];stop=refuse('work' if w>av[0] or cert else 'construction',phase)
    if sized:
     S=widthset(t,B(x),B(y));D=image(S,av[1]);slo,shi=minmax(S);dlo,dhi=minmax(D)
     symbolic=dict(**loc(o),visit=1,C=av[1],operands=[rx,ry],profile='a4-pair',price_row=iv['row'],expression='max(0,'+expr(t)+'-C)')
     evidence=dict(classification='sufficient' if dhi==0 else 'short' if dlo>0 else 'undetermined',minimum=dlo,exact_width=slo if slo==shi else None,exact_deficit=dlo if dlo==dhi else None,possible_widths=S,deficit_image=D,symbolic_deficit=symbolic)
     req=[w,evidence['exact_width']];defi=[w-av[0],evidence['exact_deficit']]
     if cert:
      aa,bb=B(x),B(y);lo=dict(minus=0,plus=aa,power=bb-1);hi=dict(minus=1,plus=aa,power=bb)
      def transform(z):return 0 if 2**z['power']+z['plus']<=z['minus']+av[1] else dict(z,minus=z['minus']+av[1])
      S=dict(kind='point-interval',point=1,lower=lo,upper=hi) if aa==1 else interval(lo,hi)
      dl,dh=transform(lo),transform(hi);point=max(0,1-av[1])
      D=dict(kind='point-interval',point=point,lower=dl,upper=dh) if aa==1 and point!=dl else interval(dl,dh)
      evidence.update(possible_widths=S,deficit_image=D,minimum=point if aa==1 else dl)
      check['work_certificate']=dict(available=av[0],power=bb-1,row='shl.natural',width=bb,symbolic_deficit=dict(**loc(o),visit=1,W=av[0],operands=[rx,ry],profile='a4-pair',price_row='shl.natural',expression='a+b+R+T+gamma-W'))
      req=[None,None];defi=[None,evidence['exact_deficit']]
     check.update(size_pass='unreached',width_evidence=evidence)
   else:
    if sized:
     holds.append([w,0]);fr.append(dict(phase='WorkHold',pair=[w,0],unreserved=[av[0]-w,av[1]]))
     if not iv['far']:
      z=dict(phase='SizePass',construction=c,digit_ranges=iv['size'])
      if t=='divmod':z['widths']=iv['widths']
      fr.append(z)
     if c>av[1]:
      phase='ConstructionCheck';stop=refuse('construction',phase);released.append([w,0]);fr.extend([dict(phase=phase,affordable=False,deficit=c-av[1]),dict(phase='Release',pair=[w,0])])
    if not stop:
     holds.append([w,c]);fr.append(dict(phase='FullHold',pair=[w,c],unreserved=[av[0]-w,av[1]-c],**({'replaces':[w,0]} if sized else {})))
     if after=='hold':phase='HostStop';stop=host([w,c]);released.append([w,c]);fr.extend([dict(phase='HostStop',after='hold',cause='test',outstanding=[w,c]),dict(phase='Release',pair=[w,c])])
     else:
      n+=1;p=paid(o,n);av=[av[0]-w,av[1]-c];last=[w,c];stage=iv['stage'] if iv else stage;fr.extend([dict(phase='Stage',**stage),dict(phase='Commit',debit=last,paid_event=p,publication=stage)]);terminal['commit']=p
      if after=='commit':stop=host([0,0])
  if stop:terminal['stop']=stop
  line=dict(env,**loc(o),kind='private-event',start_context=sc,activation=None if o=='entry' else 1,visit=1,event=t,source=source,initial=initial,balances_before=before,requested=req,deficits=defi,settled=av,attempted_debit=[w,c] if p else None,debit_attempted=bool(p),event_debit=[w,c] if p else [0,0],latest_debit=last,committed_prefix_before=prefix,committed_prefix_after=n,committed_pair=sumspent(),fragments=fr,holds_reached=holds,holds_released=released,holds_consumed=[[w,c]] if p else [],outstanding=[0,0],held_account=[],pending_arguments=[],request_prefix=[],trail_prefix=[],phase=phase,terminal=terminal)
  if frames:line['pending_primitives']=list(frames)
  if after=='before-quote':line.update(pending_primitives=list(frames),pending_loops=[])
  elif iv:line['primitive']=dict(position_check='unreached',route=iv['row'] if p else 'unreached',result_source=dict(kind=iv['source'],reference=iv['result'][1]) if p else 'unreached')
  if p and d['selection']==['d',o,1]:selected=(last[:],av[:])
  lines.append(copy.deepcopy(line));return p
 event('entry','entry',dict(binder='d.p',handle='h',reference=rx),dict(activation=1,definition='d',bindings=[dict(binder='d.p',bound_by_commit=1,reference=rx)]))
 def compute(o,frames=()):
  nonlocal formed
  if stop:return None
  node=sites[o]
  if node[0] in ('local','literal'):
   k='x' if node[0]=='local' else node[1];v=d['pool'][k];r=ref(k,v)
   src=dict(binder='d.p',bound_by_commit=1,reference=r) if node[0]=='local' else dict(literal=k,reference=r)
   p=event(o,node[0],src,dict(reference=r),frames=frames)
   return None if stop else (v,r,p,None)
  op=node[1];operands=[];values=[]
  for j,child in enumerate(node[2],1):
   frame=dict(**loc(o),activation=1,event=op,position=j,child=child,completed=operands[:])
   res=compute(child,(*frames,frame))
   if stop:return None
   v,r,p,_=res;values.append((v,r));operands.append(dict(position=j,reference=r,site=loc(child),paid_event=p))
  (v,r),(w,s)=values
  iv=invoice(op,v,w,r,s,policy,formed)
  quotes.append(dict(site=o,op=op,x=v,y=w,row=iv['row'],w=iv['w'],c=iv['c'],result=iv['result'][0]))
  p=event(o,op,dict(operands=operands),frames=frames,iv=iv,vals=(v,w,r,s))
  if p and iv['c']:formed+=3 if iv['row'] in ('divmod.funded','divmod.short') else 1
  if stop:return None
  result=iv['result'];return result[0],result[1],p,result[2] if len(result)>2 else None
 result=compute('r')
 projection=dict(public_actions=[],later_readable_state={});access=[]
 def ac(k,r,**extra):access.append(dict(access=k,phase='Projection',observer=observer,reference=r,**extra))
 if stop:projection['stop']={k:stop[k] for k in ('axis','cause') if k in stop}
 else:
  v,rr,_,parts=result
  if v=='none':
   projection['result']='option.0(⟨⟩)';ac('construction-header',rr);ac('construction-slot',rr,position=1,obtained_reference=E);ac('construction-header',E)
  elif type(v)==tuple:
   projection['result']='⟨'+','.join(map(str,v))+'⟩';ac('construction-header',rr)
   for i,(z,zr) in enumerate(parts,1):ac('construction-slot',rr,position=i,obtained_reference=zr);ac('natural-payload',zr)
  else:projection['result']=v;ac('natural-payload',rr)
 if observer=='linked-exact':
  debit,available=selected or ([0,0],av)
  projection.update(selected_debit=debit,available=available)
 lines.append(dict(env,kind='public-projection',projection=projection,private_projection_accesses=access));return 0,lines,quotes
def main():
 p=pathlib.Path(sys.argv[1]);p.mkdir(exist_ok=True,parents=True)
 docs=list(starts());assert len(docs)==2000,len(docs)
 with (p/'records.jsonl').open('wb') as f,(p/'prices.jsonl').open('wb') as g,(p/'starts.jsonl').open('wb') as h:
  for d in docs:
   h.write(canon(d))
   for policy in POL:
    for observer in ('ordinary','linked-exact'):
     rc,records,quotes=render(d,observer,policy);raw=b''.join(canon(x) for x in records)
     f.write(canon(dict(start=d['start'],document_sha256=sha(canon(d)),policy=policy,observer=observer,exit=rc,bytes=len(raw),sha256=sha(raw),records=records)))
     if observer=='ordinary':g.write(canon(dict(start=d['start'],policy=policy,quotes=quotes)))
if __name__=='__main__':main()
