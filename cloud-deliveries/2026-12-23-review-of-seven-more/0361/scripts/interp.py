"""Reviewer's own interpreter of E3 graphs (a3b-pair, no schedule), prices from the E3-b table. Values: int, tuple, K."""
import sys,threading
sys.setrecursionlimit(10**6);threading.stack_size(900*1024*1024)
class K:
    __slots__=('c','j','v')
    def __init__(s,c,j,v): s.c=c;s.j=j;s.v=v
    def __eq__(s,o): return type(o) is K and s.c==o.c and s.j==o.j and type(s.v)==type(o.v) and s.v==o.v
    def __hash__(s): return hash((s.c,s.j,s.v))
    def __repr__(s): return show(s)
NONE=K('option',0,())
def same(a,b):
    if type(a)!=type(b): return False
    if type(a) is tuple: return len(a)==len(b) and all(map(same,a,b))
    if type(a) is K: return a.c==b.c and a.j==b.j and same(a.v,b.v)
    return a==b
def show(v):
    if type(v) is int: return str(v)
    if type(v) is tuple: return '⟨'+','.join(map(show,v))+'⟩'
    return '%s.%d(%s)'%(v.c,v.j,show(v.v))
class Unmatched(Exception): pass
class Cap(Exception): pass
bw=lambda x:x.bit_length() or 1
h=lambda v:bw(v) if type(v) is int else 1
class M:
    def __init__(s,doc,cap=10**9):
        s.defs=doc['program']['definitions'];s.pool={};s.raw=doc['pool'];s.W=s.C=s.E=0;s.cap=cap
        s.code={}
        for k in s.raw: s.pv(k)
    def pv(s,k):
        if k not in s.pool:
            v=s.raw[k]
            s.pool[k]=v if type(v) is int else tuple(map(s.pv,v[1])) if v[0]=='tuple' else K(v[1],v[3],s.pv(v[4]))
        return s.pool[k]
    def pay(s,w,c):
        s.W+=w;s.C+=c;s.E+=1
        if s.E>s.cap: raise Cap()
    def fn(s,d):
        f=s.code.get(d)
        if f: return f
        D=s.defs[d];st=D['sites']
        def comp(n):
            x=st[n];t=x[0]
            if t=='local':
                b=x[1]
                def g(e): s.pay(1,0);return e[b]
            elif t=='literal':
                v=s.pool[x[1]]
                def g(e): s.pay(1,0);return v
            elif t=='call':
                a=[comp(y) for y in x[2]];tgt=x[1]
                def g(e):
                    r=[y(e) for y in a];s.pay(1,0);return s.fn(tgt)(r)
            elif t=='let':
                i=comp(x[1]);b=comp(x[2]);nm=d+'.'+n
                def g(e): return b({**e,nm:i(e)})
            elif t=='tuple':
                a=[comp(y) for y in x[1]]
                def g(e):
                    r=tuple([y(e) for y in a]);s.pay(sum(map(h,r))+len(r)+1,len(r)+1);return r
            elif t=='case':
                p=comp(x[3]);c,j=x[1],x[2]
                def g(e): v=p(e);s.pay(h(v)+2,2);return K(c,j,v)
            elif t=='case_of':
                u=comp(x[1]);c=x[2];br={j:(comp(y),'%s.%s.b%d'%(d,n,i)) for i,(j,y) in enumerate(x[3])};el=None if x[4] is None else comp(x[4])
                def g(e):
                    v=u(e)
                    if type(v) is not K or v.c!=c: return NONE
                    if v.j in br: f,nm=br[v.j];return f({**e,nm:v.v})
                    return el(e)
            elif t=='prim':
                l,r=map(comp,x[2]);op=x[1]
                def g(e):
                    a=l(e);b=r(e)
                    if type(a) is not int or type(b) is not int: s.pay(h(a)+h(b)+1,0);return NONE
                    p,q=bw(a),bw(b);m=max(p,q);k=bw(2*(p+q+2))
                    if op=='add': s.pay(p+q+3*(m+1)+4*k,bw(a+b));return a+b
                    if op=='sub': z=max(0,a-b);s.pay(2*p+q+4*k+2*(m+1),bw(z));return z
                    s.pay(p+q+4+4*k+(2*m if p==q else 0),2);return K('order',(a>b)+(a>=b),())
            elif t=='get':
                l,r=map(comp,x[1:])
                def g(e):
                    a=l(e);b=r(e)
                    if type(a) is tuple and type(b) is int and b<len(a): s.pay(2+bw(b),0);return a[b]
                    s.pay(h(a)+h(b)+1,0);return NONE
            elif t=='length':
                l=comp(x[1])
                def g(e):
                    a=l(e)
                    if type(a) is tuple: s.pay(1+bw(len(a)),bw(len(a)));return len(a)
                    s.pay(h(a)+1,0);return NONE
            else: raise ValueError(t)
            return g
        if 'root' in D:
            b=comp(D['root']);ps=[d+'.'+p for p in D['parameters']]
            f=lambda a:b(dict(zip(ps,a)))
        else:
            rs=[(r['patterns'],comp(r['body'])) for r in D['rules']]
            def mt(p,v,e,i):
                if p[0]=='var': e['%s.r%d.%s'%(d,i,p[1])]=v;return True
                if type(v) is not K or v.c!=p[1] or v.j!=p[2]: return False
                return mt(p[3][0],v.v,e,i) if p[3] else v.v==()
            def f(a):
                for i,(ps,b) in enumerate(rs):
                    e={}
                    if all(mt(p,v,e,i) for p,v in zip(ps,a)): return b(e)
                raise Unmatched(d)
        s.code[d]=f;return f
    def call(s,d,args): s.W=s.C=s.E=0;return s.fn(d)(list(args))
    def start(s,v): s.W=s.C=s.E=0;s.pay(1,0);return s.fn('main')([v])
def big(f):
    r=[None];e=[None]
    def g():
        try:r[0]=f()
        except BaseException as x:
            import traceback;traceback.print_exc();e[0]=x
    t=threading.Thread(target=g);t.start();t.join()
    if e[0]: raise e[0]
    return r[0]
