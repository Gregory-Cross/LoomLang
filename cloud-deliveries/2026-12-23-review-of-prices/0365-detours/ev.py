"""Small E3 evaluator written from EDITION E3-b (positive path and wrong kinds), with a per-site account."""
import collections as C,json,hashlib
def sha(g):return hashlib.sha256(json.dumps(g,sort_keys=True,separators=(',',':')).encode()).hexdigest()
class Case:
    __slots__=('n','t','p')
    def __init__(s,n,t,p=()): s.n,s.t,s.p=n,t,p
    def __repr__(s): return f'{s.n}.{s.t}({s.p!r})'
b=lambda n:max(1,n.bit_length())
h=lambda v:b(v) if type(v) is int else 1
NONE=Case('option',0)
def price(op,x,y):
    if type(x) is not int or type(y) is not int: return 'wrong-kind',h(x)+h(y)+1,0,NONE
    a,c=b(x),b(y);m=max(a,c);p=b(2*(a+c+2))
    if op=='add': return 'natural',a+c+(m+1)+4*p+2*(m+1),b(x+y),x+y
    if op=='sub': r=max(0,x-y);return 'natural',a+c+a+4*p+2*(m+1),b(r),r
    if op=='mul': return 'natural',4*(a+c)+8*p+2*a*c,b(x*y),x*y   # E4 draft = DESIGN 15.12
    return ('same-width' if a==c else 'different-width'),a+c+4+4*p+(2*m if a==c else 0),2,Case('order',(x>y)*2+(x==y))
def run(g,pool,arg,watch=None):
    """watch: a definition whose calls are noted as (caller, site, arguments, value, price of call and body)"""
    seen=[]
    D=g['definitions'];acc=C.defaultdict(lambda:[0,0,0]);log=[]
    def pay(d,s,row,w,c):
        r=acc[d,s,row];r[0]+=w;r[1]+=c;r[2]+=1;log.append((d,s,w,c))
    def call(d,args):
        while True:
            f=D[d]
            if 'root' in f: r=ev(d,f['root'],dict(zip([f'{d}.{p}' for p in f['parameters']],args)),True)
            else:
                for i,u in enumerate(f['rules']):
                    env={}
                    def fit(q,v):
                        if q[0]=='var': env[f'{d}.r{i}.{q[1]}']=v;return True
                        return isinstance(v,Case) and (v.n,v.t)==(q[1],q[2]) and (fit(q[3][0],v.p) if q[3] else v.p==())
                    if all([fit(q,v) for q,v in zip(u['patterns'],args)]): r=ev(d,u['body'],env,True);break
                else: raise ValueError('no rule fits')
            if isinstance(r,tuple) and r and r[0] is TAIL: _,d,args=r;continue
            return r
    def ev(d,s,env,tail=False):
        n=D[d]['sites'][s];op=n[0]
        if op=='local': v=env[n[1]];pay(d,s,'local.read',1,0);return v
        if op=='literal': pay(d,s,'literal.read',1,0);return pool[n[1]]
        if op=='let': v=ev(d,n[1],env);return ev(d,n[2],{**env,f'{d}.{s}':v},tail)
        if op=='case_of':
            v=ev(d,n[1],env)
            if not isinstance(v,Case) or v.n!=n[2]: return NONE
            for i,(j,t) in enumerate(n[3]):
                if j==v.t: return ev(d,t,{**env,f'{d}.{s}.b{i}':v.p},tail)
            return ev(d,n[4],env,tail)
        if op=='call':
            a=[ev(d,x,env) for x in n[2]];pay(d,s,'call.ordinary',1,0)
            if n[1]==watch:
                k=len(log)-1;v=call(n[1],a);seen.append((d,s,a,v,[sum(q[2]for q in log[k:]),sum(q[3]for q in log[k:]),len(log)-k]));return v
            return (TAIL,n[1],a) if tail else call(n[1],a)
        if op=='prim':
            x,y=(ev(d,t,env) for t in n[2]);r,w,c,v=price(n[1],x,y);pay(d,s,f'{n[1]}.{r}',w,c);return v
        if op=='tuple': v=tuple(ev(d,t,env) for t in n[1]);pay(d,s,'tuple.form',sum(map(h,v))+len(v)+1,len(v)+1);return v
        if op=='case': v=ev(d,n[3],env);pay(d,s,'case.form',h(v)+2,2);return Case(n[1],n[2],v)
        if op=='length':
            v=ev(d,n[1],env)
            if not isinstance(v,tuple): pay(d,s,'length.wrong-kind',h(v)+1,0);return NONE
            pay(d,s,'length.tuple',1+b(len(v)),b(len(v)));return len(v)
        if op=='get':
            t,i=ev(d,n[1],env),ev(d,n[2],env)
            if not isinstance(t,tuple) or type(i) is not int: pay(d,s,'get.wrong-kind',h(t)+h(i)+1,0);return NONE
            if i>=len(t): pay(d,s,'get.outside',h(t)+h(i)+1,0);return NONE
            pay(d,s,'get.inside',2+b(i),0);return t[i]
        raise ValueError(n)
    pay(g['entry'],'entry','top.entry',1,0);v=call(g['entry'],[arg]);run.seen=seen
    return v,[sum(x[i] for x in acc.values()) for i in range(3)],acc,log
TAIL=object()
# pool with the literal labels the archived checkers use
WORDS='zero one two three four five six seven eight nine ten'.split()
def std_pool():
    P={w:i for i,w in enumerate(WORDS)};P.update(false=Case('truth',0),true=Case('truth',1),none=NONE,empty=())
    for k in('isomorphic','nonisomorphic','no-path','unbounded'):P[k]=Case(k,0)
    return P
DECL={'claim':2,'isomorphic':1,'nonisomorphic':1,'shortest':1,'no-path':1,'unbounded':1}
CNT={'option':2,'order':3,'truth':2,**DECL}
def document(g,arg,grant=10**7,name='x',P=None,decl=None):
    """The same start as a document for the reference evaluator."""
    pool={};ids={};P=P or std_pool();CN={**CNT,**(decl or {})}
    def key(v): return ('n',v) if type(v) is int else ('t',tuple(map(put,v))) if isinstance(v,tuple) else ('c',v.n,v.t,put(v.p))
    def put(v):
        k=key(v)
        if k not in ids:
            l='v%d'%len(ids);ids[k]=l
            pool[l]=v if k[0]=='n' else ['tuple',list(k[1])] if k[0]=='t' else ['case',v.n,CN[v.n],v.t,k[3]]
        return ids[k]
    g=__import__('copy').deepcopy(g);e=put(());no=put(NONE)
    for d in g['definitions'].values():
        for n in d['sites'].values():
            if n[0]=='literal': n[1]=put(P[n[1]])
    a=put(arg);first=[(g['entry'],s) for s in g['definitions'][g['entry']]['sites']][0]
    return dict(batch='R',start=name,context=dict(admission='a',admission_map='m',build='B0',descriptors=dict(canonical='K0',hash='H0',profile='a3b-pair'),export='b',program='p',schedule='no-external-interruption',scope='serial-root'),pool=pool,admissions={'h0':a},offered=['h0'],grant=dict(W=grant,C=grant),declarations=[[k,v] for k,v in {**DECL,**(decl or {})}.items()],program=g,selection=[*first,1],builtin_pool=[e,no])
