"""0313 canonical sparse polynomial and certificate graph; prior sealed arithmetic."""
import fraction_base as fb
from fraction_base import *
a,b,c,d,x,y,n,k,r,u,v,t,s=map(V,('a','b','c','d','x','y','n','k','r','u','v','t','s'))
zq=T(P(Z),I);oq=T(P(I),I);zp=T(Z,Z,Z)
def F(name,ps,body):fb.defs[name]=(ps.split(),body)
def yes(cond,ok,bad=Z):return eq(cond,I,ok,bad)
def natlen(v,n):return C('q_nat_eq',length(v),L(n))
def isnil(a):return natlen(a,0)
def head(a):return G(a,0)
def tail(a):return G(a,1)
def cons(h,t):return T(h,t)
def exp(t):return G(t,0)
def coef(t):return G(t,1)
def pzero(c):return eq(C('size',qn(c)),Z,I,Z)
def valid(v):return C('p_valid',v)
def vq(v):return eq(C('q_status',v),Z,I,Z)
def booland(seq,ok=I,bad=Z):
    for p in reversed(seq):ok=yes(p,ok,bad)
    return ok
def qpos(c):return M(qn(c),gt(x,Z,I,Z),'x',Z,'x')
def opok(v):return K('pout',0,v)
bad=K('pout',1,E)
# Trusted fraction arithmetic optimized only for both denominator=1.
for op in ['add','sub','mul']:
    F('p_q'+op,'a b',eq(qd(a),I,eq(qd(b),I,T(C(op,qn(a),qn(b)),I),C('q_'+op+'core',a,b)),C('q_'+op+'core',a,b)))
F('p_qeq','a b',eq(qd(a),qd(b),C('q_order_eq',C('cmp',qn(a),qn(b))),Z))
F('p_expvalid','a',yes(natlen(a,3),booland([C('q_isnat',G(a,i)) for i in range(3)])))
def expcmp(a,b):
    expr=O(1)
    for i in reversed(range(3)):
        expr=Q(G(a,i),G(b,i),O(0),expr,O(2))
    return expr
F('p_expcmp','a b',expcmp(a,b))
F('p_expadd','a b',T(*(A(G(a,i),G(b,i)) for i in range(3))))
F('p_termvalid','t',yes(natlen(t,2),B('c',coef(t),booland([C('p_expvalid',exp(t)),vq(c)],yes(pzero(c),Z,I)))))
# Strict ascending exponent tuple order; tail validation before comparing its head.
F('p_valid','a',yes(isnil(a),I,yes(natlen(a,2),B('h',head(a),B('t',tail(a),booland([C('p_termvalid',V('h')),valid(t)],yes(isnil(t),I,('caseof',C('p_expcmp',exp(V('h')),exp(head(t))),'order',[(0,None,I),(1,None,Z),(2,None,Z)]))))))))
F('p_one','dummy',cons(T(zp,oq),E))
F('p_qneg','a',C('q_negcore',a))
F('p_neg','a',yes(isnil(a),E,cons(T(exp(head(a)),C('p_qneg',coef(head(a)))),C('p_neg',tail(a)))))
# Merge sorted lists; when matching, discard zero coefficient.
merged=B('q',C('p_qadd',coef(x),coef(y)),B('r',C('p_addcore',tail(a),tail(b)),yes(pzero(V('q')),r,cons(T(exp(x),V('q')),r))))
F('p_addcore','a b',yes(isnil(a),b,yes(isnil(b),a,B('x',head(a),B('y',head(b),('caseof',C('p_expcmp',exp(x),exp(y)),'order',[(0,None,cons(x,C('p_addcore',tail(a),b))),(1,None,merged),(2,None,cons(y,C('p_addcore',a,tail(b))))]))))))
F('p_subcore','a b',C('p_addcore',a,C('p_neg',b)))
F('p_shift','t a',yes(isnil(a),E,cons(T(C('p_expadd',exp(t),exp(head(a))),C('p_qmul',coef(t),coef(head(a)))),C('p_shift',t,tail(a)))))
F('p_mulcore','a b',yes(isnil(a),E,yes(isnil(b),E,C('p_addcore',C('p_shift',head(a),b),C('p_mulcore',tail(a),b)))))
F('p_scalecore','a c',yes(pzero(c),E,C('p_shift',T(zp,c),a)))
F('p_eqcore','a b',yes(isnil(a),isnil(b),yes(isnil(b),Z,B('x',head(a),B('y',head(b),booland([C('q_order_eq',C('p_expcmp',exp(x),exp(y))),C('p_qeq',coef(x),coef(y))],C('p_eqcore',tail(a),tail(b))))))))
F('p_pow','a n',eq(n,Z,oq,C('p_qmul',a,C('p_pow',a,S(n,I)))))
F('p_evalterm','t x',B('e',exp(t),C('p_qmul',coef(t),C('p_qmul',C('p_pow',G(x,0),G(V('e'),0)),C('p_qmul',C('p_pow',G(x,1),G(V('e'),1)),C('p_pow',G(x,2),G(V('e'),2)))))))
F('p_evalcore','a x',yes(isnil(a),zq,C('p_qadd',C('p_evalterm',head(a),x),C('p_evalcore',tail(a),x))))
F('p_pointvalid','x',yes(natlen(x,3),booland([vq(G(x,i)) for i in range(3)])))
for op in ['add','sub','mul','eq']:
    F('p_'+op,'a b',booland([valid(a),valid(b)],opok(C('p_'+op+'core',a,b)),bad))
F('p_scale','a c',booland([valid(a),vq(c)],opok(C('p_scalecore',a,c)),bad))
F('p_eval','a x',booland([valid(a),C('p_pointvalid',x)],opok(C('p_evalcore',a,x)),bad))
# Certificate list nodes exactly pair(term,tail). SOS term is (positive rational, g).
# NS paired list node is (f,h). Every item checked before use; malformed tail cannot masquerade as nil.
w,g,f=map(V,('w','g','f'))
sosbody=booland([vq(w),qpos(w),valid(g)],C('p_soswalk',C('p_subcore',a,C('p_scalecore',C('p_mulcore',g,g),w)),tail(b)))
sositem=B('w',head(t),B('g',tail(t),sosbody))
F('p_soswalk','a b',yes(isnil(b),C('p_eqcore',a,E),yes(natlen(b,2),B('t',head(b),yes(natlen(t,2),sositem)))))
F('p_sos','a b',yes(valid(a),C('p_soswalk',a,b)))
nsbody=booland([valid(f),valid(g)],C('p_nswalk',C('p_subcore',a,C('p_mulcore',f,g)),tail(b)))
nsitem=B('f',head(t),B('g',tail(t),nsbody))
F('p_nswalk','a b',yes(isnil(b),C('p_eqcore',a,E),yes(natlen(b,2),B('t',head(b),yes(natlen(t,2),nsitem)))))
F('p_ns','b',C('p_nswalk',C('p_one',Z),b))
# Nested alternative: degree d>0 ascending list of (natural exponent, nonzero depth d-1 subtree).
# depth zero fraction. Inputs ONLY trusted valid; compare same algebra with same q kernels.
def nc(op,d,*x):return C('p_n'+op,d,*x)
def nz(d,a):return eq(d,Z,pzero(a),isnil(a))
def nil(d):return eq(d,Z,zq,E)
F('p_nzero','d a',nz(d,a))
F('p_nadd','d a b',eq(d,Z,C('p_qadd',a,b),yes(isnil(a),b,yes(isnil(b),a,B('x',head(a),B('y',head(b),
    Q(head(x),head(y),cons(x,nc('add',d,tail(a),b)),
      B('q',nc('add',S(d,I),tail(x),tail(y)),B('r',nc('add',d,tail(a),tail(b)),yes(nz(S(d,I),V('q')),r,cons(T(head(x),V('q')),r)))),
      cons(y,nc('add',d,a,tail(b))))))))))
F('p_nshift','d t a',yes(isnil(a),E,cons(T(A(head(t),head(head(a))),nc('mul',S(d,I),tail(t),tail(head(a)))),C('p_nshift',d,t,tail(a)))))
F('p_nmul','d a b',eq(d,Z,C('p_qmul',a,b),yes(isnil(a),E,yes(isnil(b),E,nc('add',d,C('p_nshift',d,head(a),b),nc('mul',d,tail(a),b))))))
# Both nested arms validate structurally to give an apples-to-apples pricing comparison.
nestedbody=booland([C('q_isnat',k),nc('valid',S(d,I),v),yes(nz(S(d,I),v),Z,I),nc('valid',d,tail(a))],yes(isnil(tail(a)),I,lt(k,head(head(tail(a))),I,Z)))
nesteditem=B('k',head(t),B('v',tail(t),nestedbody))
F('p_nvalid','d a',eq(d,Z,vq(a),yes(isnil(a),I,yes(natlen(a,2),B('t',head(a),yes(natlen(t,2),nesteditem))))))
for op in ['add','mul']:
    F('p_nested'+op,'a b',booland([nc('valid',L(3),a),nc('valid',L(3),b)],opok(nc(op,L(3),a,b)),bad))
ops=['add','sub','mul','scale','eval','eq','sos','ns','nestedadd','nestedmul']
arms=[]
for i,op in enumerate(ops):
    p=V('p')
    if op=='ns':target=C('p_ns',p)
    else:target=yes(natlen(p,2),C('p_'+op,head(p),tail(p)),Z if op=='sos' else bad)
    arms.append((i,'p',target))
F('main','cmd',('caseof',V('cmd'),'pcmd',arms))
# R1 admission transport repair only. B14 forbids direct analysis at a live primitive
# operand, including through let bodies. Wrap precisely those expressions in a plain
# identity call. E3 permits analysis in call arguments; values and algorithm unchanged.
F('p_identity','a',a)
def transport(e):
    op,*args=e
    def wrap(v):
        y=v
        while y[0]=='let':y=y[3]
        return C('p_identity',v) if y[0]=='caseof' else v
    if op in ('v','l'):return e
    if op in ('call','tuple'):
        return (op,args[0],tuple(map(transport,args[1]))) if op=='call' else (op,tuple(map(transport,args[0])))
    if op=='case':return (op,args[0],args[1],transport(args[2]))
    if op=='caseof':return (op,transport(args[0]),args[1],[(j,t,transport(b)) for j,t,b in args[2]])
    if op=='let':return (op,args[0],transport(args[1]),transport(args[2]))
    if op=='prim':return (op,args[0],wrap(transport(args[1])),wrap(transport(args[2])))
    if op in ('get','length'):return (op,*map(lambda v:wrap(transport(v)),args))
    raise ValueError(op)
for name,(ps,body) in list(fb.defs.items()):fb.defs[name]=(ps,transport(body))
for name,(ps,rs) in list(fb.rules.items()):fb.rules[name]=(ps,[(pat,transport(body),vs) for pat,body,vs in rs])
def compile_defs():
    doc=fb.compile_defs()
    doc['declarations'] += [['pcmd',len(ops)],['pout',2]]
    return doc
class Meter(fb.Meter):
    def run(self,op,payload):
        self.pay('entry',1,0);return self.call('main',[Case('pcmd',ops.index(op),payload)])
    def __init__(self,doc):
        super().__init__(doc);self.cap=180000
def make_start(doc,op,payload,W,C,key):
    # Same exact catalogue + context convention as bound 0310, new operation choice.
    v=Case('pcmd',ops.index(op),payload);pool=doc['pool'].copy()
    by={v:k for k,v in pool.items() if type(v)==int};by[()]='empty'
    counts=dict(doc['declarations']);counts.update(order=3,option=2,truth=2)
    def install(v):
        if v in by:return by[v]
        if type(v)==int:assert v>=0;val=v
        elif isinstance(v,Case):val=['case',v.ch,counts[v.ch],v.j,install(v.v)]
        else:val=['tuple',[install(c) for c in v]]
        k='p'+str(len(pool));assert k not in pool;by[v]=k;pool[k]=val;return k
    label=install(v)
    return {'batch':'DOT0313','start':key,'context':{'admission':'dot0313','admission_map':'dot0313-map','build':'dot-linux-reference','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'polynomials','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':label},'offered':['input'],'grant':{'W':W,'C':C},'declarations':doc['declarations'],'program':doc['program'],'selection':['main','entry',1],'builtin_pool':doc['builtin_pool']}
