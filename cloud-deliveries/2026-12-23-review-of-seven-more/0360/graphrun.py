"""Own runner for the written program graph (the part of edition E3 it uses).
compile_fast(doc): each definition of PROGRAM.json becomes one Python function (values only).
metered(doc,value): tree walk with the price table E3-b; returns value, W, C, events."""
import json,sys
sys.setrecursionlimit(200000)
class Case:
    __slots__=('n','j','v')
    def __init__(s,n,j,v): s.n=n;s.j=j;s.v=v
    def __eq__(s,o): return type(o) is Case and (s.n,s.j,s.v)==(o.n,o.j,o.v)
    def __hash__(s): return hash((s.n,s.j,s.v))
    def __repr__(s): return show(s)
NONE=Case('option',0,());ORD=[Case('order',i,()) for i in range(3)]
def show(v):
    if type(v) is int: return str(v)
    if type(v) is tuple: return '⟨'+','.join(map(show,v))+'⟩'
    return f'{v.n}.{v.j}({show(v.v)})'
class Budget(Exception): pass
def Add(a,b): return a+b if type(a) is int and type(b) is int else NONE
def Sub(a,b): return (a-b if a>b else 0) if type(a) is int and type(b) is int else NONE
def Cmp(a,b): return ORD[0 if a<b else 1 if a==b else 2] if type(a) is int and type(b) is int else NONE
def Len(a): return len(a) if type(a) is tuple else NONE
def Get(a,i): return a[i] if type(a) is tuple and type(i) is int and i<len(a) else NONE
def pool(doc):
    P=doc['pool'];m={}
    def g(k):
        if k in m: return m[k]
        v=P[k]
        if type(v) is int: r=v
        elif v[0]=='natural': r=int(v[2][::-1],2)
        elif v[0]=='tuple': r=tuple(g(x) for x in v[1])
        else: r=Case(v[1],v[3],g(v[4]))
        m[k]=r;return r
    for k in P: g(k)
    return m
def compile_fast(doc,entry='main'):
    D=doc['program']['definitions'];lits=pool(doc);ns=dict(Case=Case,NONE=NONE,Add=Add,Sub=Sub,Cmp=Cmp,Len=Len,Get=Get,cnt=[0,10**12],Budget=Budget);out=[]
    fid={d:f'd{i}' for i,d in enumerate(D)};lid={}
    for i,(k,v) in enumerate(lits.items()): lid[k]=f'L{i}';ns[f'L{i}']=v
    ns['ONE']=1
    for d,v in D.items():
        S=v['sites'];ren={}
        def nm(b):
            if b not in ren: ren[b]=f'v{len(ren)}'
            return ren[b]
        tmp=[0]
        def ex(k):
            e=S[k];t=e[0]
            if t=='local': return nm(e[1])
            if t=='literal': return lid[e[1]]
            if t=='let': return f'[{nm(d+"."+k)}:={ex(e[1])},{ex(e[2])}][1]'
            if t=='call': return f'{fid[e[1]]}({",".join(ex(x) for x in e[2])})'
            if t=='tuple': return '('+''.join(ex(x)+',' for x in e[1])+')'
            if t=='case': return f'Case({e[1]!r},{e[2]},{ex(e[3])})'
            if t=='prim': return {'add':'Add','sub':'Sub','compare':'Cmp'}[e[1]]+f'({ex(e[2][0])},{ex(e[2][1])})'
            if t=='length': return f'Len({ex(e[1])})'
            if t=='get': return f'Get({ex(e[1])},{ex(e[2])})'
            if t=='case_of':
                tmp[0]+=1;q=f't{tmp[0]}';s=f'(NONE if type({q}:={ex(e[1])}) is not Case or {q}.n!={e[2]!r} else '
                for n,(j,b) in enumerate(e[3]):
                    s+=f'[{nm(d+"."+k+".b"+str(n))}:={q}.v,{ex(b)}][1] if {q}.j=={j} else '
                return s+(ex(e[4]) if e[4] else 'NONE')+')'
            raise SystemExit('unknown form '+t)
        head=lambda ps:f'def {fid[d]}({",".join(ps)}):\n cnt[0]+=1\n if cnt[0]>cnt[1]:raise Budget\n'
        if 'rules' in v:
            ps=[f'a{i}' for i in range(len(v['parameters']))];src=head(ps)
            for ri,r in enumerate(v['rules']):
                cond=[];bind=[]
                def pat(p,x):
                    if p[0]=='var': bind.append(f'{nm(f"{d}.r{ri}.{p[1]}")}={x}')
                    else:
                        cond.append(f'type({x}) is Case and {x}.n=={p[1]!r} and {x}.j=={p[2]}')
                        if p[3]: pat(p[3][0],x+'.v')
                        else: cond.append(f'{x}.v==()')
                for p,x in zip(r['patterns'],ps): pat(p,x)
                src+=f' if {" and ".join(cond) or "True"}:\n'+''.join(f'  {b}\n' for b in bind)+f'  return {ex(r["body"])}\n'
            src+=" raise Exception('unmatched')\n"
        else: src=head([nm(f'{d}.{p}') for p in v['parameters']])+f' return {ex(v["root"])}\n'
        out.append(src)
    exec('\n'.join(out),ns);f=ns[fid[entry]];cnt=ns['cnt']
    def go(x,budget=30_000_000):
        cnt[0]=0;cnt[1]=budget
        try: return f(x)
        except (Budget,RecursionError): return 'NOEND'
    go.cnt=cnt;go.ns=ns;go.fid=fid;return go
bits=lambda x:max(1,x.bit_length())
h=lambda v:bits(v) if type(v) is int else 1
def metered(doc,val,entry='main',cap=10**9):
    D=doc['program']['definitions'];lits=pool(doc);M=[0,0,0]
    def pay(w,c):
        M[0]+=w;M[1]+=c;M[2]+=1
        if M[2]>cap: raise Budget
    def call(d,args):
        v=D[d]
        if 'rules' in v:
            for ri,r in enumerate(v['rules']):
                env={}
                def m(p,x):
                    if p[0]=='var': env[f'{d}.r{ri}.{p[1]}']=x;return True
                    if type(x) is not Case or x.n!=p[1] or x.j!=p[2]: return False
                    return m(p[3][0],x.v) if p[3] else x.v==()
                if all(m(p,x) for p,x in zip(r['patterns'],args)): return ev(d,v['sites'],r['body'],env)
            raise Exception('unmatched')
        return ev(d,v['sites'],v['root'],{f'{d}.{p}':x for p,x in zip(v['parameters'],args)})
    def ev(d,S,k,env):
        while 1:
            e=S[k];t=e[0]
            if t=='local': pay(1,0);return env[e[1]]
            if t=='literal': pay(1,0);return lits[e[1]]
            if t=='let': env={**env,f'{d}.{k}':ev(d,S,e[1],env)};k=e[2];continue
            if t=='call':
                a=[ev(d,S,x,env) for x in e[2]];pay(1,0);return call(e[1],a)
            if t=='tuple':
                a=tuple(ev(d,S,x,env) for x in e[1]);pay(sum(map(h,a))+len(a)+1,len(a)+1);return a
            if t=='case': a=ev(d,S,e[3],env);pay(h(a)+2,2);return Case(e[1],e[2],a)
            if t=='case_of':
                a=ev(d,S,e[1],env)
                if type(a) is not Case or a.n!=e[2]: return NONE
                for n,(j,b) in enumerate(e[3]):
                    if j==a.j: env={**env,f'{d}.{k}.b{n}':a.v};k=b;break
                else:
                    if not e[4]: return NONE
                    k=e[4]
                continue
            if t=='length':
                a=ev(d,S,e[1],env)
                if type(a) is not tuple: pay(h(a)+1,0);return NONE
                pay(1+bits(len(a)),bits(len(a)));return len(a)
            x,y=(ev(d,S,z,env) for z in (e[2] if t=='prim' else e[1:]))
            if t=='get':
                if type(x) is tuple and type(y) is int and y<len(x): pay(2+bits(y),0);return x[y]
                pay(h(x)+h(y)+1,0);return NONE
            if type(x) is not int or type(y) is not int: pay(h(x)+h(y)+1,0);return NONE
            a,b=bits(x),bits(y);m=max(a,b);p=bits(2*(a+b+2))
            if e[1]=='add': pay(a+b+m+1+4*p+2*(m+1),bits(x+y));return x+y
            if e[1]=='sub': r=max(x-y,0);pay(a+b+a+4*p+2*(m+1),bits(r));return r
            pay(a+b+3+4*p+1+(2*m if a==b else 0),2);return Cmp(x,y)
    pay(1,0);r=call(entry,[val]);return r,M[0],M[1],M[2]
def start(doc,val,W,C,key='t',batch='R0360',offered=None):
    P=dict(doc['pool']);by={v:k for k,v in pool(doc).items()};cn=dict(doc['declarations']);cn.update(order=3,option=2,truth=2)
    def ins(v):
        if v in by: return by[v]
        if type(v) is int: x=v if v<2**62 else ['natural',v.bit_length(),bin(v)[2:][::-1]]
        elif type(v) is tuple: x=['tuple',[ins(y) for y in v]]
        else: x=['case',v.n,cn[v.n],v.j,ins(v.v)]
        k=f'p{len(P)}';by[v]=k;P[k]=x;return k
    lab=ins(val)
    return dict(batch=batch,start=key,context={'admission':'demo','admission_map':'map','build':'x','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'p','schedule':'no-external-interruption','scope':'serial-root'},pool=P,admissions={'input':lab},offered=['input'],grant={'W':W,'C':C},declarations=doc['declarations'],program=doc['program'],selection=['main','entry',1],builtin_pool=[])
# certificates as Python data -> program value
zr=lambda n:Case('zrow',0,n) if n>=0 else Case('zrow',1,-n-1)
def linked(xs):
    r=()
    for x in reversed(list(xs)): r=(x,r)
    return r
poly=lambda f:linked(map(zr,f))
def cert(f,kind,*a):
    if kind=='fac': c=Case('claim',0,(poly(a[0]),poly(a[1])))
    elif kind=='eis': c=Case('claim',1,(a[0],a[1]))
    else: c=Case('claim',2,linked((p,linked(linked(g) for g in fs)) for p,fs in a[0]))
    return (poly(f),c)
