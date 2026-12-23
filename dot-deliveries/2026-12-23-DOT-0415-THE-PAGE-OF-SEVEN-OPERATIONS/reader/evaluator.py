"""Independent obtained-operand model of E4 (page-only interpretation).

Input to event(): op, two Value objects, balances remaining, optional metadata.
No document reader, pre-entry screen, evaluator of child/call/control forms,
or compiled qualification. All integers are Python exact naturals.
"""
from dataclasses import dataclass, field
import json
from typing import Any
import sys
if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

@dataclass(frozen=True)
class Value:
    kind: str
    reference: Any
    natural: int | None = None
    children: tuple = ()
    choice: str | None = None
    alternative: int | None = None

ZERO = Value('natural', ['canonical','natural-zero'], 0)
EMPTY = Value('tuple', ['builtin','empty-tuple'])
NONE = Value('case', ['builtin','none'], children=(EMPTY,), choice='option',alternative=0)
def bits(n): return max(1,n.bit_length())
def h(v): return bits(v.natural) if v.kind == 'natural' else 1
def nat(n,ref): return Value('natural',ref,n)
def formed(n): return ['formed',n]
def phase(name,**data): return dict(phase=name,**data)
def interval(lo,hi): return dict(kind='interval',lower=lo,upper=hi)
def points(*values): return dict(kind='set',members=sorted(set(values)))
def point_interval(p,lo,hi): return dict(kind='point-interval',point=p,lower=lo,upper=hi)
def power(i,plus,minus=0): return dict(power=i,plus=plus,minus=minus)
def symbolic_positive(x):
    if type(x) is int: return x > 0
    z=x['minus']-x['plus']
    return z<0 or x['power'] >= z.bit_length()
def subtract_floor(x,C):
    if type(x) is int:return max(0,x-C)
    y=dict(x,minus=x['minus']+C)
    return y if symbolic_positive(y) else 0
def bounds(s):
    if s['kind']=='set':return s['members'][0],s['members'][-1]
    return s.get('point',s['lower']),s['upper']
def image(s,C):
    f=lambda x:subtract_floor(x,C)
    if s['kind']=='set':return points(*(f(x) for x in s['members']))
    lo,hi=f(s['lower']),f(s['upper'])
    if s['kind']=='interval':return interval(lo,hi)
    p=f(s['point'])
    return interval(lo,hi) if p==lo else point_interval(p,lo,hi)
def unique(s):
    lo,hi=bounds(s)
    return lo if lo==hi and type(lo) is int else None
def size_set(op,a,b,R,far=False,cert=False):
    m=max(a,b)
    if op=='mul':return points(1,m) if min(a,b)==1 else points(a+b-1,a+b)
    if op=='divmod':return interval(a+4,a+4) if b==1 else interval(5,R)
    if op=='shl':
        L=0 if b==1 else (power(b-1,a if a>=2 else 1) if cert else 2**(b-1))
        U=power(b,a if a>=2 else 1,1) if cert else 2**b-1
        if a==1 and b==1:return interval(1,2)
        if not cert:L,U=a+L,a+U
        return interval(L,U) if a>=2 else point_interval(1,L,U)
    if op=='shr':
        if far:return interval(1,1)
        L=0 if b==1 else 2**(b-1)
        U=2**b-1
        return interval(max(1,a-U),max(1,a-L))
    if op=='and':return points(a) if a==b else interval(1,min(a,b))
    if op=='or':return points(m)
    if op=='xor':return points(m) if a!=b else interval(1,max(1,a-1))
    raise ValueError(op)
EXP={'mul':'bits(left*right)','divmod':'3+bits(quotient)+bits(remainder)','shl':'bits(left<<right)','shr':'bits(left>>right)','and':'bits(left&right)','or':'bits(left|right)','xor':'bits(left^right)'}
SOURCE_KIND={'mul':'constructed-product','divmod':'formed-tuple','shl':'constructed-shift','shr':'constructed-shift','and':'constructed-bits','or':'constructed-bits','xor':'constructed-bits'}
OPS=set(EXP)
def quotation(op,left,right,W):
    a,b=h(left),h(right)
    if left.kind!='natural' or right.kind!='natural':
        row=op+'.wrong-kind'
        return row,'work',dict(R=0,T=0,alpha=a+b,contributions=[a,b],gamma=1,route=row),a+b+1,0,False,False
    row=op+'.natural'; p=bits(2*(a+b+2)); family='sized'; fixed=None; far=False; cert=False
    quote=dict(a=a,b=b,alpha=a+b)
    if op=='mul':
        R=a+b; T=8*p; gamma=2*(a*b+R)
    elif op=='divmod':
        d=right.natural
        quote['divisor_classification']=dict(classification='zero' if d==0 else 'positive',method='validated-width' if b>=2 else 'zero-mark',reference=right.reference)
        if d==0: row='divmod.zero'; family='paired';R=3;T=0;gamma=1;fixed=3
        else:
            K=max(1,a-b+1);quote.update(K=K,L=min(a,b))
            R=a+4
            if a<b:row='divmod.short';family='paired';T=8*p;gamma=2*R;fixed=R
            else:row='divmod.funded';B=b+1;T=B+8*p;gamma=2*B+2*K*(3*B+1)+2*b+3
    elif op=='shl':
        cert=b>=bits(W)+2
        if cert:
            return row,family,dict(quote,route=row),None,None,False,True
        R=a+(1<<b)-1;p=bits(2*(R+2));T=4*p;gamma=b+1+R
    elif op=='shr':
        far=b>bits(a)
        R=1 if far else max(1,a-(0 if b==1 else 2**(b-1)))
        p=bits(2*(a+2));T=4*p;gamma=1 if far else b+R
        if far:fixed=1
    else:
        R=min(a,b) if op=='and' else max(a,b);T=4*p;gamma=R+1
    quote.update(R=R,T=T,gamma=gamma,p=p,route=row)
    return row,family,quote,a+b+R+T+gamma,fixed,far,cert

def actual(op,l,r,limit_bits):
    x,y=l.natural,r.natural
    if op=='mul':return x*y
    if op=='divmod':return divmod(x,y) if y else (0,x)
    if op=='shl':
        if x==0:return 0
        if bits(x)+y>limit_bits:raise OverflowError('model result width limit (not a semantic refusal)')
        return x<<y
    if op=='shr':return 0 if y>=bits(x) else x>>y
    if op=='and':return x&y
    if op=='or':return x|y
    if op=='xor':return x^y
    raise ValueError(op)
def width_pair(qr):return dict(quotient=bits(qr[0]),remainder=bits(qr[1]))
def ranges(op,row,l,r,z,c,far=False):
    a,b=h(l),h(r)
    def rg(k,i,j,s):
        return dict(first=i,last=j,position=k,reference=(l,r)[k-1].reference,sweep=s)
    if op=='mul':
        return [rg(1,0,a-1,'column'),rg(2,0,b-1,'column')],[rg(1,0,min(a,c)-1,'column'),rg(2,0,min(b,c)-1,'column')]
    if row=='divmod.zero': return [],None
    if row=='divmod.short':return [],[rg(1,a-1,0,'remainder-emission')]
    if row=='divmod.funded':
        s=[rg(1,a-1,0,'dividend'),rg(2,b-1,0,'compare')]
        if z[0]>0:s.append(rg(2,0,b-1,'subtract'))
        return s,s
    if op=='shl':
        s=[rg(2,b-1,0,'amount')]+([rg(1,0,0,'zero-test')] if a==1 else [])
        return s,[] if l.natural==0 else [rg(1,0,a-1,'copy')]
    if op=='shr':
        return [] if far else [rg(2,b-1,0,'amount')],[] if r.natural>=a else [rg(1,r.natural,a-1,'copy')]
    t=min(a,b) if op=='and' else max(a,b)
    return ([rg(k,min(t,v)-1,c-1,'column') for k,v in enumerate((a,b),1) if min(t,v)>=c],
            [rg(k,0,min(c,v)-1,'column') for k,v in enumerate((a,b),1)])
def header(v,k):
    d=dict(access='operand-header',contribution=h(v),kind=v.kind,phase='Quote',position=k,reference=v.reference)
    if v.kind=='natural':d['width']=h(v)
    return d
def basic_number(n,ref):
    return dict(binary_digits=format(n,'b'),natural=n,reference=ref,width=bits(n))

@dataclass
class Context:
    definition:str='main'
    occurrence:str='op'
    visit:int=1
    activation:int=1
    committed_prefix:int=0
    committed_pair:tuple=(0,0)
    latest_debit:tuple=(0,0)
    initial:tuple|None=None
    next_formed:int=1
    observer:str='ordinary'
    batch:str='local'
    start:str='local'
    start_context:dict=field(default_factory=dict)
    operands:list=field(default_factory=list)
    pending_arguments:list=field(default_factory=list)
    pending_construction:list=field(default_factory=list)
    pending_primitives:list=field(default_factory=list)
    after:str|None=None
    cause:str='test-cut'
    none:Value=NONE

def event(op,left,right,W,C,ctx=None,limit_bits=1_000_000):
    """Return (private event record, committed result or None). Context must
    supply the obtained operands' actual origin records to claim exact full lines."""
    assert op in OPS and W>=0 and C>=0
    ctx=ctx or Context()
    l,r=left,right
    place=dict(definition=ctx.definition,occurrence=ctx.occurrence,site=ctx.definition+'.'+ctx.occurrence)
    where=dict(place,visit=ctx.visit)
    prefix=ctx.committed_prefix
    prior=list(ctx.committed_pair)
    requested=None; deficits=None; debit=[0,0]; terminal={}; fragments=[]; reached=[]; released=[]; committed=False; result=None
    psource=dict(position_check='unreached',result_source='unreached',route='unreached')
    ending='HostStop'
    def host(after,out):
        d=dict(where,after=after,cause=ctx.cause,committed_pair=[prior[k]+debit[k] for k in range(2)],committed_prefix=prefix+int(committed),outstanding_at_stop=out,phase='HostStop')
        if after!='before-quote':d['scheduled_stage']='after_full_hold' if after=='hold' else 'after_commit'
        terminal['stop']=d
    def refused(axis,at):
        terminal['stop']=dict(where,axis=axis,limiting_scope='serial-root',phase=at)
    def release(pair):
        released.append(pair);fragments.append(phase('Release',pair=pair))
    if ctx.after=='before-quote':host('before-quote',[0,0])
    else:
        row,fam,price,w,c,far,cert=quotation(op,l,r,W)
        requested=[w,None if fam=='sized' else c]
        qt=phase('Quote',e4_price=price,operand_headers=[header(l,1),header(r,2)],requested=requested.copy())
        if far:qt['header_size']=dict(basis='headers',construction=1,size_pass='unreached')
        fragments.append(qt)
        work_ok=not cert and w<=W
        if fam=='paired':
            fragments.append(phase('PairCheck',construction_affordable=c<=C,work_affordable=work_ok))
            if not work_ok or c>C:
                ending='PairCheck';deficits=[max(0,w-W),max(0,c-C)];refused('work' if not work_ok else 'construction',ending)
        else:
            wc=phase('WorkCheck',affordable=work_ok)
            fragments.append(wc)
            if not work_ok:
                ending='WorkCheck';refused('work',ending)
                if fam=='sized':
                    S=size_set(op,h(l),h(r),price.get('R'),far,cert);D=image(S,C)
                    dl,dh=bounds(D)
                    sym=dict(where,C=C,expression='max(0,'+EXP[op]+'-C)',operands=[l.reference,r.reference],price_row=row,profile='a4-pair')
                    wc.update(size_pass='unreached',width_evidence=dict(classification='sufficient' if not symbolic_positive(dh) else 'short' if symbolic_positive(dl) else 'undetermined',deficit_image=D,exact_deficit=unique(D),exact_width=unique(S),minimum=dl,possible_widths=S,symbolic_deficit=sym))
                    requested=[w,unique(S)]
                    deficits=[None if cert else w-W,unique(D)]
                    if cert:
                        requested=[None,None]
                        symw=dict(where,W=W,expression='a+b+R+T+gamma-W',operands=[l.reference,r.reference],price_row=row,profile='a4-pair')
                        wc['work_certificate']=dict(available=W,power=h(r)-1,row=row,symbolic_deficit=symw,width=h(r))
                else:deficits=[w-W,0]
        if not terminal:
            z=None;emission=None
            if fam=='sized':
                reached.append([w,0]);fragments.append(phase('WorkHold',pair=[w,0],unreserved=[W-w,C]))
                z=actual(op,l,r,limit_bits)
                c=3+bits(z[0])+bits(z[1]) if op=='divmod' else bits(z)
                siz,emission=ranges(op,row,l,r,z,c,far)
                if not far:
                    sp=phase('SizePass',construction=c,digit_ranges=siz)
                    if op=='divmod':sp['widths']=width_pair(z)
                    fragments.append(sp)
                requested=[w,c]
                if c>C:
                    ending='ConstructionCheck';deficits=[0,c-C]
                    fragments.append(phase(ending,affordable=False,deficit=c-C));release([w,0]);refused('construction',ending)
            if not terminal:
                deficits=[0,0];pair=[w,c]
                hold=phase('FullHold',pair=pair,unreserved=[W-w,C-c])
                if fam=='sized':hold['replaces']=[w,0]
                fragments.append(hold);reached.append(pair)
                if ctx.after=='hold':
                    host('hold',pair);fragments.append(phase('HostStop',after='hold',cause=ctx.cause,outstanding=pair));release(pair)
                else:
                    n=ctx.next_formed
                    if fam=='work':
                        result=ctx.none; stage=dict(construction=0,reference=result.reference)
                    elif row=='divmod.zero':
                        result=Value('tuple',formed(n),children=(ZERO,l))
                        stage=dict(construction=3,header=dict(arity=2,kind='tuple'),reference=result.reference,slots=[ZERO.reference,l.reference],slot_origins=[dict(reference=ZERO.reference,source='descriptor-canonical-zero'),dict(reference=l.reference,source='obtained-dividend')])
                    elif op=='divmod':
                        if z is None:
                            z=actual(op,l,r,limit_bits);_,emission=ranges(op,row,l,r,z,c)
                        qv,rv=nat(z[0],formed(n)),nat(z[1],formed(n+1));result=Value('tuple',formed(n+2),children=(qv,rv))
                        stage=dict(construction=c,digit_ranges=emission,header=dict(arity=2,kind='tuple'),natural_stages=[dict(basic_number(v.natural,v.reference),role=role) for v,role in ((qv,'quotient'),(rv,'remainder'))],reference=result.reference,slots=[qv.reference,rv.reference],widths=width_pair(z))
                    else:
                        result=nat(z,formed(n));stage=dict(basic_number(z,result.reference),digit_ranges=emission)
                    fragments.append(phase('Stage',**stage))
                    paid=dict(where,activation=ctx.activation,commit_ordinal=prefix+1)
                    committed=True;debit=pair;ending='Commit'
                    fragments.append(phase('Commit',debit=pair,paid_event=paid,publication=stage))
                    terminal['commit']=paid
                    psource.update(route=row,result_source=dict(kind='admitted-none' if fam=='work' else SOURCE_KIND[op],reference=result.reference))
                    if ctx.after=='commit':host('commit',[0,0])
    out=dict(where,activation=ctx.activation,attempted_debit=debit if committed else None,balances_before=[W,C],batch=ctx.batch,committed_pair=[prior[k]+debit[k] for k in range(2)],committed_prefix_after=prefix+int(committed),committed_prefix_before=prefix,debit_attempted=committed,deficits=deficits,event=op,event_debit=debit,fragments=fragments,held_account=[],holds_consumed=[debit] if committed else [],holds_reached=reached,holds_released=released,initial=list(ctx.initial) if ctx.initial is not None else [W+prior[0],C+prior[1]],kind='private-event',latest_debit=debit if committed else list(ctx.latest_debit),observer=ctx.observer,outstanding=[0,0],pending_arguments=ctx.pending_arguments,phase=ending,request_prefix=[],requested=requested,settled=[W-debit[0],C-debit[1]],source=dict(operands=ctx.operands),start=ctx.start,start_context=ctx.start_context,terminal=terminal,trail_prefix=[])
    if ctx.pending_construction:out['pending_construction']=ctx.pending_construction
    if ctx.pending_primitives or ctx.after=='before-quote':out['pending_primitives']=ctx.pending_primitives
    if ctx.after=='before-quote':out['pending_loops']=[]
    else:out['primitive']=psource
    return out,result

def canonical(record):
    return json.dumps(record,ensure_ascii=False,separators=(',',':'),sort_keys=True)+'\n'

def render_value(v):
    if v.kind=='natural':return str(v.natural)
    if v.kind=='tuple':return '⟨'+','.join(map(render_value,v.children))+'⟩'
    return f'{v.choice}.{v.alternative}('+render_value(v.children[0])+')'

def top_projection(out,result,selected=True):
    """Only if the containing run terminates at this boundary; selected=False
    assumes no previously committed selection (caller supplies other sample)."""
    accesses=[]; proj=dict(later_readable_state={},public_actions=[])
    obs=out['observer']
    def access(v):
        def add(kind,**m):accesses.append(dict(access=kind,observer=obs,phase='Projection',reference=v.reference,**m))
        if v.kind=='natural':add('natural-payload')
        else:
            add('construction-header')
            for k,child in enumerate(v.children,1):
                add('construction-slot',position=k,obtained_reference=child.reference)
                access(child)
    if 'stop' in out['terminal']:
        stop=out['terminal']['stop'];key='axis' if 'axis' in stop else 'cause';proj['stop']={key:stop[key]}
    else:
        assert result is not None
        access(result)
        proj['result']=result.natural if result.kind=='natural' else render_value(result)
    if obs=='linked-exact':
        proj.update(available=out['settled'],selected_debit=out['event_debit'] if selected else [0,0])
    return dict(batch=out['batch'],kind='public-projection',observer=obs,private_projection_accesses=accesses,projection=proj,start=out['start'])
