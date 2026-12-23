import json, pathlib
out=pathlib.Path(__file__).parent
root=out.parent/'q0430/delivery'
bits=lambda x:max(1,x.bit_length())
zero=['canonical','natural-zero']; none=['builtin','none']; empty=['builtin','empty-tuple']
f=lambda i:['formed',i]
def place(o):return dict(definition='d',occurrence=o,site='d.'+o)
def paid(o,i):return dict(place(o),activation=1,commit_ordinal=i,visit=1)
def rng(pos,first,last,sweep,refs):return dict(position=pos,first=first,last=last,sweep=sweep,reference=refs[pos-1])
def run(d,obs):
    x,y=d['pool']['x'],d['pool']['y']; op=d['program']['definitions']['d']['sites']['r'][1]
    refs=['x',zero if y==0 else 'y']; W,C=d['grant']['W'],d['grant']['C']; init=[W,C]; lines=[]; n=0; latest=[0,0]
    ctx=dict(d['context'],admitted_input='x',choices={'option':2,'order':3,'truth':2},entry='d',grant=d['grant'],meaning_manifest={'head_coverage':{},'possible_effects':[]},offered=d['offered'],selection=d['selection'])
    if y==0:ctx['canonical_zero']=zero
    common=dict(batch=d['batch'],start=d['start'],observer=obs)
    def event(o,e,source,req,frags,pub=None,pending=None,stop=None,prim=None,deficits=[0,0]):
        nonlocal W,C,n,latest
        before=[W,C]; pre=n
        w,c=req; debit=[0,0]; end={}; reached=[i['pair'] for i in frags if i['phase'] in ('FullHold','WorkHold')];released=[i['pair'] for i in frags if i['phase']=='Release']
        if pub is not None:
            n+=1; W-=w; C-=c; debit=req; latest=req; end['commit']=paid(o,n)
            frags += [dict(pub,phase='Stage'),dict(phase='Commit',debit=req,paid_event=paid(o,n),publication=pub)]
        if stop is not None:
            if stop=='test':
                end['stop']=dict(place(o),visit=1,after='commit',cause='test',committed_pair=[init[0]-W,init[1]-C],committed_prefix=n,outstanding_at_stop=[0,0],phase='HostStop',scheduled_stage='after_commit')
            else:
                end['stop']=dict(place(o),visit=1,axis=stop,limiting_scope='serial-root',phase='ConstructionCheck' if stop=='construction' else frags[-1]['phase'])
        phase='Commit' if pub is not None else end['stop']['phase']
        line=dict(common,**place(o),activation=None if o=='entry' else 1,attempted_debit=req if pub is not None else None,balances_before=before,committed_pair=[init[0]-W,init[1]-C],committed_prefix_after=n,committed_prefix_before=pre,debit_attempted=pub is not None,deficits=deficits,event=e,event_debit=debit,fragments=frags,held_account=[],holds_consumed=[req] if pub is not None else [],holds_reached=reached,holds_released=released,initial=init,kind='private-event',latest_debit=latest,outstanding=[0,0],pending_arguments=[],phase=phase,request_prefix=[],requested=req,settled=[W,C],source=source,start_context=ctx,terminal=end,trail_prefix=[],visit=1)
        if pending is not None:line['pending_primitives']=[pending]
        if prim is not None:line['primitive']=prim
        lines.append(line)
    def basic(o,e,src,pub,pending=None):
        event(o,e,src,[1,0],[dict(phase='Quote',requested=[1,0]),dict(phase='WorkCheck',affordable=True),dict(phase='FullHold',pair=[1,0],unreserved=[W-1,C])],pub,pending)
    basic('entry','entry',dict(binder='d.p',handle='h',reference='x'),dict(activation=1,definition='d',bindings=[dict(binder='d.p',bound_by_commit=1,reference='x')]))
    ops=[]
    for i,o in enumerate(['a','b']):
        pend=dict(place('r'),activation=1,child=o,completed=ops[:],event=op,position=i+1)
        basic(o,'local' if i==0 else 'literal',dict(binder='d.p',bound_by_commit=1,reference='x') if i==0 else dict(literal='y',reference=refs[1]),dict(reference=refs[i]),pend)
        ops.append(dict(paid_event=paid(o,i+2),position=i+1,reference=refs[i],site=place(o)))
    a,b=bits(x),bits(y) if isinstance(y,int) else 1
    hdr=[dict(access='operand-header',contribution=v,kind='natural' if isinstance(z,int) else 'tuple',phase='Quote',position=i+1,reference=refs[i],**({'width':v} if isinstance(z,int) else {})) for i,(v,z) in enumerate([(a,x),(b,y)])]
    p=bits(2*(a+b+2)); price=dict(a=a,b=b,alpha=a+b); sized=True; pub={}; size=[]; emit=[]; widths=None; result=None; tree=None
    route=op+'.natural'; kind={'mul':'constructed-product','divmod':'formed-tuple','shl':'constructed-shift','shr':'constructed-shift','and':'constructed-bits','xor':'constructed-bits'}[op]
    def rr(i,lo,hi,sweep):return rng(i,lo,hi,sweep,refs)
    def leaf(v,ref):return (v,ref,[])
    cert=False
    if not isinstance(y,int):
        route=op+'.wrong-kind'; sized=False; R=T=0; gamma=1;c=0;kind='admitted-none'
        price=dict(alpha=a+b,contributions=[a,b],R=0,T=0,gamma=1,route=route)
        pub=dict(construction=0,reference=none);result='option.0(⟨⟩)';tree=(result,none,[('',empty,[])])
    elif op=='divmod':
        price['divisor_classification']=dict(classification='zero' if y==0 else 'positive',method='zero-mark' if b==1 else 'validated-width',reference=refs[1])
        if y==0:
            route='divmod.zero';sized=False;R=3;T=0;gamma=1;c=3;q,r=0,x
            pub=dict(construction=3,header=dict(kind='tuple',arity=2),reference=f(1),slots=[zero,'x'],slot_origins=[dict(reference=zero,source='descriptor-canonical-zero'),dict(reference='x',source='obtained-dividend')])
            tree=(None,f(1),[leaf(0,zero),leaf(x,'x')])
        else:
            q,r=divmod(x,y); K=max(1,a-b+1);L=min(a,b);price.update(K=K,L=L);R=a+4
            if a<b:
                route='divmod.short';sized=False;T=8*p;gamma=2*R;c=R;emit=[rr(1,a-1,0,'remainder-emission')]
            else:
                route='divmod.funded';B=b+1;T=B+8*p;gamma=2*B+2*K*(3*B+1)+2*b+3;c=3+bits(q)+bits(r)
                size=[rr(1,a-1,0,'dividend'),rr(2,b-1,0,'compare')]+([rr(2,0,b-1,'subtract')] if q else []);emit=size[:]
            widths=dict(quotient=bits(q),remainder=bits(r))
            pub=dict(construction=c,digit_ranges=emit,header=dict(kind='tuple',arity=2),natural_stages=[dict(binary_digits=bin(z)[2:],natural=z,reference=f(i),role=role,width=bits(z)) for i,(z,role) in enumerate([(q,'quotient'),(r,'remainder')],1)],reference=f(3),slots=[f(1),f(2)],widths=widths)
            tree=(None,f(3),[leaf(q,f(1)),leaf(r,f(2))])
        result=f'⟨{q},{r}⟩'
    elif op=='shl':
        cert=b>=bits(W)+2
        assert cert # sole supplied shl start
        R=T=gamma=c=None
    else:
        if op=='mul':R=a+b;T=8*p;gamma=2*(a*b+R);v=x*y;c=bits(v);size=[rr(1,0,a-1,'column'),rr(2,0,b-1,'column')];emit=[rr(1,0,min(a,c)-1,'column'),rr(2,0,min(b,c)-1,'column')]
        elif op=='shr':
            R=1;p=bits(2*(a+2));T=4*p;gamma=1;v=0;c=1
        else:
            R=min(a,b) if op=='and' else max(a,b);T=4*p;gamma=R+1;v=x&y if op=='and' else x^y;c=bits(v)
            size=[rr(i,min(R,z)-1,c-1,'column') for i,z in [(1,a),(2,b)] if min(R,z)>=c]
            emit=[rr(i,0,min(c,z)-1,'column') for i,z in [(1,a),(2,b)]]
        pub=dict(binary_digits=bin(v)[2:],digit_ranges=emit,natural=v,reference=f(1),width=c);result=v;tree=leaf(v,f(1))
    w=None if cert else a+b+R+T+gamma
    if isinstance(y,int):
        price.update(route=route)
        if not cert:price.update(R=R,T=T,gamma=gamma,p=p)
    quote=dict(phase='Quote',operand_headers=hdr,e4_price=price,requested=[None,None] if cert else [w,None if sized else c])
    if op=='shr':quote['header_size']=dict(basis='headers',construction=1,size_pass='unreached')
    frags=[quote];stop=None;deficits=[0,0];req=[w,c]
    if cert:
        sym=dict(C=C,definition='d',expression='max(0,bits(left<<right)-C)',occurrence='r',operands=refs,price_row=route,profile='a4-pair',site='d.r',visit=1)
        S=dict(kind='point-interval',point=1,lower=dict(minus=0,plus=a,power=b-1),upper=dict(minus=1,plus=a,power=b))
        ev=dict(classification='short',deficit_image=S,possible_widths=S,exact_deficit=None,exact_width=None,minimum=1,symbolic_deficit=sym)
        sw=dict(sym);sw.pop('C');sw.update(W=W,expression='a+b+R+T+gamma-W')
        frags.append(dict(phase='WorkCheck',affordable=False,size_pass='unreached',width_evidence=ev,work_certificate=dict(available=W,power=b-1,row=route,symbolic_deficit=sw,width=b)));req=[None,None];deficits=[None,None];stop='work'
    else:
        frags.append(dict(phase='WorkCheck',affordable=True) if sized or 'wrong-kind' in route else dict(phase='PairCheck',construction_affordable=True,work_affordable=True))
        if sized:
            frags.append(dict(phase='WorkHold',pair=[w,0],unreserved=[W-w,C]))
            if op!='shr':
                s=dict(phase='SizePass',construction=c,digit_ranges=size)
                if widths:s['widths']=widths
                frags.append(s)
            if c>C:
                deficits=[0,c-C];stop='construction';frags.extend([dict(phase='ConstructionCheck',affordable=False,deficit=c-C),dict(phase='Release',pair=[w,0])])
        if not stop:
            hold=dict(phase='FullHold',pair=req,unreserved=[W-w,C-c])
            if sized:hold['replaces']=[w,0]
            frags.append(hold)
            if isinstance(d['context']['schedule'],dict):stop='test'
    committed=stop is None or stop=='test'
    primitive=dict(position_check='unreached',route=route if committed else 'unreached',result_source=dict(kind=kind,reference=pub['reference']) if committed else 'unreached')
    event('r',op,dict(operands=ops),req,frags,pub if committed else None,stop=stop,prim=primitive,deficits=deficits)
    accesses=[]
    def access(t):
        v,ref,children=t
        def add(a,**kw):accesses.append(dict(access=a,observer=obs,phase='Projection',reference=ref,**kw))
        if isinstance(v,int):add('natural-payload')
        else:
            add('construction-header')
            for i,ch in enumerate(children,1):add('construction-slot',obtained_reference=ch[1],position=i);access(ch)
    proj=dict(later_readable_state={},public_actions=[])
    if stop:proj['stop']=dict(cause='test') if stop=='test' else dict(axis=stop)
    else:proj['result']=result;access(tree)
    if obs=='linked-exact':proj.update(available=[W,C],selected_debit=req if committed else [0,0])
    lines.append(dict(common,kind='public-projection',private_projection_accesses=accesses,projection=proj))
    return lines
with (out/'RECORDS.jsonl').open('w') as h:
    for path in sorted((root/'READER-STARTS').glob('*.json')):
        for obs in ['ordinary','linked-exact']:
            for line in run(json.loads(path.read_text()),obs):h.write(json.dumps(line,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n')
