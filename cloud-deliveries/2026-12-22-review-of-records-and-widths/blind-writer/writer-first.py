"""usage: writer.py <document file or -> <ordinary|linked-exact>
Writes the E3 record. Document errors are checked only in part (see QUESTIONS.md)."""
import sys, json, threading
CZ=["canonical","natural-zero"]
NAT={'add':'natural_add_price','sub':'natural_sub_price'}
def bits(n): return max(1,n.bit_length())
def dumps(o): return json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n'
def key(r): return json.dumps(r)
class Tool(Exception): pass          # exit 2, no records
class Cut(Exception):
    def __init__(s,stop): s.stop=stop
class Fail(Exception):
    def __init__(s,d,refs): s.d=d; s.refs=refs
class Val:
    def __init__(s,ref,paid,origin=None): s.ref=ref; s.paid=paid; s.origin=origin

def pairs(ps):
    d={}
    for k,v in ps:
        if k in d: raise Tool('duplicate member')
        d[k]=v
    return d

class Run:
    def __init__(s,doc,obs):
        s.doc=doc; s.obs=obs; s.out=[]
        s.ctx=doc['context']; s.prog=doc['program']; s.defs=s.prog['definitions']; s.pool=doc['pool']
        s.profile=s.ctx['descriptors']['profile']
        if s.profile not in('a3a-pair','a3b-pair'): raise Tool('profile')
        dec=doc['declarations']; s.decl=[list(x) for x in (dec.items() if isinstance(dec,dict) else dec)]
    def head(s,kind): return {'batch':s.doc['batch'],'start':s.doc['start'],'observer':s.obs,'kind':kind}
    def emit(s,o): s.out.append(dumps(o))
    def so(s,d,o): return {'definition':d,'occurrence':o,'site':d+'.'+o}

    # ---- pre-entry
    def grounds(s):
        g=[]; ctx=s.ctx; doc=s.doc
        def add(cat,cause,kind,loc,**x): g.append((cat,cause,dict(loc,kind=kind),x))
        gr=doc['grant']
        if 'W' not in gr or 'C' not in gr: add('configuration','missing-required-grant','export',{'export':ctx['export']})
        if s.obs=='linked-exact':
            d,o,v=doc['selection']; L={'selection':doc['selection']}
            if v==0: add('configuration','visit-zero','selection',L)
            if d not in s.defs or (o!='entry' and o not in s.defs[d]['sites']): add('configuration','unknown-occurrence','selection',L)
            elif (o=='entry' and d!=s.prog['entry']) or (o!='entry' and s.defs[d]['sites'][o][0] in('let','case_of')): add('admission','structural-selection','selection',L)
        for h in doc['offered']:
            if h not in doc['admissions']: add('admission','unadmitted-handle','handle',{'admission_map':ctx['admission_map'],'offered':doc['offered']})
        built={'option':2,'order':3,'truth':2}; seen=set(); cnt={}
        for i,(n,c) in enumerate(s.decl):
            if n in built: add('admission','built-in-choice-redeclared','declaration',{'declaration_position':i},choice=n)
            elif n in seen: add('admission','duplicate-choice-declaration','declaration',{'declaration_position':i},choice=n)
            seen.add(n); cnt.setdefault(n,[]).append(c)
        res=dict(built)
        for n in built:
            if n in cnt: res[n]=None
        for n,cs in cnt.items():
            if n not in built: res[n]=cs[0] if len(cs)==1 else None
        s.choices={n:c for n,c in res.items() if c is not None}
        def walk(label,path,kind,loc):
            e=s.pool[label]; path=path+[label]
            if isinstance(e,int) or e[0]=='natural': return
            if e[0]=='tuple':
                for r in e[1]: walk(r,path,kind,loc)
                return
            _,n,c,j,p=e; x=dict(alternative=j,catalogue_reference=label,choice=n,count=c,path=path)
            if n not in res or (res[n] is not None and res[n]!=c): add('admission','choice-descriptor-outside-program',kind,loc,**x)
            if j>=c: add('admission','root-case-number-out-of-range',kind,loc,**x)
            walk(p,path,kind,loc)
        for h in doc['offered']:
            if h in doc['admissions']: r=doc['admissions'][h]; walk(r,[],'input',{'handle':h,'reference':r})
        for r in doc['builtin_pool']: walk(r,[],'builtin',{'reference':r})
        for d,df in s.defs.items():
            for o,n in df['sites'].items():
                L={'definition':d,'occurrence':o}
                if n[0]=='literal': walk(n[1],[],'literal',dict(L,reference=n[1],site=d+'.'+o))
                elif n[0]=='case':
                    c=res.get(n[1],-1)
                    if c==-1: add('admission','undeclared-choice','constructor',L,choice=n[1],alternative=n[2])
                    elif c is not None and n[2]>=c: add('admission','case-number-out-of-range','constructor',L,choice=n[1],alternative=n[2],count=c)
                elif n[0]=='case_of':
                    c=res.get(n[2],-1); sn=set()
                    if s.profile=='a3a-pair': add('profile','missing-operation-row','occurrence',L,operation='analysis',profile=s.profile)
                    if c==-1: add('admission','undeclared-analysis-choice','occurrence',L,choice=n[2])
                    ok=isinstance(c,int) and c>=0
                    for i,(j,_) in enumerate(n[3]):
                        x=dict(choice=n[2],position=i,alternative=j)
                        if ok: x['count']=c
                        if j in sn: add('admission','duplicate-branch-number','occurrence',L,**x)
                        sn.add(j)
                        if ok and j>=c: add('admission','branch-number-out-of-range','occurrence',L,**x)
                    if ok and n[4] is None and len([j for j in sn if j<c])<c: add('admission','incomplete-case-coverage','occurrence',L)
            if 'rules' in df:
                if s.profile=='a3a-pair': add('profile','missing-operation-row','definition',{'definition':d},operation='rule-selection',profile=s.profile)
                if not df['rules']: add('admission','empty-rule-definition','definition',{'definition':d})
                for ri,ru in enumerate(df['rules']):
                    if len(ru['patterns'])!=len(df['parameters']): add('admission','rule-head-arity','rule-head',{'definition':d,'rule':ri},expected=len(df['parameters']),observed=len(ru['patterns']))
                    vs=set()
                    for pi,p in enumerate(ru['patterns'],1):
                        dep=0
                        while True:
                            H={'definition':d,'rule':ri,'parameter_position':pi,'payload_depth':dep}
                            if p[0]=='var':
                                if p[1] in vs: add('admission','duplicate-pattern-variable','rule-head',H,variable=p[1])
                                vs.add(p[1]); break
                            c=res.get(p[1],-1)
                            if c==-1: add('admission','undeclared-pattern-choice','rule-head',H,choice=p[1])
                            elif c is not None and p[2]>=c: add('admission','pattern-alternative-out-of-range','rule-head',H,choice=p[1],alternative=p[2],count=c)
                            if not p[3]: break
                            p=p[3][0]; dep+=1
        return g
    def children(s,n):
        k=n[0]
        if k in('local','literal'): return []
        if k=='call' or k=='prim': return n[2]
        if k=='tuple': return n[1]
        if k in('let','get'): return [n[1],n[2]]
        if k=='length': return [n[1]]
        if k=='case': return [n[3]]
        return [n[1]]+[b for _,b in n[3]]+([n[4]] if n[4] is not None else [])
    def b14(s):
        todo=[s.prog['entry']]; seen=set(todo)
        while todo:
            df=s.defs[todo.pop()]; S=df['sites']; st=[]
            if 'root' in df: st=[df['root']]
            else:
                for r in df['rules']:
                    st.append(r['body'])
                    if all(p[0]=='var' for p in r['patterns']): break
            while st:
                n=S[st.pop()]; st+=s.children(n)
                if n[0]=='call' and n[1] not in seen: seen.add(n[1]); todo.append(n[1])
                if n[0] in('prim','get','length'):
                    for c in s.children(n):
                        m=S[c]
                        while m[0]=='let': m=S[m[2]]
                        if m[0]=='case_of': raise Tool('analysis as a primitive operand')
    # ---- values
    def seed(s):
        s.kind={}; s.index={}; s.label={}; s.next=1; pool=s.pool
        def nat(e): return e if isinstance(e,int) else (int(e[2][::-1],2) if e[0]=='natural' else None)
        for l,e in pool.items():
            n=nat(e)
            if n is not None: s.install(CZ if n==0 else l,('n',n)); s.label[l]=CZ if n==0 else l
        s.has_zero=any(nat(e)==0 for e in pool.values())
        def root(l):
            if l in s.label: return s.label[l]
            e=pool[l]; s.label[l]=l
            if e[0]=='tuple': v=('t',[root(r) for r in e[1]])
            else: v=('c',e[1],e[2],e[3],root(e[4]))
            s.install(l,v); return l
        s.input=root(s.doc['admissions'][s.doc['offered'][0]])
        for df in s.defs.values():
            for n in df['sites'].values():
                if n[0]=='literal': root(n[1])
        for r in s.doc['builtin_pool']: root(r)
        def const(v,name):
            if key(v) not in s.index: s.install(name,v)
            return s.index[key(v)]
        s.empty=const(('t',[]),['builtin','empty-tuple']); s.none=const(('c','option',2,0,s.empty),['builtin','none'])
    def install(s,ref,v): s.kind[key(ref)]=v; s.index[key(v)]=ref
    def v(s,ref): return s.kind[key(ref)]
    def h(s,ref):
        v=s.v(ref); return bits(v[1]) if v[0]=='n' else 1
    def header(s,ref): return s.hd(s.v(ref))
    def hd(s,v):
        if v[0]=='n': return {'kind':'natural'}
        if v[0]=='t': return {'kind':'tuple','arity':len(v[1])}
        return {'kind':'case','choice':v[1],'count':v[2],'alternative':v[3]}
    def look(s,v):   # (reference, interned); a miss is installed at Commit
        return (s.index[key(v)],True) if key(v) in s.index else (['formed',s.next],False)
    # ---- run
    def start_context(s):
        c=dict(s.ctx); d=s.doc
        c.update(offered=d['offered'],selection=d['selection'],choices=s.choices,entry=s.prog['entry'],grant=d['grant'],admitted_input=s.input)
        if s.has_zero: c['canonical_zero']=CZ
        if s.profile=='a3b-pair':
            hc={n:('all-variable-head' if any(all(p[0]=='var' for p in r['patterns']) for r in f['rules']) else 'coverage-unestablished') for n,f in s.defs.items() if 'rules' in f}
            c['meaning_manifest']={'head_coverage':hc,'possible_effects':['unmatched-call'] if 'coverage-unestablished' in hc.values() else []}
        return c
    def go(s):
        g=s.grounds()
        if len(g)>1: raise Tool('%d pre-entry faults'%len(g))
        if g:
            cat,cause,loc,x=g[0]
            s.emit(dict(s.head('pre-entry'),report=dict(x,category=cat,cause=cause,detail=cause,phase='pre-entry',subject={'kind':'program','program':s.ctx['program']},locus=loc))); return
        s.b14(); s.seed(); s.sc=s.start_context()
        gr=s.doc['grant']; s.avail=[gr['W'],gr['C']]; s.n=0; s.sum=[0,0]; s.last=[0,0]; s.visits={}; s.act=1
        s.args=[]; s.prims=[]; s.cons=[]; s.subjects=[]; s.sample=None
        sch=s.ctx['schedule']; s.sched=sch if isinstance(sch,dict) else None
        d=s.prog['entry']; p=d+'.'+s.defs[d]['parameters'][0]; acc=[]; pr={'public_actions':[],'later_readable_state':{}}
        try:
            src={'binder':p,'handle':s.doc['offered'][0],'reference':s.input}
            stage=lambda: ({'activation':1,'definition':d,'bindings':[{'binder':p,'bound_by_commit':s.n+1,'reference':s.input}]},None)
            s.event(d,'entry',None,'entry',src,[1,0],{'operand_headers':[]},stage)
            r=s.ev(d,s.defs[d]['root'],{p:{'binder':p,'bound_by_commit':s.n,'reference':s.input}},1)
            pr['result']=s.show(r.ref,acc,{})
        except Cut as c:
            for x in reversed(s.subjects): s.structure('analysis-subject-cut',**dict(x,stop=c.stop))
            pr['stop']={'axis':c.stop['axis']} if 'axis' in c.stop else {'cause':c.stop['cause']}
        except Fail as f:
            pr['failure']={'held':[],'payload':{'definition':f.d,'arguments':[s.show(r,acc,{'failure_argument':i}) for i,r in enumerate(f.refs,1)]}}
        if s.obs=='linked-exact': pr['selected_debit'],pr['available']=s.sample or ([0,0],s.avail)
        s.emit(dict(s.head('public-projection'),projection=pr,private_projection_accesses=acc))
    def show(s,ref,acc,x):
        def text(ref):
            v=s.v(ref); b=dict(x,phase='Projection',observer=s.obs,reference=ref)
            if v[0]=='n': acc.append(dict(b,access='natural-payload')); return str(v[1])
            acc.append(dict(b,access='construction-header')); parts=[]
            for i,r in enumerate(v[1] if v[0]=='t' else [v[4]],1):
                acc.append(dict(b,access='construction-slot',position=i,obtained_reference=r)); parts.append(text(r))
            return '⟨'+','.join(parts)+'⟩' if v[0]=='t' else '%s.%d(%s)'%(v[1],v[3],parts[0])
        t=text(ref); v=s.v(ref); return v[1] if v[0]=='n' else t
    def visit(s,d,o): k=(d,o); s.visits[k]=s.visits.get(k,0)+1; return s.visits[k]
    def structure(s,transition,**x):
        s.emit(dict(s.head('private-structure'),start_context=s.sc,transition=transition,available=s.avail,committed_prefix=s.n,**x))
    def done(s,pos,v,site=None):
        r={'position':pos,'reference':v.ref}
        if v.origin: r['origin']=v.origin
        else: r['paid_event']=v.paid
        if site: r['site']=site
        return r

    def event(s,d,o,act,name,source,req,quote,stage,check='WorkCheck',arith=None,prim=None,wrong=False,position=None):
        """stage() -> (Stage members, value to install or None). Returns the paid event."""
        vis=s.visit(d,o); so=s.so(d,o); W,C=s.avail; before=[W,C]; w,c=req
        L=dict(s.head('private-event'),start_context=s.sc,visit=vis,activation=act,event=name,source=source,initial=[s.doc['grant']['W'],s.doc['grant']['C']],
               balances_before=before,committed_prefix_before=s.n,outstanding=[0,0],held_account=[],request_prefix=[],trail_prefix=[],
               pending_arguments=s.args,holds_reached=[],holds_released=[],holds_consumed=[],**so)
        if s.prims: L['pending_primitives']=s.prims
        if s.cons: L['pending_construction']=s.cons
        F=L['fragments']=[]
        un='unreached'
        if prim: L['primitive']={'position_check':un,'result_source':un,'route':un}
        def frag(ph,**x): F.append(dict(x,phase=ph))
        def hs(after,out,stg=None):
            st=dict(so,visit=vis,after=after,cause=s.sched['cause'],phase='HostStop',committed_prefix=s.n,committed_pair=s.sum,outstanding_at_stop=out)
            if stg: st['scheduled_stage']=stg
            return st
        def unpaid(stop):
            L.update(attempted_debit=None,debit_attempted=False,event_debit=[0,0],latest_debit=s.last,settled=before,committed_prefix_after=s.n,committed_pair=s.sum,phase=stop['phase'],terminal={'stop':stop})
            s.emit(L); 
            if name=='call' and 'rules' in s.defs[source['target']] and 'axis' in stop: s.unreached(d,o,vis,act,source['target'],quote['prepayment'])
            raise Cut(stop)
        def short(axis,ph): unpaid(dict(so,visit=vis,axis=axis,phase=ph,limiting_scope=s.ctx['scope']))
        hook=s.sched['after'] if s.sched and s.sched['selection']==[d,o,vis] else None
        if hook=='before-quote':
            L.pop('primitive',None); L.update(requested=None,deficits=None,pending_primitives=s.prims,pending_loops=[]); unpaid(hs(hook,[0,0]))
        frag('Quote',requested=[w,None] if arith else [w,c],**quote)
        L['requested']=[w,c]; L['deficits']=[max(0,w-W),max(0,c-C)]
        if arith:
            if w>W:
                ev=s.width_evidence(arith,C,dict(so,visit=vis)); L['requested']=[w,ev['exact_width']]; L['deficits']=[w-W,ev['exact_deficit']]
                frag('WorkCheck',affordable=False,size_pass=un,width_evidence=ev); short('work','WorkCheck')
            frag('WorkCheck',affordable=True); frag('WorkHold',pair=[w,0],unreserved=[W-w,C]); L['holds_reached'].append([w,0])
            x,y,rx,ry=arith[1:]; rd=[]
            for i in range(max(bits(x),bits(y))):
                for p,n,r in((1,x,rx),(2,y,ry)):
                    if i<bits(n): rd.append({'position':p,'index':i,'digit':n>>i&1,'reference':r})
            frag('SizePass',construction=c,digit_reads=rd)
            if c>C:
                frag('ConstructionCheck',affordable=False,deficit=c-C); frag('Release',pair=[w,0]); L['holds_released']=[[w,0]]; short('construction','ConstructionCheck')
        elif check=='PairCheck':
            frag(check,work_affordable=w<=W,construction_affordable=c<=C)
            if w>W or c>C: short('work' if w>W else 'construction',check)
        else:
            frag(check,affordable=w<=W)
            if w>W: short('work',check)
        free=[W-w,C-c]
        if arith: frag('FullHold',pair=[w,c],unreserved=free,replaces=[w,0])
        else: frag('FullHold',pair=[w,c],unreserved=free)
        L['holds_reached'].append([w,c])
        if hook=='hold':
            frag('HostStop',after='hold',cause=s.sched['cause'],outstanding=[w,c]); frag('Release',pair=[w,c]); L['holds_released']=[[w,c]]
            if arith: L['primitive']['route']='natural-'+name
            unpaid(hs(hook,[w,c],'after_full_hold'))
        if position: frag('PositionCheck',**position)
        st,new=stage(); frag('Stage',**st)
        if new is not None: s.install(st['reference'],new); s.next+=1
        s.n+=1; s.avail=free; s.sum=[s.sum[0]+w,s.sum[1]+c]; s.last=[w,c]
        pe=dict(so,visit=vis,activation=1 if act is None else act,commit_ordinal=s.n)
        frag('Commit',debit=[w,c],paid_event=pe,publication=st)
        if prim:
            rt,k=('wrong-kind','admitted-none') if wrong else prim
            L['primitive']={'position_check':un,'result_source':{'kind':k,'reference':st['reference']},'route':rt}
            if name=='compare' and not wrong: del L['primitive']['position_check']
        L.update(attempted_debit=[w,c],event_debit=[w,c],debit_attempted=True,latest_debit=[w,c],settled=free,committed_prefix_after=s.n,committed_pair=s.sum,holds_consumed=[[w,c]],phase='Commit',terminal={'commit':pe})
        if s.doc['selection']==[d,o,vis]: s.sample=([w,c],free)
        if hook=='commit': L['terminal']['stop']=hs(hook,[0,0],'after_commit')
        s.emit(L)
        if hook=='commit': raise Cut(L['terminal']['stop'])
        return pe
    def width_evidence(s,arith,C,so):
        op,x,y,rx,ry=arith; a,b=bits(x),bits(y); m=max(a,b); iv=op=='sub' and a<b+2
        if op=='add': S=[a+1] if a==b and a>=2 else [m,m+1]
        elif a<b: S=[1,1]
        elif a==b: S=[1,max(1,a-1)]
        elif a==b+1: S=[1,a]
        else: S=[a-1,a]
        D=[max(0,q-C) for q in S]
        f=lambda X: {'kind':'interval','lower':X[0],'upper':X[-1]} if iv else {'kind':'set','members':sorted(set(X))}
        one=lambda X: X[0] if X[0]==X[-1] else None
        e='bits(left+right)' if op=='add' else 'bits(max(left-right,0))'
        return {'classification':'sufficient' if D[-1]==0 else 'short' if D[0]>0 else 'undetermined','minimum':D[0],'exact_width':one(S),'exact_deficit':one(D),
                'possible_widths':f(S),'deficit_image':f(D),
                'symbolic_deficit':dict(so,C=C,operands=[rx,ry],profile=s.profile,price_row=op,expression='max(0,'+e+'-C)')}

    def ev(s,d,o,env,act):
        n=s.defs[d]['sites'][o]; k=n[0]; so=s.so(d,o)
        if k=='literal' or k=='local':
            src={'literal':n[1],'reference':s.label[n[1]]} if k=='literal' else env[n[1]]
            r=src['reference']
            return Val(r,s.event(d,o,act,k,src,[1,0],{'operand_headers':[]},lambda: ({'reference':r},None)))
        if k=='let':
            i=s.ev(d,n[1],env,act)
            b={'binder':d+'.'+o,'let_site':d+'.'+o,'activation':act,'bound_at_prefix':s.n,'reference':i.ref}
            b['initializer_origin' if i.origin else 'initializer_paid_event']=i.origin or i.paid
            s.structure('let-extension',**dict(b,**so))
            return s.ev(d,n[2],dict(env,**{d+'.'+o:b}),act)
        if k=='call': return s.call(d,o,n,env,act)
        if k=='case_of': return s.analysis(d,o,n,env,act)
        # operations with a frame
        name=n[1] if k=='prim' else k; form=k in('tuple','case'); stack=s.cons if form else s.prims
        ch=s.children(n); done=[]; vals=[]; reads=[]
        fr=dict(so,activation=act,event=name,completed=done)
        if form: fr['contribution_reads']=reads
        if ch: stack.append(fr)
        for i,c in enumerate(ch,1):
            fr.update(position=i,child=c)
            x=s.ev(d,c,env,act); vals.append(x.ref); done.append(s.done(i,x,s.so(d,c)))
            if form: reads.append({'access':'argument-contribution','phase':'OperandObtained','position':i,'reference':x.ref,'contribution':s.h(x.ref)})
        if ch: stack.pop()
        src={'operands':done}; hs=[s.h(r) for r in vals]; vv=[s.v(r) for r in vals]
        E=lambda *a,**kw: s.event(d,o,act,name,src,*a,**kw)
        res=[]
        if form:
            if k=='tuple': new=('t',vals); q=[sum(hs)+len(ch)+1,len(ch)+1]
            else: new=('c',n[1],s.choices[n[1]],n[2],vals[0]); q=[hs[0]+2,2]; src.update(choice=n[1],count=new[2],alternative=n[2])
            def stage():
                r,hit=s.look(new); res.append(r)
                return {'header':s.hd(new),'slots':vals,'reference':r,'interned':hit},None if hit else new
            pe=E(q,{'arity':len(ch),'contribution_reads':reads},stage,check='PairCheck'); return Val(res[0],pe)
        hdrs=[]
        for i,(r,v) in enumerate(zip(vals,vv),1):
            x={'access':'operand-header','phase':'Quote','position':i,'reference':r,'contribution':hs[i-1],'kind':s.header(r)['kind']}
            if v[0]=='n': x['width']=hs[i-1]
            if k=='length' and v[0]=='t': x['arity']=len(v[1])
            hdrs.append(x)
        quote={'operand_headers':hdrs}
        def none(**x): return lambda: (dict(x,reference=s.none),None)
        if k=='prim':
            if not(vv[0][0]==vv[1][0]=='n'):
                quote['b8_price' if name=='compare' else 'wrong_kind_%s_price'%name]={'route':'wrong-kind','alpha':sum(hs),'R':0,'T':0,'gamma':1,'contributions':hs}
                return Val(s.none,E([sum(hs)+1,0],quote,none(construction=0),prim=1,wrong=True))
            x,y=vv[0][1],vv[1][1]; a,b=hs; m=max(a,b); p=bits(2*(a+b+2))
            if name=='compare':
                gm=1 if a!=b else 1+2*m; alt=0 if x<y else 1 if x==y else 2
                quote['b8_price']={'route':'natural-compare','a':a,'b':b,'m':m,'p':p,'alpha':a+b,'R':3,'T':4*p,'gamma':gm}
                new=('c','order',3,alt,s.empty)
                if a!=b: wit={'method':'width','widths':[a,b],'digit_reads':[]}
                else:
                    rd=[]; fd=None
                    for i in range(m-1,-1,-1):
                        for pos in(1,2): rd.append({'position':pos,'index':i,'digit':vv[pos-1][1]>>i&1,'reference':vals[pos-1],'sweep':'compare'})
                        if rd[-1]['digit']!=rd[-2]['digit']: fd=i; break
                    wit={'method':'digits','first_difference':fd,'digit_reads':rd}
                def stage():
                    r,hit=s.look(new); res.append(r)
                    return {'header':s.hd(new),'slots':[s.empty],'reference':r,'interned':hit,'construction':2,'payload_source':{'kind':'admitted-empty-tuple','reference':s.empty},'order_witness':wit},None if hit else new
                pe=E([a+b+3+4*p+gm,2],quote,stage,check='PairCheck',prim=('natural-compare','order-case')); return Val(res[0],pe)
            R=m+1 if name=='add' else a; w=a+b+R+4*p+2*(m+1); z=x+y if name=='add' else max(x-y,0); c=bits(z)
            quote[NAT[name]]={'R':R,'T':4*p,'m':m,'p':p,'left_width':a,'right_width':b,'work':w}
            def stage():
                r,hit=s.look(('n',z)); res.append(r)
                return {'natural':z,'width':c,'binary_digits':format(z,'b'),'reference':r,'interned':hit,
                        'accesses':[{'access':'natural-payload','phase':'Stage','position':i,'reference':q} for i,q in enumerate(vals,1)]},None if hit else ('n',z)
            pe=E([w,c],quote,stage,arith=(name,x,y,*vals),prim=('natural-'+name,'constructed-sum' if name=='add' else 'constructed-difference')); return Val(res[0],pe)
        ns=lambda route: none(route=route,result_source={'kind':'admitted-none','reference':s.none},accesses=[])
        if k=='length':
            if vv[0][0]!='t': return Val(s.none,E([hs[0]+1,0],quote,ns('wrong-kind')))
            j=len(vv[0][1])
            def stage():
                r,hit=s.look(('n',j)); res.append(r)
                return {'route':'tuple','result_source':{'kind':'arity','reference':r},'reference':r,'accesses':[],'arity':j,'width':bits(j),'interned':hit},None if hit else ('n',j)
            pe=E([1+bits(j),bits(j)],quote,stage,check='PairCheck'); return Val(res[0],pe)
        q=[sum(hs)+1,0]
        if not(vv[0][0]=='t' and vv[1][0]=='n'): return Val(s.none,E(q,quote,ns('wrong-kind')))
        t=vv[0][1]; i=vv[1][1]; j=len(t); ok=i<j
        acc=[] if j==0 or bits(i)>bits(j) else [{'access':'index-value','phase':'PositionCheck','position':2,'reference':vals[1],'value':i}]
        pc={'arity':j,'tuple':vals[0],'index':vals[1],'in_range':ok,'accesses':acc}
        if not ok: return Val(s.none,E(q,quote,ns('out-of-range'),position=pc))
        st={'route':'in-range','result_source':{'kind':'field-slot','reference':t[i]},'reference':t[i],'accesses':[{'access':'field-slot','phase':'Stage','position':1,'index':i,'reference':vals[0],'obtained_reference':t[i]}]}
        return Val(t[i],E(q,quote,lambda:(st,None),position=pc))

    def analysis(s,d,o,n,env,act):
        vis=s.visit(d,o); so=s.so(d,o); S=s.defs[d]['sites']
        base=dict(so,visit=vis,activation=act,choice={'name':n[2],'count':s.choices[n[2]]},subject_site=d+'.'+n[1],subject_prefix_before=s.n)
        s.structure('analysis-enter',**base); s.subjects.append(base)
        w=s.ev(d,n[1],env,act); s.subjects.pop()
        v=s.v(w.ref); org=w.origin or w.paid; ac={'phase':'AnalysisSelection','reference':w.ref}; acc=[dict(ac,access='subject-header')]
        ret=None
        if v[0]=='c' and (v[1],v[2])==(n[2],s.choices[n[2]]):
            for i,(j,b) in enumerate(n[3]):
                if j==v[3]:
                    bn='%s.%s.b%d'%(d,o,i); body=b
                    bd={'binder':bn,'reference':v[4],'activation':act,'analysis_site':d+'.'+o,'analysis_visit':vis,'branch_position':i,'bound_at_prefix':s.n,'subject_reference':w.ref,'subject_origin':org}
                    acc.append(dict(ac,access='payload-reference',obtained_reference=v[4])); env=dict(env,**{bn:bd})
                    sel={'kind':'branch','position':i,'body':s.so(d,b),'binding':bd}; break
            else: body=n[4]; sel={'kind':'else','body':s.so(d,body)}
        else:
            sel={'kind':'Q-CaseNone','reference':s.none}; ret=Val(s.none,w.paid,dict(so,visit=vis,activation=act,origin='Q-CaseNone'))
        s.structure('analysis-select',**dict(base,subject_reference=w.ref,subject_header=s.header(w.ref),subject_origin=org,accesses=acc,selection=sel))
        return ret or s.ev(d,body,env,act)

    def unreached(s,d,o,vis,act,t,ready):
        s.structure('rule-selection',**dict(s.so(d,o),visit=vis,activation=act,target=t,ready_arguments=ready,selection='unreached',phase='WorkCheck'))
    def call(s,d,o,n,env,act):
        t=n[1]; df=s.defs[t]; so=s.so(d,o); done=[]; vals=[]; ready=[]
        fr=dict(so,activation=act,target=t,completed=done); s.args.append(fr)
        for i,c in enumerate(n[2],1):
            fr.update(position=i,child=c); x=s.ev(d,c,env,act); vals.append(x); done.append(s.done(i,x))
            r={'position':i,'reference':x.ref,'paid_event':x.paid}
            if x.origin: r['origin']=x.origin
            ready.append(r)
        s.args.pop(); refs=[x.ref for x in vals]; formals=[t+'.'+p for p in df['parameters']]
        bs=[{'binder':f,'bound_by_commit':s.n+1,'reference':r} for f,r in zip(formals,refs)]
        pe=s.event(d,o,act,'call',{'child_sites':n[2],'formals':formals,'target':t},[1,0],{'prepayment':ready},lambda:({'activation':s.act+1,'definition':t,'bindings':bs},None))
        s.act+=1; me=s.act
        if 'root' in df: r=s.ev(t,df['root'],{b['binder']:b for b in bs},me)
        else:
            rej=[]; got=None
            for ri,ru in enumerate(df['rules']):
                acc=[]; sub=[]; fail=None
                for pi,(p,x) in enumerate(zip(ru['patterns'],vals),1):
                    dep=0; ref=x.ref
                    def A(kind,dep,ref,**y): acc.append(dict(y,access=kind,phase='RuleSelection',parameter_position=pi,payload_depth=dep,reference=ref))
                    while True:
                        if p[0]=='var':
                            row={'binder':'%s.r%d.%s'%(t,ri,p[1]),'reference':ref,'rule':ri,'parameter_position':pi,'payload_depth':dep,'activation':me,'bound_at_prefix':pe['commit_ordinal'],'argument_reference':x.ref,'argument_paid_event':x.paid}
                            if x.origin: row['argument_origin']=x.origin
                            sub.append(row); break
                        A('pattern-header',dep,ref,header=s.header(ref)); v=s.v(ref); exp=[p[1],s.choices[p[1]],p[2]]
                        if v[0]!='c': fail={'reason':'non-case','payload_depth':dep}; break
                        if list(v[1:4])!=exp: fail={'reason':'different-tag','payload_depth':dep,'expected':exp,'observed':list(v[1:4])}; break
                        A('pattern-payload-reference',dep,ref,obtained_reference=v[4]); ref=v[4]; dep+=1
                        if not p[3]:
                            A('empty-payload-header',dep,ref,header=s.header(ref))
                            if s.v(ref)!=('t',[]): fail={'reason':'non-empty-payload','payload_depth':dep}
                            break
                        p=p[3][0]
                    if fail: break
                if fail: rej.append({'rule':ri,'accesses':acc,'discarded_bindings':sub,'failing_position':pi,'failure':fail}); continue
                got=(ri,acc,sub,ru['body']); break
            base=dict(so,visit=pe['visit'],activation=act,target=t,ready_arguments=ready,phase='RuleSelection',call_commit_ordinal=pe['commit_ordinal'],callee_activation=me,rejected=rej)
            if not got:
                s.structure('rule-selection',**dict(base,selection='unmatched',failure={'definition':t,'argument_references':refs,'held':[]})); raise Fail(t,refs)
            ri,acc,sub,body=got
            s.structure('rule-selection',**dict(base,selection='matched',selected={'rule':ri,'accesses':acc,'substitution':sub,'body':s.so(t,body)}))
            r=s.ev(t,body,{b['binder']:b for b in sub},me)
        return Val(r.ref,pe,r.origin)

def record(text,obs):
    """(exit code, record text)"""
    try:
        r=Run(json.loads(text,object_pairs_hook=pairs),obs); r.go(); return 0,''.join(r.out)
    except Tool as e:
        sys.stderr.write('tool error: %s\n'%e); return 2,''
def main():
    raw=(sys.stdin.buffer if sys.argv[1]=='-' else open(sys.argv[1],'rb')).read().decode('utf-8')
    code,t=record(raw,sys.argv[2]); sys.stdout.buffer.write(t.encode('utf-8')); sys.stdout.flush(); res.append(code)
if __name__=='__main__':
    res=[]; sys.setrecursionlimit(1000000); threading.stack_size(512<<20)
    t=threading.Thread(target=main); t.start(); t.join(); sys.exit(res[0] if res else 5)
