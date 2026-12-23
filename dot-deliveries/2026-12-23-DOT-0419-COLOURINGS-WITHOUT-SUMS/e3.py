"""Emit finite E3 resolved graphs independent of lower certificate data."""
import hashlib,json
def raw(x): return (json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n').encode()
def lit(x):return ('literal',x)
def loc(x):return ('local',x)
def get(t,i):return ('get',t,i)
def length(t):return ('length',t)
def prim(op,a,b):return ('prim',op,a,b)
def call(f,*a):return ('call',f,*a)
def case(x,choice,branches,fallback): return ('case_of',x,choice,tuple(branches.items()),fallback)
def cmp(a,b,lt,eq,gt,bad): return case(call('ordtotal',prim('compare',a,b)),'ord4',{0:lt,1:eq,2:gt,3:bad},bad)
def cond(x,yes,no):return case(x,'truth',{1:yes,0:no},no)
def bind(name,a,b):return ('let',name,a,b)
T=lit('yes'); F=lit('no')
def guard_eq(a,b,then=T,fail=F):return cmp(a,b,fail,then,fail,fail)
def guard_lt(a,b,then=T,fail=F):return cmp(a,b,then,fail,fail,fail)
def const(n):return lit('n'+str(n))
def idx(i):return const(i-1)
def all_of(exprs):
    if not exprs:return T
    if len(exprs)==1:return exprs[0]
    m=len(exprs)//2
    return cond(all_of(exprs[:m]),all_of(exprs[m:]),F)
def defn(name,parameters,exp):
    sites={}
    def visit(e,env):
        s='s'+str(len(sites));sites[s]=None
        k,*a=e
        if k=='literal': row=[k,a[0]]
        elif k=='local':row=[k,env[a[0]]]
        elif k=='get':row=[k,visit(a[0],env),visit(a[1],env)]
        elif k=='length':row=[k,visit(a[0],env)]
        elif k=='prim':row=[k,a[0],[visit(x,env) for x in a[1:]]]
        elif k=='call':row=[k,a[0],[visit(x,env) for x in a[1:]]]
        elif k=='let':row=[k,visit(a[1],env),visit(a[2],dict(env,**{a[0]:name+'.'+s}))]
        elif k=='case_of':
            row=[k,visit(a[0],env),a[1],[[i,visit(x,env)] for i,x in a[2]],visit(a[3],env)]
        else:raise ValueError(k)
        sites[s]=row
        return s
    root=visit(exp,{p:name+'.'+p for p in parameters})
    return dict(parameters=parameters,root=root,sites=sites)
def patterns(kind,n,l):
    if kind=='schur':
        for a in range(1,n+1):
            for b in range(a,n-a+1):yield (a,b,a+b)
    elif kind=='vdw':
        for d in range(1,(n-1)//(l-1)+1):
            for a in range(1,n-(l-1)*d+1):yield tuple(a+i*d for i in range(l))
    else:raise ValueError(kind)
def totalizer():
    return {'parameters':['value'],'rules':[{'patterns':[['con','order',i,[]]],'body':'s'+str(i)} for i in range(3)]+[{'patterns':[['var','x']],'body':'s3'}],
      'sites':{'s'+str(i):['literal','ord'+str(i)] for i in range(4)}}
def base_pool(maxnat):
    p={'n'+str(i):i for i in range(maxnat+1)}
    p.update(empty=['tuple',[]],none=['case','option',2,0,'empty'],
             yes=['case','truth',2,1,'empty'],no=['case','truth',2,0,'empty'])
    for i in range(4):
        p['res'+str(i)]=['case','color_result',4,i,'empty'];p['ord'+str(i)]=['case','ord4',4,i,'empty']
    return p
def lower_graph(kind,n,r,l,rep=None,segment=None):
    original=list(patterns(kind,n,l))
    if rep is None:slots=n; mapped=original
    else:
        assert len(rep)==n and set(rep)==set(range(1,max(rep)+1))
        slots=max(rep)
        # Equivalent monochrome predicate for duplicate representative indices;
        # pad to original arity using final representative. Never discard singleton.
        images=set(tuple(sorted({rep[i-1] for i in pat})) for pat in original)
        mapped=sorted(x+(x[-1],)*(l-len(x)) for x in images)
    if segment is not None:
        assert 0<=segment[0]<segment[1]<=len(mapped)
        mapped=mapped[segment[0]:segment[1]]
    t=loc('t'); checks=[guard_lt(get(t,idx(i)),const(r)) for i in range(1,slots+1)]
    pnames=['t']+['p'+str(i) for i in range(l)]
    # Once range scan has established natural colors, a different pair is enough.
    # Wrong-kind compare fallback fails closed instead of treating missing as unequal.
    notmono=F
    for j in reversed(range(1,l)):
        notmono=cmp(get(t,loc('p0')),get(t,loc('p'+str(j))),T,notmono,T,F)
    defs={'ordtotal':totalizer(),'notmono':defn('notmono',pnames,notmono),
          'ranges':defn('ranges',['t'],all_of(checks)),
          'patterns':defn('patterns',['t'],all_of([call('notmono',t,*(idx(i) for i in pat)) for pat in mapped]))}
    expr=guard_eq(length(t),const(slots),cond(call('ranges',t),cond(call('patterns',t),lit('res0'),lit('res3')),lit('res2')),lit('res1'))
    defs['check']=defn('check',['t'],expr)
    return dict(entry='check',definitions=defs)
def make_start(program, payload, maxnat, key, W=10_000_000,C=2_000_000):
    pool=base_pool(maxnat)
    # Host encodes values only; no semantic validity decision. Negative values or strings
    # are not Loom naturals; test wrong kinds with literal supplied tuples/cases instead.
    intern={('tuple',()):'empty'}
    for k,v in pool.items():
        if type(v)==int:intern[('nat',v)]=k
    def install(v):
        if type(v)==int:
            assert v>=0
            q=('nat',v)
            if q not in intern:
                key='u'+str(len(pool));pool[key]=v;intern[q]=key
            return intern[q]
        if v=='NONE':return 'none'
        if v=='TRUE':return 'yes'
        if not isinstance(v,list):raise ValueError('not Loom value')
        refs=tuple(install(x) for x in v)
        q=('tuple',refs)
        if q not in intern:
            key='u'+str(len(pool));pool[key]=['tuple',list(refs)];intern[q]=key
        return intern[q]
    root=install(payload)
    h=hashlib.sha256(raw([key,program,payload,W,C])).hexdigest()
    return {'batch':'COLOR0419','start':h,'context':{'admission':'color','admission_map':'map','build':'linux-dot','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'color-'+h,'schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':root},'offered':['input'],'grant':{'W':W,'C':C},'declarations':[['color_result',4],['ord4',4]],'program':program,'selection':['check','entry',1],'builtin_pool':['empty','none']}
