"""Author's proposed E4 records for the finite one-binary-event test family only."""
import json,pathlib,copy
B=lambda n:max(1,n.bit_length())
def loc(o):return dict(definition='d',occurrence=o,site='d.'+o)
def paid(o,i):return dict(**loc(o),visit=1,activation=1,commit_ordinal=i)
Z=['canonical','natural-zero'];N=['builtin','none'];E=['builtin','empty-tuple']
def ref(k,v):return Z if type(v)==int and not v else k
def rng(pos,l,h,s,r):return dict(position=pos,first=l,last=h,sweep=s,reference=r)
def interval(l,h):return dict(kind='interval',lower=l,upper=h)
def setv(*v):return dict(kind='set',members=sorted(set(v)))
def widthset(op,a,b):
 m=max(a,b);t=min(a,b)
 if op=='mul':return setv(1,m) if t==1 else setv(a+b-1,a+b)
 if op=='divmod':return interval(a+4,a+4) if b==1 else interval(5,a+4)
 L=0 if b==1 else 2**(b-1);U=2**b-1
 if op=='shl':return interval(a+L,a+U) if a>=2 else interval(1,2) if b==1 else dict(kind='point-interval',point=1,lower=1+L,upper=1+U)
 if op=='shr':return interval(1,1) if b>B(a) else interval(max(1,a-U),max(1,a-L))
 if op=='and':return setv(a) if a==b else interval(1,t)
 if op=='or':return setv(m)
 if op=='xor':return setv(m) if a!=b else interval(1,max(1,a-1))
def minmax(s):return (min(s['members']),max(s['members'])) if s['kind']=='set' else (s.get('point',s['lower']),s['upper'])
def image(s,C):
 f=lambda n:max(0,n-C)
 if s['kind']=='set':return setv(*(f(n) for n in s['members']))
 l,h=f(s['lower']),f(s['upper'])
 if s['kind']=='point-interval' and f(s['point'])!=l:return dict(kind='point-interval',point=f(s['point']),lower=l,upper=h)
 return interval(l,h)
def expr(op):return {'mul':'bits(left*right)','divmod':'3+bits(quotient)+bits(remainder)','shl':'bits(left<<right)','shr':'bits(left>>right)','and':'bits(left&right)','or':'bits(left|right)','xor':'bits(left^right)'}[op]
def invoice(op,x,y,rx,ry):
 h=[B(v) if type(v)==int else 1 for v in (x,y)];a,b=h;m=max(h);p=B(2*(a+b+2));row=op+'.natural';sized=True;pair=False
 if type(x)!=int or type(y)!=int:
  row=op+'.wrong-kind';return dict(row=row,w=sum(h)+1,c=0,sized=False,pair=False,price=dict(route=row,R=0,T=0,alpha=sum(h),contributions=h,gamma=1),stage=dict(construction=0,reference=N),result=('none',N),source='admitted-none')
 size=[];emit=[];routetype='constructed-bits';k=b<=B(a)
 if op=='mul':R=a+b;T=8*p;g=2*(a*b+R);n=x*y;routetype='constructed-product'
 elif op=='divmod':
  if y==0:row='divmod.zero';R=3;T=0;g=1;n=(0,x);sized=False;pair=True
  elif a<b:row='divmod.short';R=a+4;T=8*p;g=2*R;n=(0,x);sized=False;pair=True
  else:
   row='divmod.funded';R=a+4;T=b+1+8*p;g=2*(b+1)+2*(a-b+1)*(3*(b+1)+1)+2*b+3;n=divmod(x,y)
  routetype='formed-tuple'
 elif op=='shl':R=a+2**b-1;p=B(2*(R+2));T=4*p;g=b+1+R;n=x<<y;routetype='constructed-shift'
 elif op=='shr':R=max(1,a-(0 if b==1 else 2**(b-1))) if k else 1;p=B(2*(a+2));T=4*p;g=b+R if k else 1;n=x>>y;routetype='constructed-shift'
 else:
  R=min(h) if op=='and' else m;T=4*p;g=R+1;n={'and':x&y,'or':x|y,'xor':x^y}[op]
 w=a+b+R+T+g
 price=dict(route=row,R=R,T=T,a=a,b=b,alpha=a+b,gamma=g,p=p)
 if op=='divmod':
  price['divisor_classification']=dict(classification='zero' if y==0 else 'positive',method='validated-width' if b>=2 else 'zero-mark',reference=ry)
  if y!=0:price.update(K=max(1,a-b+1),L=min(a,b))
  q,r=n;c=3 if y==0 else 3+B(q)+B(r);widths=dict(quotient=B(q),remainder=B(r))
  if y==0:
   v=['formed',1];stage=dict(construction=3,header=dict(kind='tuple',arity=2),reference=v,slot_origins=[dict(reference=Z,source='descriptor-canonical-zero'),dict(reference=rx,source='obtained-dividend')],slots=[Z,rx]);result=(n,v,[(q,Z),(r,rx)])
  else:
   if row=='divmod.short':emit=[rng(1,a-1,0,'remainder-emission',rx)]
   else:
    size=[rng(1,a-1,0,'dividend',rx),rng(2,b-1,0,'compare',ry)]+([rng(2,0,b-1,'subtract',ry)] if q else []);emit=size[:]
   v=['formed',3];qs=['formed',1];rs=['formed',2]
   stage=dict(construction=c,digit_ranges=emit,header=dict(kind='tuple',arity=2),natural_stages=[dict(binary_digits=bin(z)[2:],natural=z,reference=rr,role=role,width=B(z)) for z,rr,role in ((q,qs,'quotient'),(r,rs,'remainder'))],reference=v,slots=[qs,rs],widths=widths);result=(n,v,[(q,qs),(r,rs)])
 else:
  c=B(n);v=['formed',1];result=(n,v)
  if op=='mul':
   size=[rng(1,0,a-1,'column',rx),rng(2,0,b-1,'column',ry)];emit=[rng(1,0,min(a,c)-1,'column',rx),rng(2,0,min(b,c)-1,'column',ry)]
  elif op=='shl':size=[rng(2,b-1,0,'amount',ry)]+([rng(1,0,0,'zero-test',rx)] if a==1 else []);emit=[rng(1,0,a-1,'copy',rx)] if x else []
  elif op=='shr':size=[rng(2,b-1,0,'amount',ry)] if k else [];emit=[rng(1,y,a-1,'copy',rx)] if y<a else []
  else:
   size=[rng(j,min(R,vw)-1,c-1,'column',rr) for j,vw,rr in ((1,a,rx),(2,b,ry)) if min(R,vw)>=c];emit=[rng(j,0,min(c,vw)-1,'column',rr) for j,vw,rr in ((1,a,rx),(2,b,ry))]
  stage=dict(binary_digits=bin(n)[2:],digit_ranges=emit,natural=n,reference=v,width=c)
 return dict(row=row,w=w,c=c,sized=sized,pair=pair,price=price,size=size,stage=stage,result=result,source=routetype,far=op=='shr' and not k,widths=widths if op=='divmod' and y else None)
def render(d,observer):
 op=d['program']['definitions']['d']['sites']['r'][1];x=d['pool']['x'];y=d['pool'].get('y',x);rx=ref('x',x);ry=rx if 'y' not in d['pool'] else ref('y',y)
 initial=[d['grant']['W'],d['grant']['C']];av=initial[:];last=[0,0];n=0;lines=[]
 sc=dict(d['context'],admitted_input=rx,entry='d',grant=d['grant'],offered=['h'],selection=d['selection'],choices=dict(option=2,order=3,truth=2),meaning_manifest=dict(head_coverage={},possible_effects=[]))
 if any(type(v)==int and v==0 for v in d['pool'].values()):sc['canonical_zero']=Z
 env=dict(batch=d['batch'],start=d['start'],observer=observer);stop=None
 def event(o,t,source,stage=None,frame=None,iv=None):
  nonlocal n,last,av,stop
  before=av[:];prefix=n;w=1 if iv is None else iv['w'];c=0 if iv is None else iv['c'];sized=iv and iv['sized'];pair=iv and iv['pair'];after=d['context']['schedule'].get('after') if o=='r' and type(d['context']['schedule'])==dict else None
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
    q.update(e4_price=iv['price'],operand_headers=[dict(access='operand-header',phase='Quote',position=j,reference=r,contribution=B(v) if type(v)==int else 1,kind='natural' if type(v)==int else 'tuple',**({'width':B(v)} if type(v)==int else {})) for j,v,r in ((1,x,rx),(2,y,ry))])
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
  if frame:line['pending_primitives']=[frame]
  if after=='before-quote':line.update(pending_primitives=[],pending_loops=[])
  elif iv:line['primitive']=dict(position_check='unreached',route=iv['row'] if p else 'unreached',result_source=dict(kind=iv['source'],reference=iv['result'][1]) if p else 'unreached')
  lines.append(copy.deepcopy(line));return p
 event('entry','entry',dict(binder='d.p',handle='h',reference=rx),dict(activation=1,definition='d',bindings=[dict(binder='d.p',bound_by_commit=1,reference=rx)]))
 operands=[]
 for j,o,v,r in ((1,'a',x,rx),(2,'b',y,ry)):
  frame=dict(**loc('r'),activation=1,event=op,position=j,child=o,completed=operands[:])
  p=event(o,'local' if j==1 else 'literal',dict(binder='d.p',bound_by_commit=1,reference=r) if j==1 else dict(literal='y' if 'y'in d['pool'] else 'x',reference=r),dict(reference=r),frame=frame)
  operands.append(dict(position=j,reference=r,site=loc(o),paid_event=p))
 iv=invoice(op,x,y,rx,ry);p=event('r',op,dict(operands=operands),iv=iv)
 projection=dict(public_actions=[],later_readable_state={});access=[]
 def ac(k,r,**extra):access.append(dict(access=k,phase='Projection',observer=observer,reference=r,**extra))
 if stop:projection['stop']={k:stop[k] for k in ('axis','cause') if k in stop}
 else:
  r=iv['result'];v,rr=r[:2]
  if v=='none':
   projection['result']='option.0(⟨⟩)';ac('construction-header',rr);ac('construction-slot',rr,position=1,obtained_reference=E);ac('construction-header',E)
  elif type(v)==tuple:
   projection['result']='⟨'+','.join(map(str,v))+'⟩';ac('construction-header',rr)
   for i,(z,zr) in enumerate(r[2],1):ac('construction-slot',rr,position=i,obtained_reference=zr);ac('natural-payload',zr)
  else:projection['result']=v;ac('natural-payload',rr)
 if observer=='linked-exact':projection.update(selected_debit=last if p else [0,0],available=av)
 lines.append(dict(env,kind='public-projection',projection=projection,private_projection_accesses=access));return lines
