import json,copy
def P(d,o,a,k,v=1): return dict(definition=d,occurrence=o,site=d+'.'+o,activation=a,commit_ordinal=k,visit=v)
def pl(d,o): return dict(definition=d,occurrence=o,site=d+'.'+o)
def op(pos,ref,paid): return dict(position=pos,reference=ref,paid_event=paid,site=pl(paid['definition'],paid['occurrence']))
class Run:
  def __init__(s,n,obs,head,eff):
    s.d=json.load(open(f'starts/{n}.json'));s.n=n;s.obs=obs;s.L=[]
    g=s.d['grant'];s.init=[g['W'],g['C']];s.bal=s.init[:];s.k=0;s.sum=[0,0];s.last=[0,0]
    s.sc=dict(s.d['context'],admitted_input='x',choices=dict(option=2,order=3,truth=2),entry='d',grant=g,
      meaning_manifest=dict(head_coverage=head,possible_effects=eff),offered=['h'],selection=s.d['selection'])
    s.base=dict(batch=s.d['batch'],start=s.d['start'],observer=obs)
  def ev(s,d,o,act,event,source,frags,req,defi=[0,0],commit=True,phase='Commit',hr=[],rel=[],stop=None,pa=[],pc=None,pp=None,prim=None):
    b=s.bal[:];k0=s.k
    if commit:
      s.k+=1;s.bal=[b[0]-req[0],b[1]-req[1]];s.sum=[s.sum[0]+req[0],s.sum[1]+req[1]];s.last=req
    x=dict(s.base,kind='private-event',start_context=s.sc,**pl(d,o),visit=1,activation=act,event=event,source=source,
     initial=s.init,balances_before=b,requested=req,deficits=defi,settled=s.bal[:],attempted_debit=req if commit else None,
     debit_attempted=commit,event_debit=req if commit else [0,0],latest_debit=s.last,committed_prefix_before=k0,
     committed_prefix_after=s.k,committed_pair=s.sum[:],fragments=frags,holds_reached=hr,holds_released=rel,
     holds_consumed=[req] if commit else [],outstanding=[0,0],held_account=[],request_prefix=[],trail_prefix=[],
     pending_arguments=pa,phase=phase,terminal={'commit':P(d,o,act or 1,s.k)} if commit else {'stop':stop})
    if pc:x['pending_construction']=pc
    if pp:x['pending_primitives']=pp
    if prim:x['primitive']=prim
    s.L.append(x)
  def paid(s,d,o,act,event,source,w,c,stage,qx={},pair=False,**kw):
    u=[s.bal[0]-w,s.bal[1]-c]
    q=dict(phase='Quote',requested=[w,c],**qx)
    ch=dict(phase='PairCheck',work_affordable=True,construction_affordable=True) if pair else dict(phase='WorkCheck',affordable=True)
    fr=[q,ch,dict(phase='FullHold',pair=[w,c],unreserved=u),dict(stage,phase='Stage'),
        dict(phase='Commit',debit=[w,c],paid_event=P(d,o,act or 1,s.k+1),publication=stage)]
    s.ev(d,o,act,event,source,fr,[w,c],hr=[[w,c]],**kw)
  def entry(s):
    s.paid('d','entry',None,'entry',dict(binder='d.p',handle='h',reference='x'),1,0,
      dict(activation=1,definition='d',bindings=[dict(binder='d.p',bound_by_commit=1,reference='x')]))
  def loc(s,o,**kw): s.paid('d',o,1,'local',dict(binder='d.p',bound_by_commit=1,reference='x'),1,0,dict(reference='x'),**kw)
  def lit(s,d,o,act,**kw): s.paid(d,o,act,'literal',dict(literal='y',reference='y'),1,0,dict(reference='y'),**kw)
  def proj(s,p,acc): s.L.append(dict(s.base,kind='public-projection',projection=dict(p,public_actions=[],later_readable_state={}),private_projection_accesses=acc))
  def out(s):
    with open(f'answers/{s.n}.jsonl','w',newline='',encoding='utf-8') as f:
      for x in s.L:f.write(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n')
    for x in s.L:
      if x['kind']=='private-event':print(s.n,x['site'],x['event'],x['requested'],x['deficits'],x['phase'],x['balances_before'],x['settled'],x['committed_pair'])
      else: print(s.n,x['kind'],x.get('projection'))
def hdr(pos,ref,kind,h):
  r=dict(access='operand-header',phase='Quote',position=pos,reference=ref,contribution=h,kind=kind)
  if kind=='natural':r['width']=h
  return r
N=['builtin','none'];E=['builtin','empty-tuple']
# 21
r=Run(21,'ordinary',{'f':'coverage-unestablished'},['unmatched-call'])
def fr(o,ch,pos,comp,**k): return dict(pl('d',o),activation=1,child=ch,position=pos,completed=comp,**k)
r.entry()
cf=[fr('c','n',1,[],target='f')]
r.loc('a',pa=cf,pp=[fr('n','t',1,[],event='divmod')],pc=[fr('t','a',1,[],event='tuple',contribution_reads=[])])
t=['formed',1]
r.paid('d','t',1,'tuple',dict(operands=[op(1,'x',P('d','a',1,2))]),3,2,dict(header=dict(kind='tuple',arity=1),reference=t,slots=['x']),
  qx=dict(arity=1,contribution_reads=[dict(access='argument-contribution',phase='OperandObtained',position=1,reference='x',contribution=1)]),
  pair=True,pa=cf,pp=[fr('n','t',1,[],event='divmod')])
o1=op(1,t,P('d','t',1,3))
r.lit('d','z',1,pa=cf,pp=[fr('n','z',2,[o1],event='divmod')])
r.paid('d','n',1,'divmod',dict(operands=[o1,op(2,'y',P('d','z',1,4))]),5,0,dict(construction=0,reference=N),
  qx=dict(e4_price=dict(R=0,T=0,alpha=4,contributions=[1,3],gamma=1,route='divmod.wrong-kind'),operand_headers=[hdr(1,t,'tuple',1),hdr(2,'y','natural',3)]),
  pa=cf,prim=dict(position_check='unreached',result_source=dict(kind='admitted-none',reference=N),route='divmod.wrong-kind'))
arg=[dict(position=1,reference=N,paid_event=P('d','n',1,5))]
r.paid('d','c',1,'call',dict(child_sites=['n'],formals=['f.q'],target='f'),1,0,
  dict(activation=2,definition='f',bindings=[dict(binder='f.q',bound_by_commit=6,reference=N)]),qx=dict(prepayment=arg))
def ma(a,dep,ref,**k):return dict(access=a,phase='RuleSelection',parameter_position=1,payload_depth=dep,reference=ref,**k)
r.L.append(dict(r.base,kind='private-structure',start_context=r.sc,transition='rule-selection',available=r.bal[:],committed_prefix=6,activation=1,**pl('d','c'),
  visit=1,target='f',phase='RuleSelection',ready_arguments=arg,selection='matched',callee_activation=2,call_commit_ordinal=6,rejected=[],
  selected=dict(rule=0,body=pl('f','r'),substitution=[],accesses=[
   ma('pattern-header',0,N,header=dict(kind='case',choice='option',count=2,alternative=0)),
   ma('pattern-payload-reference',0,N,obtained_reference=E),
   ma('empty-payload-header',1,E,header=dict(kind='tuple',arity=0))])))
r.lit('f','r',2)
r.proj(dict(result=6),[dict(access='natural-payload',phase='Projection',observer='ordinary',reference='y')])
r.out()
# 22
UN=dict(position_check='unreached',result_source='unreached',route='unreached')
def two(r,n,ev):
  r.entry(); r.loc('a',pp=[fr(n,'a',1,[],event=ev)])
  o1=op(1,'x',P('d','a',1,2)); r.lit('d','b',1,pp=[fr(n,'b',2,[o1],event=ev)])
  return dict(operands=[o1,op(2,'y',P('d','b',1,3))])
r=Run(22,'ordinary',{},[])
src=two(r,'m','mul')
r.ev('d','m',1,'mul',src,[
 dict(phase='Quote',requested=[54,None],e4_price=dict(R=4,T=32,a=1,alpha=4,b=3,gamma=14,p=4,route='mul.natural'),
   operand_headers=[hdr(1,'x','natural',1),hdr(2,'y','natural',3)]),
 dict(phase='WorkCheck',affordable=False,size_pass='unreached',width_evidence=dict(classification='undetermined',
   deficit_image=dict(kind='set',members=[0,1]),exact_deficit=None,exact_width=None,minimum=0,possible_widths=dict(kind='set',members=[1,3]),
   symbolic_deficit=dict(pl('d','m'),C=2,expression='max(0,bits(left*right)-C)',operands=['x','y'],price_row='mul.natural',profile='a4-pair',visit=1)))],
 [54,None],[17,None],False,'WorkCheck',stop=dict(pl('d','m'),axis='work',limiting_scope='serial-root',phase='WorkCheck',visit=1),prim=UN)
r.proj(dict(stop=dict(axis='work')),[]); r.out()
open('answers/23.jsonl','w').close()
# 24
r=Run(24,'linked-exact',{},[])
src=two(r,'n','divmod')
w,c=156,9; assert w==5+3+9+44+(8+2*3*13+6+3)
rg=lambda f,l,p,ref,s:dict(first=f,last=l,position=p,reference=ref,sweep=s)
r.ev('d','n',1,'divmod',src,[
 dict(phase='Quote',requested=[w,None],e4_price=dict(K=3,L=3,R=9,T=44,a=5,alpha=8,b=3,gamma=95,p=5,route='divmod.funded',
   divisor_classification=dict(classification='positive',method='validated-width',reference='y')),
   operand_headers=[hdr(1,'x','natural',5),hdr(2,'y','natural',3)]),
 dict(phase='WorkCheck',affordable=True),dict(phase='WorkHold',pair=[w,0],unreserved=[241,30]),
 dict(phase='SizePass',construction=9,widths=dict(quotient=3,remainder=3),digit_ranges=[rg(4,0,1,'x','dividend'),rg(2,0,2,'y','compare'),rg(0,2,2,'y','subtract')]),
 dict(phase='FullHold',pair=[w,c],replaces=[w,0],unreserved=[241,21]),
 dict(phase='HostStop',after='hold',cause='power',outstanding=[w,c]),dict(phase='Release',pair=[w,c])],
 [w,c],[0,0],False,'HostStop',hr=[[w,0],[w,c]],rel=[[w,c]],prim=UN,
 stop=dict(pl('d','n'),after='hold',cause='power',committed_pair=[3,0],committed_prefix=3,outstanding_at_stop=[w,c],phase='HostStop',scheduled_stage='after_full_hold',visit=1))
r.proj(dict(stop=dict(cause='power'),available=[397,30],selected_debit=[0,0]),[]); r.out()
