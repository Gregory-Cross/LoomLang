"""Reader's own evaluators of a written E3 program graph. No code of the author.
K        a case value: choice, number, payload
priced() plain walk, counts work, construction, paid events by the tariff of E3-b
Fast     each definition turned into a Python function (values only), for searches
start()  a start document for the reference evaluator
pretty() an expression as text; arms()/without() list and remove tests of a graph"""
import json, sys, functools, copy
sys.setrecursionlimit(20000)
class K:
    __slots__=('ch','t','v','h')
    def __init__(s,ch,t,v): s.ch=ch;s.t=t;s.v=v;s.h=hash((ch,t,v))
    def __hash__(s): return s.h
    def __eq__(s,o): return s is o or (type(o) is K and s.h==o.h and (s.ch,s.t,s.v)==(o.ch,o.t,o.v))
    def __repr__(s): return f'{s.ch}.{s.t}({s.v})'
NONE=K('option',0,()); LT,EQ,GT=(K('order',i,()) for i in range(3))
class Unmatched(Exception): pass
bl=lambda n:n.bit_length() or 1
def o_compare(a,b): return (LT if a<b else EQ if a==b else GT) if type(a) is int and type(b) is int else NONE
def o_add(a,b): return a+b if type(a) is int and type(b) is int else NONE
def o_sub(a,b): return (a-b if a>b else 0) if type(a) is int and type(b) is int else NONE
def length(a): return len(a) if type(a) is tuple else NONE
def get(a,i): return a[i] if type(a) is tuple and type(i) is int and i<len(a) else NONE
def pool_value(pool):
    memo={}
    def go(l):
        if l not in memo:
            r=pool[l]
            memo[l]=r if type(r) is int else tuple(map(go,r[1])) if r[0]=='tuple' else K(r[1],r[3],go(r[4]))
        return memo[l]
    return {l:go(l) for l in pool}
def h(x): return bl(x) if type(x) is int else 1
def price(op,x,y,z):
    a,b=h(x),h(y)
    if type(x) is not int or type(y) is not int: return a+b+1,0
    m=max(a,b);p=bl(2*(a+b+2))
    if op=='add': return a+b+3*(m+1)+4*p,bl(z)
    if op=='sub': return 2*a+b+4*p+2*(m+1),bl(z)
    return a+b+4+4*p+(2*m if a==b else 0),2
def match(p,v,pre,env):
    if p[0]=='var': env[pre+p[1]]=v; return True
    if type(v) is not K or v.ch!=p[1] or v.t!=p[2]: return False
    return match(p[3][0],v.v,pre,env) if p[3] else v.v==()
def priced(prog,const,x):
    acct=[1,0,1]; D=prog['definitions']
    def pay(w,c): acct[0]+=w;acct[1]+=c;acct[2]+=1
    def enter(d,a):
        f=D[d]
        if 'root' in f: return f['root'],{d+'.'+p:v for p,v in zip(f['parameters'],a)}
        for i,r in enumerate(f['rules']):
            env={}
            if all(match(p,v,f'{d}.r{i}.',env) for p,v in zip(r['patterns'],a)): return r['body'],env
        raise Unmatched(d)
    def ev(d,s,env):
        while True:
            n=D[d]['sites'][s];k=n[0]
            if k=='local': pay(1,0);return env[n[1]]
            if k=='literal': pay(1,0);return const[n[1]]
            if k=='let': env={**env,d+'.'+s:ev(d,n[1],env)};s=n[2];continue
            if k=='call':
                a=[ev(d,c,env) for c in n[2]];pay(1,0);d=n[1];s,env=enter(d,a);continue
            if k=='case_of':
                v=ev(d,n[1],env);j=None
                if type(v) is K and v.ch==n[2]:
                    for i,b in enumerate(n[3]):
                        if b[0]==v.t: j=i;break
                    if j is None:
                        if n[4] is None: raise ValueError('uncovered')
                        s=n[4];continue
                else: return NONE
                env={**env,f'{d}.{s}.b{j}':v.v};s=n[3][j][1];continue
            if k=='tuple':
                a=tuple(ev(d,c,env) for c in n[1]);pay(sum(map(h,a))+len(a)+1,len(a)+1);return a
            if k=='case': v=ev(d,n[3],env);pay(h(v)+2,2);return K(n[1],n[2],v)
            if k=='length':
                a=ev(d,n[1],env);r=length(a)
                pay(*((1+bl(r),bl(r)) if type(r) is int else (h(a)+1,0)));return r
            if k=='get':
                a=ev(d,n[1],env);i=ev(d,n[2],env);inside=type(a) is tuple and type(i) is int and i<len(a)
                pay(2+bl(i) if inside else h(a)+h(i)+1,0);return get(a,i)
            if k=='prim':
                a,b=[ev(d,c,env) for c in n[2]];z={'compare':o_compare,'add':o_add,'sub':o_sub}[n[1]](a,b)
                pay(*price(n[1],a,b,z));return z
            raise ValueError(k)
    e=prog['entry'];s,env=enter(e,[x]);v=ev(e,s,env)
    return v,acct[0],acct[1],acct[2]
class Fast:
    def __init__(self,prog,const,memo=(),shortcuts=None):
        D=prog['definitions'];src=[];cn={l:f'c{i}' for i,l in enumerate(const)}
        for d,df in D.items():
            sites=df['sites'];ctr=[0];names={}
            nm=lambda b:names.setdefault(b,'v%d'%len(names))
            out=[]
            def tmp(e,pad): r=f't{ctr[0]}';ctr[0]+=1;out.append(f'{pad}{r}={e}');return r
            def ex(s,ind):
                n=sites[s];k=n[0];pad=' '*ind
                if k=='local': return nm(n[1])
                if k=='literal': return cn[n[1]]
                if k=='prim': a,b=[ex(c,ind) for c in n[2]];return tmp(f'o_{n[1]}({a},{b})',pad)
                if k=='length': return tmp(f'length({ex(n[1],ind)})',pad)
                if k=='get': a=ex(n[1],ind);return tmp(f'get({a},{ex(n[2],ind)})',pad)
                if k=='tuple': return tmp('('+''.join(ex(c,ind)+',' for c in n[1])+')',pad)
                if k=='case': return tmp(f'K({n[1]!r},{n[2]},{ex(n[3],ind)})',pad)
                if k=='call': a=','.join(ex(c,ind) for c in n[2]);return tmp(f'f_{n[1]}({a})',pad)
                if k=='let': v=ex(n[1],ind);out.append(f'{pad}{nm(d+"."+s)}={v}');return ex(n[2],ind)
                if k=='case_of':
                    v=ex(n[1],ind);r=f't{ctr[0]}';ctr[0]+=1
                    out.append(f'{pad}if type({v}) is not K or {v}.ch!={n[2]!r}: {r}=NONE')
                    for j,(t,b) in enumerate(n[3]):
                        out.append(f'{pad}elif {v}.t=={t}:');out.append(f'{pad} {nm(f"{d}.{s}.b{j}")}={v}.v')
                        e=ex(b,ind+1);out.append(f'{pad} {r}={e}')
                    if n[4] is not None: out.append(f'{pad}else:');e=ex(n[4],ind+1);out.append(f'{pad} {r}={e}')
                    else: out.append(f'{pad}else: raise ValueError("uncovered")')
                    return r
                raise ValueError(k)
            m='@functools.lru_cache(300000)\n' if d in memo else ''
            ps=[f'p{i}' for i in range(len(df['parameters']))]
            if 'root' in df:
                for i,p in enumerate(df['parameters']): out.append(f' {nm(d+"."+p)}=p{i}')
                e=ex(df['root'],1);out.append(f' return {e}')
            else:
                for i,r in enumerate(df['rules']):
                    conds=[];binds=[]
                    def pt(p,e):
                        if p[0]=='var': binds.append((f'{d}.r{i}.{p[1]}',e));return
                        conds.append(f'type({e}) is K and {e}.ch=={p[1]!r} and {e}.t=={p[2]}')
                        if p[3]: pt(p[3][0],e+'.v')
                        else: conds.append(f'{e}.v==()')
                    for a,p in zip(ps,r['patterns']): pt(p,a)
                    out.append(' if '+(' and '.join(conds) or 'True')+':')
                    for b,e in binds: out.append(f'  {nm(b)}={e}')
                    e=ex(r['body'],2);out.append(f'  return {e}')
                out.append(' raise Unmatched')
            src.append(f'{m}def f_{d}({",".join(ps)}):\n'+'\n'.join(out))
        ns=dict(K=K,NONE=NONE,o_compare=o_compare,o_add=o_add,o_sub=o_sub,length=length,get=get,Unmatched=Unmatched,functools=functools)
        ns.update({cn[l]:v for l,v in const.items()});exec('\n'.join(src),ns)
        for d,f in (shortcuts or {}).items(): ns['f_'+d]=f
        self.ns=ns;self.main=ns['f_'+prog['entry']]
    def __call__(self,x): return self.main(x)
def start(prog,pool,decl,x,name,grant=10**7,builtin=('empty',)):
    pool=dict(pool);seen={v:l for l,v in pool_value(pool).items()};N=dict(decl);N.update(truth=2,order=3,option=2)
    def put(v):
        if v in seen: return seen[v]
        r=v if type(v) is int else ['tuple',[put(a) for a in v]] if type(v) is tuple else ['case',v.ch,N[v.ch],v.t,put(v.v)]
        l='u%d'%len(pool);seen[v]=l;pool[l]=r;return l
    root=put(x)
    ctx={'admission':'a','admission_map':'m','build':'b','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'p','schedule':'no-external-interruption','scope':'serial-root'}
    return {'batch':'R2','start':name,'context':ctx,'pool':pool,'admissions':{'input':root},'offered':['input'],'grant':{'W':grant,'C':grant},'declarations':decl,'program':prog,'selection':[prog['entry'],'entry',1],'builtin_pool':list(builtin)}
def show(v):
    if type(v) is int: return str(v)
    if type(v) is K: return f'{v.ch}.{v.t}('+show(v.v)+')'
    return '⟨'+','.join(map(show,v))+'⟩'
def pretty(prog,d,s,depth=99):
    n=prog['definitions'][d]['sites'][s];k=n[0];P=lambda c:pretty(prog,d,c,depth-1)
    if depth==0: return '…'
    if k=='local': return n[1][len(d)+1:]
    if k=='literal': return n[1]
    if k=='call': return n[1]+'('+', '.join(map(P,n[2]))+')'
    if k=='prim': return n[1]+'('+', '.join(map(P,n[2]))+')'
    if k=='tuple': return '⟨'+', '.join(map(P,n[1]))+'⟩'
    if k=='get': return P(n[1])+'['+P(n[2])+']'
    if k=='length': return '#'+P(n[1])
    if k=='let': return f'let {s}='+P(n[1])+' in '+P(n[2])
    if k=='case': return f'{n[1]}.{n[2]}('+P(n[3])+')'
    return P(n[1])+'?{'+' | '.join(P(b) for _,b in n[3])+'}'
def splice(prog,d,s,to):
    """the graph with site s of d replaced by its own sub-expression `to`"""
    q=copy.deepcopy(prog);D=q['definitions'][d];S=D['sites']
    def sub(x): return to if x==s else x
    for t,n in S.items():
        if t==s: continue
        k=n[0]
        if k=='let': n[1:]=[sub(n[1]),sub(n[2])]
        elif k in('call','prim'): n[2]=[sub(c) for c in n[2]]
        elif k=='tuple': n[1]=[sub(c) for c in n[1]]
        elif k=='get': n[1:]=[sub(n[1]),sub(n[2])]
        elif k=='length': n[1]=sub(n[1])
        elif k=='case': n[3]=sub(n[3])
        elif k=='case_of': n[1]=sub(n[1]);n[3]=[[j,sub(b)] for j,b in n[3]];n[4]=n[4] and sub(n[4])
    if 'root' in D: D['root']=sub(D['root'])
    else:
        for r in D['rules']: r['body']=sub(r['body'])
    live=set()
    def walk(x):
        live.add(x);n=S[x];k=n[0]
        for c in {'let':n[1:],'call':n[-1],'prim':n[-1],'tuple':n[-1],'get':n[1:],'length':n[1:],'case':n[3:]}.get(k,[]): walk(c)
        if k=='case_of':
            walk(n[1]);[walk(b) for _,b in n[3]]
            if n[4]: walk(n[4])
    for r in ([D['root']] if 'root' in D else [r['body'] for r in D['rules']]): walk(r)
    D['sites']={k:v for k,v in S.items() if k in live}
    return q
def edited(prog,d,f):
    """copy of the graph; f changes the sites of definition d; sites no longer reached are dropped (children may be shared: only for Fast)"""
    q=copy.deepcopy(prog);D=q['definitions'][d];f(D['sites'],D);return q
def arm(prog,d,s,i,j):
    """arm i of the case analysis s of d goes on where arm j goes"""
    def f(S,D): S[s][3][i][1]=S[s][3][j][1]
    return edited(prog,d,f)
def passing(prog,d,s,j):                       # the test s of d is taken away: always arm j
    return splice(prog,d,s,prog['definitions'][d]['sites'][s][3][j][1])
def refrun(REFPY,ref,doc,observer='ordinary'):
    """(result text, work, construction, paid events) of the reference evaluator"""
    import importlib.util
    sp=importlib.util.spec_from_file_location('ref',REFPY);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
    code,out,err=m.run(ref,doc,observer);w=c=e=0;res=None
    if code: return ('exit %d %s'%(code,err[:200]),0,0,0)
    for l in out.splitlines():
        if b'"private-event"' in l:
            r=json.loads(l)
            if r['kind']=='private-event': w+=r['event_debit'][0];c+=r['event_debit'][1];e+=1
        elif b'"public-projection"' in l: res=json.loads(l)['projection'].get('result')
    return res,w,c,e
