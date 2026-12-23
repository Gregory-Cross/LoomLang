"""Educational supplied integer polynomial identities, E3 expression graph."""
import fraction_base as fb
from fraction_base import V,L,C,T,K,A,S,G,B,Q,M,P,N,O,eq,gt,lt,Z,I,E,Case,z,display,pack,encode
from fraction_base import length
F=fb.F
a,b,c,d,p,q,r,s,x,y,n,k,u,v,t,j,m=map(V,'a b c d p q r s x y n k u v t j m'.split())
def yes(e,ok,bad=Z):return eq(e,I,ok,bad)
def all_(es,ok=I,bad=Z):
    for e in reversed(es):ok=yes(e,ok,bad)
    return ok
def shape(e,k):return C('q_nat_eq',length(e),L(k))
def nil(e):return shape(e,0)
def h(e):return G(e,0)
def tail(e):return G(e,1)
def cons(e,t):return T(e,t)
def zz(e):return eq(C('size',e),Z,I,Z)
def nz(e):return yes(zz(e),Z,I)
def intok(e):return C('q_isint',e)
def natok(e):return C('q_isnat',e)
def peq(a,b):return C('q_order_eq',C('cmp',a,b))
def mul(a,b):return C('mul',a,b)
def add(a,b):return C('add',a,b)
def sub(a,b):return C('sub',a,b)
def neg(a):return C('neg',a)
def pi(a):return C('fromnat',a)
def pos(a):return all_([natok(a)],gt(a,Z,I,Z))
def call(name,*args):return C('s_'+name,*args)
# canonical low-to-high list; no trailing zero.
F('s_valid','a',yes(nil(a),I,yes(shape(a,2),all_([intok(h(a)),call('valid',tail(a))],yes(nil(tail(a)),nz(h(a)),I)))))
F('s_len','a',yes(nil(a),Z,A(I,call('len',tail(a)))))
F('s_cons','a b',all_([nil(b),zz(a)],E,cons(a,b)))
# Strictly decreasing polynomial length, so recursion terminates.
F('s_add','a b',yes(nil(a),b,yes(nil(b),a,call('cons',add(h(a),h(b)),call('add',tail(a),tail(b))))))
F('s_neg','a',yes(nil(a),E,cons(neg(h(a)),call('neg',tail(a)))))
F('s_scale','a b',yes(nil(a),E,yes(zz(b),E,cons(mul(h(a),b),call('scale',tail(a),b)))))
F('s_mul','a b',yes(nil(a),E,yes(nil(b),E,call('add',call('scale',b,h(a)),call('cons',P(Z),call('mul',tail(a),b))))))
F('s_eq','a b',yes(nil(a),nil(b),yes(nil(b),Z,all_([peq(h(a),h(b))],call('eq',tail(a),tail(b))))))
F('s_derivtail','a n',yes(nil(a),E,cons(mul(h(a),pi(n)),call('derivtail',tail(a),A(n,I)))))
F('s_deriv','a',yes(nil(a),E,call('derivtail',tail(a),I)))
# right-limit sign by exact homogeneous rational evaluation; returned (numerator,denominator power).
F('s_hom','a x y',yes(nil(tail(a)),T(h(a),P(I)),B('t',call('hom',tail(a),x,y),B('r',mul(G(t,1),y),T(add(mul(h(a),r),mul(x,G(t,0))),r)))))
F('s_sign','a',yes(zz(a),Z,eq(C('sign',a),I,L(2),I))) # 0 zero, 1 positive, 2 negative
F('s_right','a x y',yes(nil(a),Z,B('r',call('sign',G(call('hom',a,x,y),0)),eq(r,Z,call('right',call('deriv',a),x,y),r))))
F('s_top','a',yes(nil(tail(a)),h(a),call('top',tail(a))))
F('s_parity','a',yes(nil(a),Z,S(I,call('parity',tail(a)))))
F('s_inf','a n',B('r',call('sign',call('top',a)),eq(n,Z,r,eq(call('parity',tail(a)),I,S(L(3),r),r))))
# endpoint tag: tuple (mode, signed numerator, nat denominator). mode 0 finite,1 -inf,2 +inf.
F('s_esign','a x',eq(G(x,0),Z,call('right',a,G(x,1),pi(G(x,2))),call('inf',a,eq(G(x,0),I,I,Z))))
F('s_endpoint','x',all_([shape(x,3),natok(G(x,0)),intok(G(x,1)),pos(G(x,2))],lt(G(x,0),L(3),I,Z)))
# pair check: interval finite strictly ordered, or whole line exactly -inf,+inf.
F('s_interval','x y',all_([call('endpoint',x),call('endpoint',y)],eq(G(x,0),Z,eq(G(y,0),Z,('caseof',C('cmp',mul(G(x,1),pi(G(y,2))),mul(G(y,1),pi(G(x,2)))),'order',[(0,None,I),(1,None,Z),(2,None,Z)]),Z),eq(G(x,0),I,eq(G(y,0),L(2),I,Z),Z))))
# row (A,B,Q,R) with R=[] exactly final. No arbitrary missing final division.
a1,b1=V('aa'),V('bb')
rec=all_([pos(a1),pos(b1),call('valid',q),call('valid',r),lt(call('len',r),call('len',b),I,Z)],
    all_([call('eq',call('scale',a,pi(a1)),call('add',call('mul',q,b),call('scale',r,neg(pi(b1)))))],
         yes(nil(r),nil(tail(s)),call('verify',b,r,tail(s)))))
F('s_verify','a b s',yes(shape(s,2),B('t',h(s),yes(shape(t,4),B('aa',G(t,0),B('bb',G(t,1),B('q',G(t,2),B('r',G(t,3),rec)))))),Z))
# variation accumulator; signs never zero on a validated nonzero polynomial.
F('s_vwalk','s x n k',yes(nil(s),k,B('r',G(h(s),3),yes(nil(r),k,B('j',call('esign',r,x),call('vwalk',tail(s),x,j,eq(n,j,k,A(k,I))))))))
F('s_variation','a b s x',B('n',call('esign',a,x),yes(nil(b),Z,B('j',call('esign',b,x),call('vwalk',s,x,j,eq(n,j,Z,I))))))
# exact zero count success tagged separately from refused.
bad=K('sturm',1,E)
ok=lambda v:K('sturm',0,v)
calc=B('l',call('variation',p,q,s,x),B('r',call('variation',p,q,s,y),gt(r,V('l'),bad,B('n',S(V('l'),r),eq(n,k,ok(n),bad)))))
F('s_checked','p x y s k',B('q',call('deriv',p),yes(nil(q),yes(nil(s),eq(k,Z,ok(Z),bad),bad),yes(call('verify',p,q,s),calc,bad))))
F('main','d',yes(shape(d,5),B('p',G(d,0),B('x',G(d,1),B('y',G(d,2),B('s',G(d,3),B('k',G(d,4),
    all_([call('valid',p),yes(nil(p),Z,I),call('interval',x,y),natok(k)],call('checked',p,x,y,s,k),bad)))))),bad))
# Match 0313 admission transport wrapping only case analyses in live primitive operands.
F('s_identity','a',a)
def transport(e):
    op,*args=e
    def wrap(v):
        t=v
        while t[0]=='let':t=t[3]
        return C('s_identity',v) if t[0]=='caseof' else v
    if op in ('v','l'):return e
    if op in ('call','tuple'):return (op,args[0],tuple(map(transport,args[1]))) if op=='call' else (op,tuple(map(transport,args[0])))
    if op=='case':return (op,args[0],args[1],transport(args[2]))
    if op=='caseof':return (op,transport(args[0]),args[1],[(j,t,transport(b)) for j,t,b in args[2]])
    if op=='let':return (op,args[0],transport(args[1]),transport(args[2]))
    if op=='prim':return (op,args[0],wrap(transport(args[1])),wrap(transport(args[2])))
    if op in ('get','length'):return (op,*map(lambda v:wrap(transport(v)),args))
    raise ValueError(op)
# Remove unneeded definitions by call reachability (including rules).
def calls(e):
    op,*a=e
    if op=='call':
        yield a[0]
        for i in a[1]:yield from calls(i)
    elif op=='tuple':
        for i in a[0]:yield from calls(i)
    elif op=='let':yield from calls(a[1]);yield from calls(a[2])
    elif op=='caseof':
        yield from calls(a[0])
        for _,_,b in a[2]:yield from calls(b)
    elif op=='case':yield from calls(a[2])
    elif op=='prim':yield from calls(a[1]);yield from calls(a[2])
    elif op in ('get','length'):
        for b in a:yield from calls(b)
needed={'main','nmul','s_identity'}
todo=list(needed)
while todo:
    name=todo.pop()
    es=[fb.defs[name][1]] if name in fb.defs else [b for _,b,_ in fb.rules[name][1]]
    for e in es:
        for f in calls(e):
            if f not in needed:needed.add(f);todo.append(f)
fb.defs={name:(ps,transport(body)) for name,(ps,body) in fb.defs.items() if name in needed}
fb.rules={name:(ps,[(pat,transport(body),vs) for pat,body,vs in rs]) for name,(ps,rs) in fb.rules.items() if name in needed}
DOC=fb.compile_defs();DOC['declarations']=[['zrow',2],['sturm',2]]
class Meter(fb.Meter):
    def __init__(self,doc,fast=False):
        super().__init__(doc);self.fast=fast;self.cap=180000
    def pay(self,row,w,c):
        if self.W+w>10_000_000 or self.C+c>10_000_000:raise RuntimeError('grant-cap')
        super().pay(row,w,c)
    def call(self,d,args):
        if self.fast and d=='nmul':
            a,b=args;u,v=fb.bt(a),fb.bt(b);p=fb.bt(2*(u+v+2))
            self.pay('hypothetical.mul',4*(u+v)+8*p+2*u*v,fb.bt(a*b));return a*b
        return super().call(d,args)
    def run(self,payload):
        self.pay('entry',1,0);return self.call('main',[payload])
def start(payload,key):
    # arbitrary graph payload; keep same transport as original.
    pool=DOC['pool'].copy();by={v:k for k,v in pool.items() if type(v)==int};by[()]='empty'
    counts=dict(DOC['declarations']);counts.update(order=3,option=2,truth=2)
    def install(v):
        if v in by:return by[v]
        if type(v)==int:assert v>=0;val=v
        elif isinstance(v,Case):val=['case',v.ch,counts[v.ch],v.j,install(v.v)]
        else:val=['tuple',[install(x) for x in v]]
        k='p'+str(len(pool));by[v]=k;pool[k]=val;return k
    label=install(payload)
    return dict(batch='DOT0342',start=key,context={'admission':'dot0342','admission_map':'dot0342-map','build':'dot-linux-reference','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'sturm','schedule':'no-external-interruption','scope':'serial-root'},pool=pool,admissions={'input':label},offered=['input'],grant={'W':10_000_000,'C':10_000_000},declarations=DOC['declarations'],program=DOC['program'],selection=['main','entry',1],builtin_pool=[])
