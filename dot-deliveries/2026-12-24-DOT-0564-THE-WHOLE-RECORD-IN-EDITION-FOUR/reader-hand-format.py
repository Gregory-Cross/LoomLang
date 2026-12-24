"""Canonical JSON serialization of independent, hand-derived p0..p4 first ten lines.
No C parser, source AST, evaluator, compiler, or author's printer/results. Arithmetic
values, widths, prices, digit ranges are explicitly transcribed from reader-review.md.
Only common field repetition, array references, balance subtraction, and hashing automated.
"""
import hashlib,json
# (pool, y,l1,l2,l3, primary op, primary result, a,b,R,p,T,gamma,w,c)
P=[
 ([3,2,1], 'v1','v1','v2','v0','mul',6,2,2,4,4,36,12,56,3),
 ([13,3,2,1], 'v1','v2','v3','v1','divmod',(4,1),4,2,8,5,46,25,85,7),
 ([1,4,2,3], 'v1','v2','v0','v3','shl',16,1,3,8,5,20,11,43,5),
 ([40,3,2,1], 'v1','v2','v3','v1','shr',5,6,2,4,5,20,6,38,3),
 ([13,6,2,1,3], 'v1','v2','v3','v4','and',4,4,3,3,5,20,4,34,3)
]
def ref(k):return ["formed",k]
def place(site):return dict(definition='d',occurrence=site,site='d.'+site)
def paid(site,k):return dict(place(site),activation=1,commit_ordinal=k,visit=1)
def operand(site,k,r,pos):return dict(site=place(site),position=pos,reference=r,paid_event=paid(site,k))
def contribution(r,h,pos):return dict(access='argument-contribution',contribution=h,phase='OperandObtained',position=pos,reference=r)
def frame(site,event,child,pos,completed,cr=None):
 x=dict(place(site),activation=1,child=child,position=pos,completed=completed,event=event)
 if cr is not None:x['contribution_reads']=cr
 return x
def digit(r,pos,first,last,sweep):return dict(first=first,last=last,position=pos,reference=r,sweep=sweep)
def header(r,pos,w):return dict(access='operand-header',contribution=w,kind='natural',phase='Quote',position=pos,reference=r,width=w)
def stageNatural(r,value,width,binary,digits):return dict(binary_digits=binary,digit_ranges=digits,natural=value,reference=r,width=width)
def serialize(o):return (json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode()
for run,(pool,y,l1,l2,l3,op,result,a,b,R,p,T,gamma,w,c) in enumerate(P):
 name='p'+str(run)
 ctx=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair'),export='b',program='P',schedule='no-external-interruption',scope='serial-root',admitted_input='v0',choices=dict(option=2,order=3,truth=2),entry='d',grant=dict(W=100000,C=10000),meaning_manifest=dict(head_coverage={},possible_effects=[]),offered=['h'],selection=['d','p0',1])
 # names and widths of the hand-derived formed values.
 k0=3 if op=='divmod' else 1
 r0=ref(k0);r1=ref(k0+1);r2=ref(k0+2);r3=ref(k0+3)
 h0=1 if op=='divmod' else c
 xarg=operand('x',2,'v0',1); yarg=operand('y',3,y,2)
 arg0=operand('p0',4,r0,1);arg1=operand('p1',7,r1,1)
 l1arg=operand('l1',5,l1,1);l2arg=operand('l2',6,l2,2);l3arg=operand('l3',8,l3,2)
 arg2=operand('p2',9,r2,2)
 root0=frame('root','tuple','p0',1,[],[])
 root1=frame('root','tuple','p2',2,[arg0],[contribution(r0,h0,1)])
 prePrim0x=frame('p0',op,'x',1,[])
 prePrim0y=frame('p0',op,'y',2,[xarg])
 prePrim2a=frame('p2','or','p1',1,[])
 prePrim2b=frame('p2','or','l3',2,[arg1])
 prePrim1a=frame('p1','mul','l1',1,[])
 prePrim1b=frame('p1','mul','l2',2,[l1arg])
 events=[]
 # label, event, cost, source, publication, pending construction, pending primitives, quote additions, sizepass, primitive
 def simple(site,event,source,pub,pc,pp):events.append((site,event,(1,0),source,pub,pc,pp,{},None,None))
 simple('entry','entry',dict(binder='d.p',handle='h',reference='v0'),dict(activation=1,bindings=[dict(binder='d.p',bound_by_commit=1,reference='v0')],definition='d'),[],[])
 simple('x','local',dict(binder='d.p',bound_by_commit=1,reference='v0'),dict(reference='v0'),[root0],[prePrim0x])
 simple('y','literal',dict(literal=y,reference=y),dict(reference=y),[root0],[prePrim0y])
 price=dict(R=R,T=T,a=a,alpha=a+b,b=b,gamma=gamma,p=p,route=op+('.funded' if op=='divmod' else '.natural'))
 ranges=[];emission=[]
 if op=='mul':
  ranges=[digit('v0',1,0,1,'column'),digit(y,2,0,1,'column')]
  pub=stageNatural(r0,6,3,'110',[])
 elif op=='divmod':
  price.update(K=3,divisor_classification=dict(classification='positive',method='validated-width',reference=y))
  ranges=[digit('v0',1,3,0,'dividend'),digit(y,2,0,1,'divisor')]
  pub=dict(construction=7,digit_ranges=[],header=dict(arity=2,kind='tuple'),natural_stages=[dict(binary_digits='100',natural=4,reference=ref(1),role='quotient',width=3),dict(binary_digits='1',natural=1,reference=ref(2),role='remainder',width=1)],reference=r0,slots=[ref(1),ref(2)],widths=dict(quotient=3,remainder=1))
 elif op=='shl':
  ranges=[digit(y,2,2,0,'amount')];emission=[digit('v0',1,0,0,'copy')]
  pub=stageNatural(r0,16,5,'10000',emission)
 elif op=='shr':
  ranges=[digit(y,2,1,0,'amount')];emission=[digit('v0',1,3,5,'copy')]
  pub=stageNatural(r0,5,3,'101',emission)
 elif op=='and':
  ranges=[digit('v0',1,2,2,'column'),digit(y,2,2,2,'column')]
  emission=[digit('v0',1,0,2,'column'),digit(y,2,0,2,'column')]
  pub=stageNatural(r0,4,3,'100',emission)
 sp=dict(construction=c,digit_ranges=ranges,phase='SizePass')
 if op=='divmod':sp.update(widths=dict(quotient=3,remainder=1))
 prim=dict(position_check='unreached',result_source=dict(kind={'mul':'constructed-product','divmod':'formed-tuple','shl':'constructed-shift','shr':'constructed-shift','and':'constructed-bits'}[op],reference=r0),route=price['route'])
 events.append(('p0',op,(w,c),dict(operands=[xarg,yarg]),pub,[root0],[],dict(e4_price=price,operand_headers=[header('v0',1,a),header(y,2,b)]),sp,prim))
 simple('l1','literal',dict(literal=l1,reference=l1),dict(reference=l1),[root1],[prePrim2a,prePrim1a])
 simple('l2','literal',dict(literal=l2,reference=l2),dict(reference=l2),[root1],[prePrim2a,prePrim1b])
 price1=dict(R=3,T=35,a=2,alpha=3,b=1,gamma=8,p=4,route='mul.natural')
 pub1=stageNatural(r1,2,2,'10',[])
 sp1=dict(construction=2,digit_ranges=[digit(l1,1,0,1,'column'),digit(l2,2,0,0,'column')],phase='SizePass')
 prim1=dict(position_check='unreached',result_source=dict(kind='constructed-product',reference=r1),route='mul.natural')
 events.append(('p1','mul',(49,2),dict(operands=[l1arg,l2arg]),pub1,[root1],[prePrim2a],dict(e4_price=price1,operand_headers=[header(l1,1,2),header(l2,2,1)]),sp1,prim1))
 simple('l3','literal',dict(literal=l3,reference=l3),dict(reference=l3),[root1],[prePrim2b])
 price2=dict(R=2,T=16,a=2,alpha=4,b=2,gamma=3,p=4,route='or.natural')
 pub2=stageNatural(r2,3,2,'11',[digit(r1,1,0,1,'column'),digit(l3,2,0,1,'column')])
 sp2=dict(construction=2,digit_ranges=[digit(r1,1,1,1,'column'),digit(l3,2,1,1,'column')],phase='SizePass')
 prim2=dict(position_check='unreached',result_source=dict(kind='constructed-bits',reference=r2),route='or.natural')
 events.append(('p2','or',(25,2),dict(operands=[arg1,l3arg]),pub2,[root1],[],dict(e4_price=price2,operand_headers=[header(r1,1,2),header(l3,2,2)]),sp2,prim2))
 pub3=dict(header=dict(arity=2,kind='tuple'),reference=r3,slots=[r0,r2])
 events.append(('root','tuple',(h0+5,3),dict(operands=[arg0,arg2]),pub3,[],[],dict(arity=2,contribution_reads=[contribution(r0,h0,1),contribution(r2,2,2)]),None,None))
 W=100000;C=10000; raw=[]
 for k,(site,event,cost,source,pub,pc,pp,quote,sp,prim) in enumerate(events,1):
  w,c=cost;pair=[w,c];before=[W,C];W-=w;C-=c;after=[W,C];beforePrefix=k-1
  fragments=[dict(quote,phase='Quote',requested=[w,None] if sp else pair)]
  holds=[]
  if event=='tuple':fragments.append(dict(construction_affordable=True,phase='PairCheck',work_affordable=True))
  else:fragments.append(dict(affordable=True,phase='WorkCheck'))
  if sp:
   fragments.append(dict(pair=[w,0],phase='WorkHold',unreserved=[W,C+c]));fragments.append(sp);holds.append([w,0])
   fragments.append(dict(pair=pair,phase='FullHold',replaces=[w,0],unreserved=after))
  else:fragments.append(dict(pair=pair,phase='FullHold',unreserved=after))
  holds.append(pair); pe=paid(site,k)
  fragments += [dict(pub,phase='Stage'),dict(debit=pair,paid_event=pe,phase='Commit',publication=pub)]
  rec=dict(activation=None if event=='entry' else 1,attempted_debit=pair,balances_before=before,batch='Dot564',committed_pair=[100000-W,10000-C],committed_prefix_after=k,committed_prefix_before=beforePrefix,debit_attempted=True,deficits=[0,0],definition='d',event=event,event_debit=pair,fragments=fragments,held_account=[],holds_consumed=[pair],holds_reached=holds,holds_released=[],initial=[100000,10000],kind='private-event',latest_debit=pair,observer='ordinary',occurrence=site,outstanding=[0,0],pending_arguments=[],phase='Commit',request_prefix=[],requested=pair,settled=after,site='d.'+site,source=source,start=name,start_context=ctx,terminal=dict(commit=pe),trail_prefix=[],visit=1)
  if pc:rec['pending_construction']=pc
  if pp:rec['pending_primitives']=pp
  if prim:rec['primitive']=prim
  bline=serialize(rec);raw.append(bline)
  print(name,k,site,len(bline),hashlib.sha256(bline).hexdigest(),pair,rec['committed_pair'])
 print(name,'first10',sum(map(len,raw)),hashlib.sha256(b''.join(raw)).hexdigest())
