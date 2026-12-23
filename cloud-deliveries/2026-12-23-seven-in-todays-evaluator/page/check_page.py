"""check_page.py EVALUATOR PAGE_DIR [STARTS_FILE...]
Three finite checks of the page against the evaluator. Writes nothing.
1 PINS     the cells of the page's formula tables still say what the model below computes; every link has a target.
2 TABLES   MEMBERS.md is parsed; every object of every line has exactly the members, forms and literals of its table.
3 MODEL    a whole run is computed from the sentences of the page (and of E3, where the page points there) and
           compared byte for byte: own border starts, plus a sample of the start files.
"""
import sys,json,re,subprocess,pathlib,collections,random,threading,itertools
sys.setrecursionlimit(200000); threading.stack_size(512*1024*1024)
ZERO=["canonical","natural-zero"]
bits=lambda x:max(1,x.bit_length())
dump=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'),sort_keys=True)
OPS='add sub compare mul divmod shl shr and or xor'.split(); NEW=OPS[3:]
SIZED={'add','sub','mul','divmod.funded','shl','shr','and','or','xor'}

# ---------- the model: values are (name, kind, content)
class V:
    __slots__=('ref','k','n','f','ch')
    def __init__(s,ref,k,n=None,f=(),ch=None): s.ref,s.k,s.n,s.f,s.ch=ref,k,n,f,ch
def h(v): return bits(v.n) if v.k=='natural' else 1
def header(v,natural_width=False):
    if v.k=='natural': return {'kind':'natural'}
    if v.k=='tuple': return {'kind':'tuple','arity':len(v.f)}
    return {'kind':'case','choice':v.ch[0],'count':v.ch[1],'alternative':v.ch[2]}
def text(v):
    if v.k=='natural': return str(v.n)
    if v.k=='tuple': return '⟨'+','.join(map(text,v.f))+'⟩'
    return f'{v.ch[0]}.{v.ch[2]}({text(v.f[0])})'
class Stop(Exception): pass
class Fail(Exception): pass
class Capped(Exception): pass

def price(op,x,y,W):
    """row, e4 price members, w, c, S ; the cells of table E4-b"""
    a,b=bits(x),bits(y); m=max(a,b); wide=bits(2*(a+b+2)); P=dict(a=a,b=b,alpha=a+b)
    if op=='mul': row,R,p,k,g,c='mul.natural',a+b,wide,8,None,bits(x*y); g=2*(a*b+R)
    elif op=='divmod' and y==0:
        return 'divmod.zero',dict(P,R=3,T=0,p=wide,gamma=1),a+b+4,3,None
    elif op=='divmod' and a<b: row,R,p,k,g,c='divmod.short',a+4,wide,8,2*(a+4),a+4
    elif op=='divmod':
        B,K=b+1,a-b+1; row,R,p,k,c='divmod.funded',a+4,wide,8,3+bits(x//y)+bits(x%y); g=2*B+2*K*(3*B+1)+2*b+3
    elif op=='shl':
        if b>=bits(W)+2: return 'shl.natural',P,None,None,None
        R=a+2**b-1; row,p,k,g,c='shl.natural',bits(2*(R+2)),4,b+1+R,a+y if x else 1
    elif op=='shr':
        p,k=bits(2*(a+2)),4; row='shr.natural'
        if b>bits(a): R,g,c=1,1,1
        else: R=max(1,a-(2**(b-1) if b>1 else 0)); g=b+R; c=max(1,a-y)
    else:
        row,p,k=op+'.natural',wide,4; R=min(a,b) if op=='and' else m; g=R+1
        c=bits({'and':x&y,'or':x|y,'xor':x^y}[op])
    T=k*p+(b+1 if row=='divmod.funded' else 0); P=dict(P,R=R,T=T,p=p,gamma=g)
    if row in('divmod.short','divmod.funded'): P.update(K=max(1,a-b+1),L=min(a,b))
    return row,P,a+b+R+T+g,c,None
def S_of(op,a,b,cert):
    m=max(a,b); s=lambda *q:('set',sorted(set(q))); i=lambda l,u:('interval',l,u); L=2**(b-1) if b>1 and not cert else 0; U=2**b-1 if not cert else 0
    if op=='add': return s(a+1) if a==b>=2 else s(m,m+1)
    if op=='sub': return i(1,1) if a<b else i(1,max(1,a-1)) if a==b else i(1,a) if a==b+1 else s(a-1,a)
    if op=='mul': return s(1,m) if min(a,b)==1 else s(a+b-1,a+b)
    if op=='divmod': return i(a+4,a+4) if b==1 else i(5,a+4)
    if op=='shl':
        lo,hi=((0,a,b-1),(1,a,b)) if cert else (a+L,a+U)
        if a>=2: return i(lo,hi)
        return i(1,2) if b==1 else ('point-interval',1,lo,hi)
    if op=='shr': return i(1,1) if b>bits(a) else i(max(1,a-U),max(1,a-L))
    if op=='and': return s(a) if a==b else i(1,min(a,b))
    if op=='or': return s(m)
    return s(m) if a!=b else i(1,max(1,a-1))
def image(e,C):
    if isinstance(e,tuple):
        mi,pl,po=e
        return 0 if pl-mi<=C and (po<=bits(C)+1 and 2**po+pl<=mi+C) else (mi+C,pl,po)
    return max(0,e-C)
wr=lambda e:{'minus':e[0],'plus':e[1],'power':e[2]} if isinstance(e,tuple) else e
def written(S):
    if S[0]=='set': return {'kind':'set','members':S[1]}
    if S[0]=='interval': return {'kind':'interval','lower':wr(S[1]),'upper':wr(S[2])}
    return {'kind':'point-interval','point':S[1],'lower':wr(S[2]),'upper':wr(S[3])}
def deficit(S,C):
    if S[0]=='set': return ('set',sorted({max(0,q-C) for q in S[1]}))
    if S[0]=='interval': return ('interval',image(S[1],C),image(S[2],C))
    pt,l,u=max(0,S[1]-C),image(S[2],C),image(S[3],C)
    return ('interval',0,u) if pt==0 and l==0 else ('point-interval',pt,l,u)
def sole(S):
    if S[0]=='set': return S[1][0] if len(S[1])==1 else None
    return S[1] if S[0]=='interval' and S[1]==S[2] else None
def lohi(D):
    if D[0]=='set': return D[1][0],D[1][-1]
    return D[1],D[-1]
EXPR=dict(add='bits(left+right)',sub='bits(max(left-right,0))',mul='bits(left*right)',divmod='3+bits(quotient)+bits(remainder)',shl='bits(left<<right)',
 shr='bits(left>>right)',xor='bits(left^right)'); EXPR['and']='bits(left&right)'; EXPR['or']='bits(left|right)'
def ranges(op,x,y,row,c,sizing,r1,r2):
    a,b=bits(x),bits(y); R=lambda p,f,l,s:{'first':f,'last':l,'position':p,'reference':(r1,r2)[p-1],'sweep':s}
    if op in('add','sub'): return [R(1,0,a-1,'column'),R(2,0,b-1,'column')]
    if op=='mul': return [R(1,0,(a if sizing else min(a,c))-1,'column'),R(2,0,(b if sizing else min(b,c))-1,'column')]
    if row=='divmod.funded': return [R(1,a-1,0,'dividend'),R(2,b-1,0,'compare')]+([R(2,0,b-1,'subtract')] if x>=y else [])
    if row=='divmod.short': return [R(1,a-1,0,'remainder-emission')]
    if op=='shl': return ([R(2,b-1,0,'amount')]+([R(1,0,0,'zero-test')] if a==1 else [])) if sizing else ([R(1,0,a-1,'copy')] if x else [])
    if op=='shr': return [R(2,b-1,0,'amount')] if sizing else ([R(1,y,a-1,'copy')] if y<a else [])
    if op=='compare':
        if a!=b: return []
        d=(x^y).bit_length()-1 if x!=y else 0
        return [R(1,a-1,d,'compare'),R(2,a-1,d,'compare')]
    t=min(a,b) if op=='and' else max(a,b); o=[]
    for k,v in((1,a),(2,b)):
        if sizing: o+=[R(k,min(t,v)-1,c-1,'column')] if min(t,v)>=c else []
        else: o.append(R(k,0,min(c,v)-1,'column'))
    return o

class Run:
    def __init__(s,doc,obs,cap=20000):
        s.d,s.obs,s.out,s.cap=doc,obs,[],cap; X=doc['context']; g=doc['grant']; s.W,s.C=g['W'],g['C']; s.ini=[s.W,s.C]
        s.pool={}; raw=doc['pool']; s.raw=raw; s.defs=doc['program']['definitions']
        s.choices={**{q[0]:q[1] for q in doc['declarations']},'option':2,'order':3,'truth':2}
        for l in raw: s.load(l)
        roots=[doc['admissions'][q] for q in doc['offered']]+list(doc['builtin_pool'])+[n[1] for f in s.defs.values() for n in f['sites'].values() if n[0]=='literal']
        used=set()
        def walk(l):
            if l in used: return
            used.add(l); e=raw[l]
            if isinstance(e,list) and e[0]=='tuple': [walk(q) for q in e[1]]
            if isinstance(e,list) and e[0]=='case': walk(e[4])
        for l in roots: walk(l)
        s.empty=next((s.pool[l] for l in raw if l in used and s.pool[l].k=='tuple' and not s.pool[l].f),None) or V(["builtin","empty-tuple"],'tuple')
        s.none=next((s.pool[l] for l in raw if l in used and s.pool[l].k=='case' and s.pool[l].ch==('option',2,0) and s.pool[l].f[0].k=='tuple' and not s.pool[l].f[0].f),None) or V(["builtin","none"],'case',f=(s.empty,),ch=('option',2,0))
        cov={}
        for n,f in s.defs.items():
            if 'rules' in f: cov[n]='all-variable-head' if any(all(p[0]=='var' for p in r['patterns']) for r in f['rules']) else 'coverage-unestablished'
        s.off=s.pool[doc['admissions'][doc['offered'][0]]]
        s.ctx={**X,'admitted_input':s.off.ref,'choices':s.choices,'entry':doc['program']['entry'],'grant':g,'offered':doc['offered'],'selection':doc['selection'],
          'meaning_manifest':{'head_coverage':cov,'possible_effects':['unmatched-call'] if 'coverage-unestablished' in cov.values() else []}}
        if any(v.k=='natural' and v.n==0 for v in s.pool.values()): s.ctx['canonical_zero']=ZERO
        s.env0={'batch':doc['batch'],'start':doc['start'],'observer':obs,'start_context':s.ctx}
        s.act=0; s.formed=0; s.commits=0; s.paid=[0,0]; s.latest=[0,0]; s.vis=collections.Counter(); s.avis=collections.Counter()
        s.pa,s.pp,s.pc,s.open=[],[],[],[]; s.sample=None
        q=X['schedule']; s.sched=q if isinstance(q,dict) else None
    def load(s,l):
        if l in s.pool: return s.pool[l]
        e=s.raw[l]
        if isinstance(e,int): v=V(l,'natural',e)
        elif e[0]=='natural': v=V(l,'natural',int(e[2][::-1],2))
        elif e[0]=='tuple': v=V(l,'tuple',f=tuple(s.load(q) for q in e[1]))
        else: v=V(l,'case',f=(s.load(e[4]),),ch=(e[1],e[2],e[3]))
        if v.k=='natural' and v.n==0: v.ref=ZERO
        s.pool[l]=v; return v
    def new(s): s.formed+=1; return ["formed",s.formed]
    def line(s,o):
        s.out.append(dump({**s.env0,**o}))
        if len(s.out)>s.cap: raise Capped
    # one priced event; `make` is called at Stage and returns (Stage without phase, primitive result source kind, result)
    def event(s,d,o,name,src,act,w,c,quote,kind,make,sized=None,certified=None,position=None,far=False,natroute=None,old=False):
        site=f'{d}.{o}'; s.vis[site]+=1; vis=s.vis[site]; W,C=s.W,s.C; pl={'definition':d,'occurrence':o,'site':site}
        L={'kind':'private-event',**pl,'visit':vis,'activation':act,'event':name,'source':src,'initial':s.ini,'balances_before':[W,C],'held_account':[],'request_prefix':[],'trail_prefix':[],
           'outstanding':[0,0],'pending_arguments':json.loads(dump(s.pa)),'committed_prefix_before':s.commits,'attempted_debit':None,'debit_attempted':False,'event_debit':[0,0],
           'holds_consumed':[],'holds_released':[],'holds_reached':[]}
        if s.pp: L['pending_primitives']=json.loads(dump(s.pp))
        if s.pc: L['pending_construction']=json.loads(dump(s.pc))
        prim={'position_check':'unreached','result_source':'unreached','route':'unreached'}; hook=s.sched and s.sched['selection']==[d,o,vis] and s.sched['after']
        fr=[]; stop=None; res=None; pend=None
        def host(out,after): return {**pl,'visit':vis,'phase':'HostStop','cause':s.sched['cause'],'after':after,'committed_prefix':s.commits,'committed_pair':list(s.paid),'outstanding_at_stop':out,
              **({'scheduled_stage':{'hold':'after_full_hold','commit':'after_commit'}[after]} if after!='before-quote' else {})}
        refuse=lambda ax,ph:{**pl,'visit':vis,'axis':ax,'phase':ph,'limiting_scope':'serial-root'}
        def go():
            nonlocal stop,res
            if hook=='before-quote':
                L.update(requested=None,deficits=None,pending_loops=[],phase='HostStop',pending_primitives=L.get('pending_primitives',[])); stop=host([0,0],hook); return
            fr.append({'phase':'Quote',**quote}); L['requested']=[w,c]; L['deficits']=[0,0]
            if kind=='paired':
                fr.append({'phase':'PairCheck','work_affordable':w<=W,'construction_affordable':c<=C})
                if w>W or c>C:
                    L['deficits']=[max(0,w-W),max(0,c-C)]; L['phase']='PairCheck'; stop=refuse('work' if w>W else 'construction','PairCheck'); return
            elif certified or w>W:
                k={'phase':'WorkCheck','affordable':False}
                L['phase']='WorkCheck'; stop=refuse('work','WorkCheck')
                if sized:
                    S,refs,row,ex=sized; D=deficit(S,C); lo,hi=lohi(D); L['requested']=[None,None] if certified else [w,sole(S)]
                    L['deficits']=[None if certified else w-W,sole(D)]; pr={**pl,'visit':vis,'operands':refs,'profile':s.d['context']['descriptors']['profile'],'price_row':row}
                    k.update(size_pass='unreached',width_evidence={'classification':'sufficient' if hi==0 else 'undetermined' if lo==0 else 'short','deficit_image':written(D),'exact_deficit':sole(D),
                       'exact_width':sole(S),'minimum':wr(lo),'possible_widths':written(S),'symbolic_deficit':{**pr,'C':C,'expression':f'max(0,{ex}-C)'}})
                    if certified: k['work_certificate']={'available':W,'power':certified-1,'row':'shl.natural','width':certified,'symbolic_deficit':{**pr,'W':W,'expression':'a+b+R+T+gamma-W'}}
                else: L['deficits']=[w-W,0]
                fr.append(k); return
            else:
                fr.append({'phase':'WorkCheck','affordable':True})
                if sized:
                    L['holds_reached'].append([w,0]); fr.append({'phase':'WorkHold','pair':[w,0],'unreserved':[W-w,C]})
                    if not far: fr.append({'phase':'SizePass','construction':c,**make('size')})
                    if c>C:
                        fr.append({'phase':'ConstructionCheck','affordable':False,'deficit':c-C}); fr.append({'phase':'Release','pair':[w,0]}); L['holds_released']=[[w,0]]
                        L['deficits']=[0,c-C]; L['phase']='ConstructionCheck'; stop=refuse('construction','ConstructionCheck'); return
            L['holds_reached'].append([w,c]); fr.append({'phase':'FullHold','pair':[w,c],'unreserved':[W-w,C-c],**({'replaces':[w,0]} if sized else {})})
            if hook=='hold':
                fr.append({'phase':'HostStop','after':'hold','cause':s.sched['cause'],'outstanding':[w,c]}); fr.append({'phase':'Release','pair':[w,c]}); L['holds_released']=[[w,c]]; L['phase']='HostStop'
                if old: prim['route']=natroute
                stop=host([w,c],hook); return
            if position: fr.append({'phase':'PositionCheck',**position})
            s.commits+=1; stage,rk,res=make('stage'); fr.append({'phase':'Stage',**stage})
            pay={**pl,'visit':vis,'commit_ordinal':s.commits,'activation':1 if name=='entry' else act}
            fr.append({'phase':'Commit','debit':[w,c],'paid_event':pay,'publication':stage}); s.W-=w; s.C-=c; s.paid=[s.paid[0]+w,s.paid[1]+c]; s.latest=[w,c]
            L.update(attempted_debit=[w,c],debit_attempted=True,event_debit=[w,c],holds_consumed=[[w,c]],phase='Commit'); s.pay=pay
            if natroute: prim.update(route=natroute,result_source={'kind':rk,'reference':res.ref}); (natroute=='natural-compare') and prim.pop('position_check')
            if s.sample is None and s.d['selection']==[d,o,vis]: s.sample=([w,c],[s.W,s.C])
            if hook=='commit': stop=host([0,0],hook)
        go(); L['terminal']={}
        if L['phase']=='Commit': L['terminal']['commit']=s.pay
        if stop: L['terminal']['stop']=stop
        if name in OPS and hook!='before-quote': L['primitive']=prim
        L.update(fragments=fr,committed_prefix_after=s.commits,committed_pair=s.paid,latest_debit=s.latest,settled=[s.W,s.C]); s.line(L)
        if stop:
            e=Stop(stop); e.phase=L['phase']; raise e
        return res,s.pay
    # evaluation gives (value, origin or None, payment)
    def place(s,d,o): return {'definition':d,'occurrence':o,'site':f'{d}.{o}'}
    def structure(s,t,d,o,act,**k): s.line({'kind':'private-structure','transition':t,**s.place(d,o),'activation':act,'available':[s.W,s.C],'committed_prefix':s.commits,**k})
    def operands(s,stack,name,d,o,kids,env,act,extra=None):
        comp=[]; f={**s.place(d,o),'activation':act,'completed':comp,**(extra or {'event':name})}; got=[]
        if stack is s.pc: f['contribution_reads']=[]
        stack.append(f)
        for i,k in enumerate(kids,1):
            f['child'],f['position']=k,i; v,og,pay=s.ev(d,k,env,act); got.append((v,og,pay))
            q={'position':i,'reference':v.ref,**({'origin':og} if og else {'paid_event':pay})}
            if stack is not s.pa: q['site']=s.place(d,k)
            comp.append(q)
            if stack is s.pc: f['contribution_reads'].append(contrib(i,v))
        stack.pop(); return got,comp
    def ev(s,d,o,env,act):
        n=s.defs[d]['sites'][o]; k=n[0]
        if k=='literal':
            v=s.pool[n[1]]; r,p=s.event(d,o,'literal',{'literal':n[1],'reference':v.ref},act,1,0,{'requested':[1,0]},'work',lambda q:({'reference':v.ref},None,v)); return r,None,p
        if k=='local':
            v,src=env[n[1]]; r,p=s.event(d,o,'local',src,act,1,0,{'requested':[1,0]},'work',lambda q:({'reference':v.ref},None,v)); return r,None,p
        if k=='let':
            v,og,pay=s.ev(d,n[1],env,act)
            src={'binder':f'{d}.{o}','bound_at_prefix':s.commits,'let_site':s.place(d,o),'reference':v.ref,**({'initializer_origin':og} if og else {'initializer_paid_event':pay})}
            s.structure('let-extension',d,o,act,**src); return s.ev(d,n[2],{**env,f'{d}.{o}':(v,{**src,'activation':act})},act)
        if k=='case_of': return s.analysis(d,o,n,env,act)
        if k=='call': return s.call(d,o,n,env,act)
        if k in('tuple','case'):
            kids=n[1] if k=='tuple' else [n[3]]; got,comp=s.operands(s.pc,k,d,o,kids,env,act); vs=[g[0] for g in got]; j=len(vs)
            if k=='tuple': w,c,src=sum(map(h,vs))+j+1,j+1,{'operands':comp}
            else: cnt=s.choices[n[1]]; w,c,src=h(vs[0])+2,2,{'operands':comp,'choice':n[1],'count':cnt,'alternative':n[2]}
            def mk(q):
                v=V(s.new(),k,f=tuple(vs),ch=None if k=='tuple' else (n[1],cnt,n[2])); return {'header':header(v),'slots':[u.ref for u in vs],'reference':v.ref},None,v
            r,p=s.event(d,o,k,src,act,w,c,{'requested':[w,c],'arity':j,'contribution_reads':[contrib(i,v) for i,v in enumerate(vs,1)]},'paired',mk); return r,None,p
        name=n[1] if k=='prim' else k; kids=n[2] if k=='prim' else n[1:]
        got,comp=s.operands(s.pp,name,d,o,kids,env,act); vs=[g[0] for g in got]
        hd=[{'access':'operand-header','phase':'Quote','position':i,'reference':v.ref,'contribution':h(v),'kind':v.k,**({'width':h(v)} if v.k=='natural' else {}),
             **({'arity':len(v.f)} if k=='length' and v.k=='tuple' else {})} for i,v in enumerate(vs,1)]
        src={'operands':comp}; al=sum(map(h,vs)); Q=lambda w,c,**e:{'requested':[w,c],'operand_headers':hd,**e}
        if k in('length','get'): r,p=s.lenget(d,o,k,src,act,vs,al,Q); return r,None,p
        x,y=vs
        if x.k!='natural' or y.k!='natural':
            old=name in('add','sub','compare'); pr={'R':0,'T':0,'gamma':1,'alpha':al,'contributions':[h(x),h(y)],'route':'wrong-kind' if old else name+'.wrong-kind'}
            mem={'add':'wrong_kind_add_price','sub':'wrong_kind_sub_price','compare':'b8_price'}.get(name,'e4_price')
            r,p=s.event(d,o,name,src,act,al+1,0,Q(al+1,0,**{mem:pr}),'work',lambda q:({'construction':0,'reference':s.none.ref},'admitted-none',s.none),natroute=pr['route']); return r,None,p
        r,p=s.natural(d,o,name,src,act,x,y,Q); return r,None,p
    def natural(s,d,o,op,src,act,xv,yv,Q):
        x,y=xv.n,yv.n; a,b=bits(x),bits(y); m=max(a,b); r1,r2=xv.ref,yv.ref; p0=bits(2*(a+b+2)); refs=[r1,r2]
        if op=='compare':
            g=1+(2*m if a==b else 0); w=a+b+3+4*p0+g; alt=0 if x<y else 1 if x==y else 2
            def mk(q):
                v=V(s.new(),'case',f=(s.empty,),ch=('order',3,alt)); rs=ranges(op,x,y,'',2,False,r1,r2)
                wt={'method':'width','widths':[a,b],'digit_ranges':rs} if a!=b else {'method':'digits','digit_ranges':rs,'first_difference':None if x==y else (x^y).bit_length()-1}
                return {'construction':2,'header':header(v),'slots':[s.empty.ref],'reference':v.ref,'order_witness':wt,'payload_source':{'kind':'admitted-empty-tuple','reference':s.empty.ref}},'order-case',v
            return s.event(d,o,op,src,act,w,2,Q(w,2,b8_price=dict(route='natural-compare',a=a,b=b,m=m,p=p0,alpha=a+b,R=3,T=4*p0,gamma=g)),'paired',mk,natroute='natural-compare')
        rk={'add':'constructed-sum','sub':'constructed-difference','mul':'constructed-product','divmod':'formed-tuple','shl':'constructed-shift','shr':'constructed-shift'}.get(op,'constructed-bits')
        cert=None; far=False
        if op in('add','sub'):
            R=m+1 if op=='add' else a; w=a+b+R+4*p0+2*(m+1); val=x+y if op=='add' else max(0,x-y); c=bits(val); row=op; route='natural-'+op
            quote=Q(w,None,**{f'natural_{op}_price':dict(left_width=a,right_width=b,m=m,p=p0,T=4*p0,R=R,work=w)}); sized=True
        else:
            row,P,w,c,_=price(op,x,y,s.W); route=row; P={**P,'route':row}; sized=row not in('divmod.zero','divmod.short'); cert=b if w is None else None; far=op=='shr' and b>bits(a); e={}
            if op=='divmod': P['divisor_classification']={'classification':'positive' if y else 'zero','method':'validated-width' if b>=2 else 'zero-mark','reference':r2}
            if far: e['header_size']={'basis':'headers','construction':1,'size_pass':'unreached'}
            quote=Q(w,None if sized else c,e4_price=P,**e)
            if op!='divmod' and w is not None and w<=s.W: val={'mul':lambda:x*y,'shl':lambda:x<<y,'shr':lambda:x>>y,'and':lambda:x&y,'or':lambda:x|y,'xor':lambda:x^y}[op]()
        def mk(q):
            rs=ranges(op,x,y,row,c,q=='size',r1,r2)
            if row=='divmod.zero':
                z=V(ZERO,'natural',0); v=V(s.new(),'tuple',f=(z,xv))
                return {'construction':3,'header':header(v),'reference':v.ref,'slots':[ZERO,r1],'slot_origins':[{'reference':ZERO,'source':'descriptor-canonical-zero'},{'reference':r1,'source':'obtained-dividend'}]},rk,v
            if op=='divmod':
                qq,rr=divmod(x,y); wd={'quotient':bits(qq),'remainder':bits(rr)}
                if q=='size': return {'digit_ranges':rs,'widths':wd}
                qv,rv=V(s.new(),'natural',qq),V(s.new(),'natural',rr); v=V(s.new(),'tuple',f=(qv,rv))
                return {'construction':c,'digit_ranges':rs,'header':header(v),'reference':v.ref,'slots':[qv.ref,rv.ref],'widths':wd,
                  'natural_stages':[{'binary_digits':bin(u.n)[2:],'natural':u.n,'reference':u.ref,'role':ro,'width':bits(u.n)} for u,ro in((qv,'quotient'),(rv,'remainder'))]},rk,v
            if q=='size': return {'digit_ranges':rs}
            v=V(s.new(),'natural',val); return {'binary_digits':bin(val)[2:],'digit_ranges':rs,'natural':val,'reference':v.ref,'width':bits(val)},rk,v
        S=(S_of(op,a,b,cert),refs,row,EXPR[op]) if sized else None
        return s.event(d,o,op,src,act,w,c,quote,'sized' if sized else 'paired',mk,sized=S,certified=cert,far=far,natroute=route,old=op in('add','sub'))
    def lenget(s,d,o,k,src,act,vs,al,Q):
        non=lambda r:(lambda q:({'accesses':[],'reference':s.none.ref,'result_source':{'kind':'admitted-none','reference':s.none.ref},'route':r},None,s.none)); t=vs[0]
        if k=='length':
            if t.k!='tuple': return s.event(d,o,k,src,act,al+1,0,Q(al+1,0),'work',non('wrong-kind'))
            j=len(t.f)
            def mk(q):
                v=V(s.new(),'natural',j); return {'accesses':[],'arity':j,'reference':v.ref,'result_source':{'kind':'arity','reference':v.ref},'route':'tuple','width':bits(j)},None,v
            return s.event(d,o,k,src,act,1+bits(j),bits(j),Q(1+bits(j),bits(j)),'paired',mk)
        i=vs[1]
        if t.k!='tuple' or i.k!='natural': return s.event(d,o,k,src,act,al+1,0,Q(al+1,0),'work',non('wrong-kind'))
        j=len(t.f); inside=i.n<j; w=al+1
        pos={'accesses':[{'access':'index-value','phase':'PositionCheck','position':2,'reference':i.ref,'value':i.n}] if j and bits(i.n)<=bits(j) else [],'arity':j,'in_range':inside,'index':i.ref,'tuple':t.ref}
        def mk(q):
            v=t.f[i.n]; return {'accesses':[{'access':'field-slot','index':i.n,'obtained_reference':v.ref,'phase':'Stage','position':1,'reference':t.ref}],'reference':v.ref,'result_source':{'kind':'field-slot','reference':v.ref},'route':'in-range'},None,v
        return s.event(d,o,k,src,act,w,0,Q(w,0),'work',mk if inside else non('out-of-range'),position=pos)
    def analysis(s,d,o,n,env,act):
        site=f'{d}.{o}'; s.avis[site]+=1; vis=s.avis[site]; ch=[n[2],s.choices[n[2]]]; pre=s.commits
        com=dict(choice=ch,visit=vis,subject_site=s.place(d,n[1]),subject_prefix_before=pre); s.structure('analysis-enter',d,o,act,**com); s.open.append((d,o,act,com))
        v,og,pay=s.ev(d,n[1],env,act); acc=[{'access':'subject-header','phase':'AnalysisSelection','reference':v.ref}]; so=og or pay; new=env
        if v.k=='case' and [v.ch[0],v.ch[1]]==ch:
            i=next((i for i,q in enumerate(n[3]) if q[0]==v.ch[2]),None)
            if i is None: body=n[4]; sel={'kind':'else','body':s.place(d,body)}
            else:
                body=n[3][i][1]; u=v.f[0]; bn=f'{site}.b{i}'; acc.append({'access':'payload-reference','phase':'AnalysisSelection','reference':v.ref,'obtained_reference':u.ref})
                bd={'activation':act,'analysis_site':s.place(d,o),'analysis_visit':vis,'binder':bn,'bound_at_prefix':s.commits,'branch_position':i,'reference':u.ref,'subject_origin':so,'subject_reference':v.ref}
                sel={'kind':'branch','position':i,'body':s.place(d,body),'binding':bd}; new={**env,bn:(u,bd)}
        else: body=None; sel={'kind':'Q-CaseNone','reference':s.none.ref}
        s.structure('analysis-select',d,o,act,**com,accesses=acc,selection=sel,subject_header=header(v),subject_origin=so,subject_reference=v.ref); s.open.pop()
        if body is None: return s.none,{**s.place(d,o),'visit':vis,'activation':act,'origin':'Q-CaseNone'},pay
        return s.ev(d,body,new,act)
    def call(s,d,o,n,env,act):
        got,_=s.operands(s.pa,'call',d,o,n[2],env,act,{'target':n[1]}); t=s.defs[n[1]]; ps=[f'{n[1]}.{p}' for p in t['parameters']]
        rdy=[{'position':i,'reference':v.ref,'paid_event':p,**({'origin':og} if og else {})} for i,(v,og,p) in enumerate(got,1)]; ruled='rules' in t
        def mk(q):
            s.act+=1; return {'activation':s.act,'definition':n[1],'bindings':[{'binder':b,'bound_by_commit':s.commits,'reference':g[0].ref} for b,g in zip(ps,got)]},None,None
        try: _,pay=s.event(d,o,'call',{'target':n[1],'child_sites':n[2],'formals':ps},act,1,0,{'requested':[1,0],'prepayment':rdy},'work',mk)
        except Stop as e:
            if ruled and e.phase=='WorkCheck': s.structure('rule-selection',d,o,act,phase='WorkCheck',ready_arguments=rdy,selection='unreached',target=n[1],visit=s.vis[f'{d}.{o}'])
            raise
        a2=s.act; K=s.commits
        if not ruled: r=s.ev(n[1],t['root'],{b:(g[0],{'binder':b,'bound_by_commit':K,'reference':g[0].ref}) for b,g in zip(ps,got)},a2); return r[0],None,pay
        rej=[]; com=dict(phase='RuleSelection',ready_arguments=rdy,target=n[1],visit=pay['visit'],call_commit_ordinal=K,callee_activation=a2)
        for ri,ru in enumerate(t['rules']):
            acc,sub,e2=[],[],{}; bad=None
            for pi,(pt,(v,og,py)) in enumerate(zip(ru['patterns'],got),1):
                arg=v; dep=0; A=lambda ac,r,**z:acc.append({'access':ac,'phase':'RuleSelection','parameter_position':pi,'payload_depth':dep,'reference':r,**z})
                while True:
                    if pt[0]=='var':
                        rec={'activation':a2,'argument_paid_event':py,'argument_reference':arg.ref,'binder':f'{n[1]}.r{ri}.{pt[1]}','bound_at_prefix':K,'parameter_position':pi,'payload_depth':dep,'reference':v.ref,'rule':ri,**({'argument_origin':og} if og else {})}
                        sub.append(rec); e2[rec['binder']]=(v,rec); break
                    A('pattern-header',v.ref,header=header(v)); want=[pt[1],s.choices[pt[1]],pt[2]]
                    if v.k!='case': bad={'payload_depth':dep,'reason':'non-case'}; break
                    ob=[v.ch[0],v.ch[1],v.ch[2]]
                    if ob!=want: bad={'payload_depth':dep,'reason':'different-tag','expected':want,'observed':ob}; break
                    u=v.f[0]; A('pattern-payload-reference',v.ref,obtained_reference=u.ref); dep+=1
                    if not pt[3]:
                        A('empty-payload-header',u.ref,header=header(u))
                        if u.k!='tuple' or u.f: bad={'payload_depth':dep,'reason':'non-empty-payload'}
                        break
                    v,pt=u,pt[3][0]
                if bad: rej.append({'accesses':acc,'discarded_bindings':sub,'failing_position':pi,'failure':bad,'rule':ri}); break
            if not bad:
                s.structure('rule-selection',d,o,act,**com,rejected=rej,selection='matched',selected={'accesses':acc,'body':s.place(n[1],ru['body']),'rule':ri,'substitution':sub})
                r=s.ev(n[1],ru['body'],e2,a2); return r[0],None,pay
        s.structure('rule-selection',d,o,act,**com,rejected=rej,selection='unmatched',failure={'argument_references':[g[0].ref for g in got],'definition':n[1],'held':[]}); raise Fail(n[1],[g[0] for g in got])
    def run(s):
        e=s.d['program']['entry']; f=s.defs[e]; b=f"{e}.{f['parameters'][0]}"; v=s.off; P={}; acc=[]
        shown=lambda v:v.n if v.k=='natural' else text(v)
        def look(v,ex):
            z={'phase':'Projection','observer':s.obs,'reference':v.ref,**ex}
            if v.k=='natural': acc.append({'access':'natural-payload',**z}); return
            acc.append({'access':'construction-header',**z})
            for i,u in enumerate(v.f,1): acc.append({'access':'construction-slot',**z,'position':i,'obtained_reference':u.ref}); look(u,ex)
        try:
            def mk(q): s.act=1; return {'activation':1,'definition':e,'bindings':[{'binder':b,'bound_by_commit':1,'reference':v.ref}]},None,None
            s.event(e,'entry','entry',{'binder':b,'handle':s.d['offered'][0],'reference':v.ref},None,1,0,{'requested':[1,0]},'work',mk)
            r=s.ev(e,f['root'],{b:(v,{'binder':b,'bound_by_commit':1,'reference':v.ref})},1)[0]; P['result']=shown(r); look(r,{})
        except Stop as x:
            st=x.args[0]; P['stop']={'cause':st['cause']} if 'cause' in st else {'axis':st['axis']}
            for (d,o,act,com) in reversed(s.open): s.structure('analysis-subject-cut',d,o,act,**com,stop=st)
        except Fail as x:
            P['failure']={'held':[],'payload':{'definition':x.args[0],'arguments':[shown(q) for q in x.args[1]]}}
            for i,q in enumerate(x.args[1],1): look(q,{'failure_argument':i})
        P.update(later_readable_state={},public_actions=[])
        if s.obs=='linked-exact': P['selected_debit'],P['available']=s.sample or ([0,0],[s.W,s.C])
        L={**s.env0,'kind':'public-projection','projection':P,'private_projection_accesses':acc}; del L['start_context']; s.out.append(dump(L)); return '\n'.join(s.out)+'\n'
def contrib(i,v): return {'access':'argument-contribution','phase':'OperandObtained','position':i,'reference':v.ref,'contribution':h(v)}

# ---------- the tables of MEMBERS.md
NOTE=[]                       # (kind, text) of every difference
def tables(txt):
    """anchor or heading -> list of (variant, {member:(when,form,value,line)})"""
    T=collections.OrderedDict(); cur=None; var=None; rows=None
    for n,l in enumerate(txt.split('\n'),1):
        if m:=re.match(r'<a id="t-([^"]+)"',l): cur=m[1]; T[cur]=[]; var=''; rows=None
        elif re.match(r'## ',l) and 'Line' not in l: cur=None
        elif m:=re.match(r'\*\*(.+?)\*\*$',l): var=m[1]; rows=None
        elif l.startswith('| Member') and cur: rows={}; T[cur].append((var,rows))
        elif l.startswith('| `') and rows is not None:
            c=[q.strip() for q in re.split(r'(?<!\\)\|',l)[1:-1]]
            if len(c)==4: rows[c[0].strip('`')]=(c[1],c[2],c[3],n)
        elif not l.startswith('|'): rows=None if l.strip() else rows
    return T
class Tables:
    def __init__(s,txt):
        s.T=tables(txt); s.seen=collections.Counter(); s.absent=collections.Counter(); s.bad=collections.Counter(); s.example={}
        T=s.T; T['branch_binding']=[q for q in T['source'] if q[0]=='local, of a branch']; T['rule_binding']=[q for q in T['source'] if q[0]=='local, of a rule']
        T['supplier']=T['origin']+T['paid_event']; T['publication']=[(v,{k:q for k,q in r.items() if k!='phase'}) for v,r in T['stage']]
        T['fragment']=[(v,{**r,'phase':('','`"Stage"`','',0)}) for v,r in T['stage']]
        for a in('quote','check','size','commit'): T['fragment']+=T.get('fragment-'+a,[])
    def form(s,f,v,p):
        f=f.strip()
        if m:=re.fullmatch(r'list of (.+)',f): return isinstance(v,list) and all(s.form(m[1],q,p+'/*') for q in v)
        if m:=re.fullmatch(r'`(.+)`',f):
            if '`' not in m[1]:
                try: return v==json.loads(m[1])
                except ValueError: return False
        if ' or ' in f: return any(s.form(q,v,p) for q in f.split(' or '))
        if m:=re.fullmatch(r'\[([^\]]+)\]\(#t-([^)]+)\)',f): return s.obj(m[2],v,p)
        num=lambda q:type(q) is int and q>=0; two=lambda ok:isinstance(v,list) and len(v)==2 and all(map(ok,v))
        return {'number':lambda:num(v),'text':lambda:isinstance(v,str),'truth':lambda:type(v) is bool,'pair':lambda:two(num),'map':lambda:isinstance(v,dict),'list':lambda:isinstance(v,list),
          'requested':lambda:two(lambda q:q is None or num(q)),'deficits':lambda:two(lambda q:q is None or num(q)),
          'reference':lambda:isinstance(v,str) or v in(ZERO,["builtin","empty-tuple"],["builtin","none"]) or isinstance(v,list) and len(v)==2 and v[0]=='formed' and num(v[1]) and v[1]>0}.get(f,lambda:s.unknown(f))()
    def unknown(s,f): s.bad['unknown form '+f]+=1; return True
    def obj(s,t,v,p):
        """exactly one table variant must fit: no member that isn't listed, every 'always' member there, every form right"""
        if not isinstance(v,dict): return False
        for var,r in s.T.get(t,[]):
            if set(v)<=set(r) and all(k in v for k,q in r.items() if not q[0]) and all(s.form(r[k][1],v[k],p+'/'+k) for k in v):
                for k in r: (s.seen if k in v else s.absent)[(t,var,k)]+=1
                return True
        return False
    def line(s,o):
        k=o['kind']
        if k=='private-structure':
            com=set('activation available batch committed_prefix definition kind observer occurrence site start start_context transition'.split()); tr=o['transition']
            rest={q:x for q,x in o.items() if q not in com}; r=[q for q in s.T['private-structure'] if tr in q[0]]
            ok=com<=set(o) and len(r)==1; t='private-structure'
            if ok:
                s.T['_line']=r; ok=s.obj('_line',rest,tr)
            t+=' '+tr
        else:
            t=k
            if k=='pre-entry':                # the page: the six members always, beside them the extras of table E3-d
                x='alternative catalogue_reference choice count path position expected observed variable operation profile'.split(); o={**o,'report':{q:v for q,v in o['report'].items() if q not in x}}
            ok=s.obj(k,o,k)
        if not ok:
            s.bad[t+' '+str(o.get('event',''))]+=1; s.example.setdefault(t,dump(o)[:3000])
        return ok

# ---------- the formula cells of EDITION.md, evaluated
def cells(ed,first):
    """rows of the table whose header line starts with `first`"""
    L=ed.split('\n'); i=next((i for i,l in enumerate(L) if l.startswith(first)),None)
    if i is None: NOTE.append(('PINS','no table '+first)); return {}
    o={}
    for n in range(i+2,len(L)):
        if not L[n].startswith('|'): break
        c=[q.strip() for q in L[n].split('|')[1:-1]]
        for k in re.findall(r'`([a-z.-]+)`',c[0]) or [c[0]]: o[k+c[0].split('`')[-1]]=(n+1,c)
    return o
def py(t):
    t=t.replace('−','-').replace('^','**').replace('≥','>=').replace('≠','!='); t=re.sub(r'\b(a)(b)\b|\b(x)(y)\b',lambda m:'a*b' if m[1] else 'x*y',t)
    t=re.sub(r'(\d)(?=[a-zA-Z(])',r'\1*',t); t=re.sub(r'(?<![a-z])([BKR])\(',r'\1*(',t); return re.sub(r'(?<![<>!=])=(?!=)','==',t)
def env(a,b,x=0,y=0,**k):
    e=dict(a=a,b=b,x=x,y=y,m=max(a,b),bits=bits,max=max,min=min,B=b+1,K=a-b+1,L=2**(b-1) if b>1 else 0,U=2**b-1); e.update(k); return e
def page_price(c,e):
    t=[re.sub(r'\s*\(\*\*PROPOSED\*\*\)','',q).split(', with')[0].split(', shown')[0].split(';')[0] for q in c]; g=lambda i:eval(py(t[i]),e)
    e['R']=g(2); e['p']=g(3); T=g(4); gm=g(5); q=t[6]
    c_=e['res'] if q=='bits of the result' else 1 if ' or 1 if x = 0'in ' '+q and e['x']==0 else eval(py(q.split(', or')[0]),{**e,'q':0,'r':0} if 'bits(q)' not in q else {**e,'q':e['x']//e['y'],'r':e['x']%e['y']})
    return e['R'],e['p'],T,gm,c_
def page_S(t,a,b):
    e=env(a,b)
    for cl in re.split(r'; |, else |\. ',t.replace('else ','else ')):
        cl=re.sub(r'^else ','',cl); m=re.match(r'(set \{(.*?)\}|interval (.+?)\.\.(.+?))(?: if (.+?))?$',cl)
        if not m: return None
        if m[5] and not eval(py(m[5]),e): continue
        if m[2]: return 'set',sorted(set(eval('['+py(m[2])+']',e)))
        return 'interval',eval(py(m[3]),e),eval(py(m[4]),e)

# ---------- own starts
def start(name,sites,pool,W,C,**k):
    D={'d':{'parameters':['p'],'root':'r','sites':sites}}; D.update(k.get('defs',{}))
    return {"admissions":{"h":k.get('h','x')},"batch":"Q","builtin_pool":k.get('bp',[]),"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P",
      "schedule":k.get('sched',"no-external-interruption"),"scope":"serial-root"},"declarations":k.get('decl',[]),"grant":{"C":C,"W":W},"offered":["h"],"pool":pool,"program":{"definitions":D,"entry":"d"},"selection":k.get('sel',["d","r",1]),"start":name}
def binary(op,x,y,W,C,**k):
    same=x==y; return start(f'{op}-{x if isinstance(x,int) else "t"}-{y if isinstance(y,int) else "t"}-{W}-{C}',{"r":["prim",op,["a","b"]],"a":["local","d.p"],"b":["literal","x" if same else "y"]},{"x":x} if same else {"x":x,"y":y},W,C,**k)
def own():
    V_=[0,1,2,3,4,5,7,8,15,16,255,256]
    for op in OPS:
        for x in V_:
            for y in V_:
                if random.random()<.45 and max(x,y)>5: continue
                big=binary(op,x,y,10**9,10**9); w,c=None,None
                r=Run(big,'ordinary').run().split('\n'); e=json.loads(r[3])
                if e['event']!=op or e['requested'] is None: continue
                w,c=e['requested']
                yield binary(op,x,y,w+3,c)                                     # just enough
                yield binary(op,x,y,w+2,random.choice([0,1,c-1 if c else 0,c,c+1]))  # one work short, D against several C
                if c: yield binary(op,x,y,w+3,c-1)
                if random.random()<.25: yield binary(op,x,y,w+3,c,sched={"selection":["d","r",1],"after":random.choice(["before-quote","hold","commit"]),"cause":"c"})
    for x in(0,1,2,5,9):                                                    # shl: certificate edge and joining pieces
        for y in(2,3,4,7,8,31,32,2**20-1,2**20):
            b=bits(y); a=bits(x); L=2**(b-1)
            for W in{2**(b-2)-1,2**(b-2),2**(b-3) if b>2 else 0,1,2}:
                for C in{0,1,2,L,a+L-1,a+L,a+2*L-1,a+2*L}: yield binary('shl',x,y,max(0,W)+3,C)
    for y in(5,6,2**64,2**65-1): yield binary('shr',9,y,99,1); yield binary('shr',9,y,8,0); yield binary('shr',9,y,99,0)
    t=["tuple",["y"]]; e0=["tuple",[]]
    for op in OPS:
        for pool in({"x":t,"y":0},{"x":e0,"y":3},{"x":3,"y":e0},{"x":["case","option",2,1,"y"],"y":4}):
            for W in(4,99): yield start('wk-'+op,{"r":["prim",op,["a","b"]],"a":["local","d.p"],"b":["literal","y"]},pool,W,0)
        # one child written twice: a read, a formation, a bare result through a call; computed zeros
        for kid in(["literal","y"],["prim","mul",["u","v"]],["call","f",["u"]],["prim","divmod",["u","v"]]):
            need={"u":["local","d.p"]} if kid[0]!='literal' else {}; need.update({"v":["literal","y"]} if kid[0]=='prim' else {})
            yield start('shared-'+op,{"r":["prim",op,["k","k"]],"k":kid,**need},{"x":6,"y":2},9999,99,defs={"f":{"parameters":["q"],"root":"r","sites":{"r":["prim","xor",["s","s"]],"s":["local","f.q"]}}},sel=["d","k",2])
        yield start('zero-'+op,{"r":["prim",op,["u","z"]],"u":["local","d.p"],"z":["prim","xor",["v","v"]],"v":["literal","y"]},{"x":7,"y":2},9999,99)
        yield start('bare-'+op,{"r":["call","g",["n"]],"n":["case_of","u","truth",[],"e"],"u":["local","d.p"],"e":["literal","y"]},{"x":7,"y":2},9999,99,defs={"g":{"parameters":["q"],"rules":[{"patterns":[["var","t"]],"body":"r"}],"sites":{"r":["prim",op,["a","a"]],"a":["local","g.r0.t"]}}})
        # let, analysis, rule and a pending frame around the operation
        prog={"r":["tuple",["l","g"]],"l":["let","i","c"],"i":["prim",op,["u","u"]],"u":["local","d.p"],"c":["case_of","s","order",[[1,"b"]],"e"],"s":["prim","compare",["m","n"]],"m":["local","d.l"],"n":["literal","y"],"b":["local","d.c.b0"],"e":["prim",op,["o","q"]],"o":["local","d.l"],"q":["literal","y"],
              "g":["call","f",["j"]],"j":["case","L",1,"k"],"k":["case","L",0,"z"],"z":["tuple",[]]}
        f={"f":{"parameters":["q"],"rules":[{"patterns":[["con","L",0,[]]],"body":"a"},{"patterns":[["con","L",1,[["var","t"]]]],"body":"b"}],"sites":{"a":["literal","y"],"b":["prim",op,["c","e"]],"c":["literal","y"],"e":["call","f",["g"]],"g":["local","f.r1.t"]}}}
        for x,y in((5,3),(0,3),(3,0)):
            full=start('frames-'+op,prog,{"x":x,"y":y},99999,999,defs=f,decl=[["L",3]]); yield full
            for W in range(5,330,17): yield start('frames-'+op,prog,{"x":x,"y":y},W,random.choice([3,9,99]),defs=f,decl=[["L",3]],sel=["f","b",1])
            for h_ in("before-quote","hold","commit"):
                for q in(["f","b",1],["d","i",1],["d","g",1],["d","r",1]): yield start('frames-'+op,prog,{"x":x,"y":y},99999,999,defs=f,decl=[["L",3]],sched={"selection":q,"after":h_,"cause":"c"})
        yield start('fail-'+op,{**{q:v for q,v in prog.items() if q!='z'},"k":["prim",op,["w","w2"]],"w":["literal","y"],"w2":["literal","y"]},{"x":5,"y":3},9999,99,defs=f,decl=[["L",3]])
def names():
    """E4-c: which constant a comparison and a wrong kind take"""
    s={"r":["tuple",["a","t"]],"a":["prim","compare",["l","m"]],"l":["local","d.p"],"m":["literal","y"],"t":["prim","mul",["u","v"]],"u":["tuple",[]],"v":["literal","y"]}; e0=["tuple",[]]; N=["case","option",2,0,"e"]
    for pool,k in(({"x":5,"y":3},{}),({"x":5,"y":3,"e":e0},{}),({"x":5,"y":3,"e":e0},{'bp':["e"]}),({"x":5,"y":3,"e":e0,"n":N},{'bp':["n"]}),({"x":5,"y":3,"e":e0,"n":N},{'bp':["e"]}),({"x":5,"y":3,"q":0},{}),
      ({"x":5,"y":3,"e":e0},{'defs':{"f":{"parameters":["q"],"root":"r","sites":{"r":["literal","e"]}}}})): yield start('names',s,pool,999,99,**k)

def claims(ev):
    """the starts behind the rows of PAGE.md: prints what the evaluator writes"""
    def go(d,o='ordinary',prof=None):
        if prof: d['context']['descriptors']['profile']=prof
        b=dump(d).encode(); r=subprocess.run([ev,d['batch']+'/'+d['start'],o,'program-stdin',str(len(b))],input=b,capture_output=True); return r.returncode,[json.loads(l) for l in r.stdout.decode().split('\n') if l],r.stderr.decode().strip()[:90]
    e=lambda r:next(l for l in r[1] if l['site']=='d.r') if r[1] and r[0]==0 else r; X=["local","d.p"]; Y=["literal","y"]; sayall=[]; say=lambda k,*v:sayall.append((k,*v))
    q=e(go(binary('mul',["tuple",["y"]],3,99,9))); say('1 wrong kind: Stage',q['fragments'][3],'| slots of no formed value')
    say('2 mul 2,2 and 3,3 (same widths): requested',e(go(binary('mul',2,2,99,9)))['requested'],e(go(binary('mul',3,3,99,9)))['requested'])
    say('3 shl 1<<1 and 255<<1: R',[e(go(binary('shl',x,1 if x>1 else 1,999,99)))['fragments'][0]['e4_price']['R'] for x in(1,255)],'divmod 5/0: T',e(go(binary('divmod',5,0,99,9)))['fragments'][0]['e4_price']['T'])
    bad={"f":{"parameters":["q"],"root":"r","sites":{"r":["prim","mul",["a","b"]],"a":["local","f.q"],"b":["case_of","c","truth",[],"g"],"c":["local","f.q"],"g":["local","f.q"]}}}
    s0={"r":["prim","mul",["a","b"]],"a":X,"b":Y}; r=go(start('dead',s0,{"x":5,"y":3},99,9,defs=bad)); say('4 analysis operand in a definition no call reaches: exit',r[0],'lines',len(r[1]))
    r=go(start('live',{"r":["prim","mul",["a","b"]],"a":X,"b":["case_of","c","truth",[],"g"],"c":Y,"g":Y},{"x":5,"y":3},99,9)); say('4 the same in the entry: exit',r[0],'lines',len(r[1]),r[2])
    d=binary('divmod',5,3,999,99); d['divmod']='x'; say('5 document member divmod:',*go(d)[::2]); d=binary('mul',5,3,999,99); d['admission_mode']='program-choice-roots'; say('5 document member admission_mode:',*go(d)[::2])
    q=e(go(binary('mul',5,3,999,99,sched={"selection":["d","r",1],"after":"before-quote","cause":"c"}))); say('6 stop before the quote: primitive there?','primitive' in q,'phase',q['phase'])
    q=e(go(binary('divmod',4,2,10,9))); say('7 divmod widths 3,2 refused: S',q['fragments'][1]['width_evidence']['possible_widths'],'c that occur',sorted({3+bits(x//y)+bits(x%y) for x in range(4,8) for y in(2,3)}))
    for W in(4,5): q=e(go(binary('shl',1,4,W,9))); say('8 shl 1<<4, grant W',W,': balances_before',q['balances_before'],'requested',q['requested'])
    q=e(go(start('t',{"r":["tuple",["a","b"]],"a":X,"b":Y},{"x":5,"y":3},99,9))); say('9 header of a formed tuple',q['fragments'][3]['header'])
    for c in('"','\\'): say('10 a text with',c,': exit',*go(start('q'+c,s0,{"x":5,"y":3},99,9))[::2])
    for x,y,W,C,want in((7,1,4096,7,[3997,0]),(7,3,4096,5,[4093,5]),(7,3,4096,6,[3993,0]),(7,7,4096,5,[3993,0]),(1208925819614629174706179,8,8192,83,[5433,0]),(7,3,103,6,[0,0])): q=e(go(binary('divmod',x,y,W,C))); say('11 DIVISION-PRICE section 4:',x,'/',y,q['requested'],q['phase'],'left',q['settled'],'as the page says' if q['settled']==want else 'NOT as the page')
    print('CLAIMS:'); [print(' ',*v) for v in sayall]

def main():
    ev,D=sys.argv[1],pathlib.Path(sys.argv[2]); random.seed(20261223); ed=(D/'EDITION.md').read_text(); mem=(D/'MEMBERS.md').read_text(); T=Tables(mem)
    for f in sorted(D.glob('*.md')):
        t=f.read_text()
        for n,l in enumerate(t.split('\n'),1):
            for u in re.findall(r'\]\(([^)]+)\)',l):
                if (f'id="{u[1:]}"' not in t) if u[0]=='#' else not (f.parent/u.split('#')[0]).exists(): NOTE.append(('LINK',f'{f.name}:{n} no target {u}'))
    P=cells(ed,'| Row | When | R |'); Sx=cells(ed,'| Row | S |')
    # rows whose text the model encodes by hand: a changed text needs a changed model
    import hashlib
    for first,want in(('| Row | Size pass |','DIGITS'),('| Kind of row | Phases','PHASES')):
        got=hashlib.sha256('\n'.join('|'.join(c) for _,c in dict.fromkeys((n,tuple(c)) for n,c in cells(ed,first).values())).encode()).hexdigest()[:16]
        if got!=PINS[want]: NOTE.append(('PINS',f'{want}: text is {got}, the model was written for {PINS[want]}'))
    def prices(e):
        for f in e['fragments']:
            if 'e4_price' not in f or 'R' not in f['e4_price'] or 'contributions' in f['e4_price']: continue
            q=f['e4_price']; a,b=q['a'],q['b']; row=q['route']; hd=f['operand_headers']; key=row+(', far' if 'header_size' in f else ', near') if row=='shr.natural' else row
            n,c=P.get(key,(0,None))
            if c is None: NOTE.append(('PINS','no price row '+key)); return
            x,y=OPER.get(id(e),(None,None))
            if x is None: return
            R,p,t,g,cc=page_price(c,env(a,b,x,y,res=RES.get(id(e),0)))
            if (R,p,t,g)!=(q['R'],q['p'],q['T'],q['gamma']): NOTE.append(('PRICE',f'EDITION.md:{n} {row} a={a} b={b}: page {R,p,t,g}, record {q["R"],q["p"],q["T"],q["gamma"]}'))
            s=next((z['construction'] for z in e['fragments'] if z['phase']=='SizePass'),None) or (e['requested'] or [0,None])[1]
            if s is not None and e['phase']!='WorkCheck' and s!=cc: NOTE.append(('PRICE',f'EDITION.md:{n} {row} x={x} y={y}: page c={cc}, record {s}'))
        k=next((z for z in e['fragments'] if 'width_evidence' in z and 'work_certificate' not in z),None)
        if k:
            z=e['fragments'][0]; hd=z['operand_headers']; a,b=hd[0]['width'],hd[1]['width']; w=k['width_evidence']; row=w['symbolic_deficit']['price_row']; row+='.natural' if row in('add','sub') else ''
            key={'shr.natural':row+(', far' if 'header_size' in z else ', near'),'shl.natural':row+(', a ≥ 2' if a>1 else ', a = 1, b = 1' if b==1 else ', a = 1, b ≥ 2')}.get(row,row); n,c=Sx.get(key,(0,None))
            g=w['possible_widths']; g=(g['kind'],g['members']) if g['kind']=='set' else (g['kind'],g['lower'],g['upper'])if g['kind']=='interval' else ('point-interval',g['point'],g['lower'],g['upper'])
            s=None if c is None else (('point-interval',1,1+2**(b-1),2**b) if c[1]=='point 1 and interval 1+L..1+U' else page_S(c[1].replace('R','(a+4)').split('. This')[0].split(', with')[0],a,b))
            if s!=g: NOTE.append(('S',f'EDITION.md:{n} {key} a={a} b={b}: page {s}, record {g}'))
    OPER,RES={},{}; n=collections.Counter(); first={}
    def one(d,b):
        o=random.choice(['ordinary','linked-exact']); r=subprocess.run([ev,d['batch']+'/'+d['start'],o,'program-stdin',str(len(b))],input=b,capture_output=True); n['runs']+=1
        if r.returncode: n[f'exit {r.returncode}']+=1; NOTE.append(('EXIT',d['start'].split('-')[0]+': '+r.stderr.decode().strip()[:70])); return
        L=[json.loads(l) for l in r.stdout.decode().split('\n') if l]
        for l in L:
            T.line(l)
            if l['kind']=='private-event': n['ends '+l['phase']]+=1
        if len(L)>=4 and d['start'].count('-')>=3 and L[3].get('event') in NEW:    # own binary starts: x and y are known
            q=d['pool']; x=q['x']; y=q.get('y',x)
            if isinstance(x,int) and isinstance(y,int):
                OPER.clear(); RES.clear(); OPER[id(L[3])]=(x,y); res=L[-1]['projection'].get('result'); g={'and':x&y,'or':x|y,'xor':x^y}.get(L[3]['event']); RES[id(L[3])]=bits(g) if g is not None else 0; prices(L[3])
        elif len(L)>=4 and d['start'].count('-')>=3 and L[3].get('event') in OPS: prices(L[3])
        if L[0]['kind']=='pre-entry': n['pre-entry']+=1; return
        try: m=Run(d,o).run()
        except Capped: n['model capped']+=1; return
        if m.encode()==r.stdout: n['same bytes']+=1
        else:
            n['DIFFERENT']+=1; A,B=m.split('\n'),r.stdout.decode().split('\n'); i,(p,q)=next((i,z) for i,z in enumerate(itertools.zip_longest(A,B,fillvalue='')) if z[0]!=z[1]); k=next((k for k in range(min(len(p),len(q))) if p[k]!=q[k]),0)
            first.setdefault((json.loads(q or '{}').get('event'),p[max(0,k-40):k]),f"{d['start']} line {i+1}\n   page      ..{p[max(0,k-60):k+100]}\n   evaluator ..{q[max(0,k-60):k+100]}")
    for g in(own(),names()):
        for d in g: one(d,dump(d).encode())
    for d in(start('p1',{"r":["literal","y"]},{"x":1,"y":2},9,9),):                # pre-entry lines
        del d['grant']['C']; one(d,dump(d).encode())
        d['grant']['C']=1; d['program']['definitions']['d']['sites']={"r":["case","zz",0,"a"],"a":["literal","y"]}; one(d,dump(d).encode())
    for f in sys.argv[3:]:
        L=[l[l.index('{'):] for l in open(f).read().split('\n') if l.strip()]
        for t in random.sample(L,min(100,len(L))): one(json.loads(t),t.encode())
    claims(ev); print('runs:',dict(n)); c=collections.Counter(NOTE)
    print('TABLES: objects that fit no table of MEMBERS.md:',dict(T.bad) or 'none'); [print('  e.g.',k,v[:300]) for k,v in list(T.example.items())[:3]]
    miss=[f'{t}/{v}/{k}' for t,z in T.T.items() if t not in('_line','supplier','branch_binding','rule_binding','publication') and not t.startswith('private-structure') for v,r in z for k in r if not T.seen[(t if t not in('stage',) and not t.startswith('fragment-') else 'fragment',v,k)]]
    print('TABLES: members never met:',miss or 'none'); miss2=[k for t,z in T.T.items() if t=='private-structure' for v,r in z for k in r if not T.seen['_line',v,k]]; print('TABLES: members between events never met:',miss2 or 'none')
    print('MODEL: first differences:'); [print(' ',v) for v in list(first.values())[:8]]
    print('NOTES (links, refused documents, prices, S, pins):'); [print(' ',v,k[0],k[1]) for k,v in list(c.items())[:40]]
    bad=bool(T.bad or n['DIFFERENT'] or any(k[0] not in('LINK','EXIT') for k in c)); print('RESULT:','DIFFERENCES' if bad else 'records agree; see NOTES for dead links'); CODE.append(int(bad))
PINS={'DIGITS':'c25c40ad00f0808b','PHASES':'a4b24b567b1646fe'}; CODE=[]
if __name__=='__main__':
    t=threading.Thread(target=main); t.start(); t.join(); sys.exit(CODE[0] if CODE else 3)
