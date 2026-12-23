"""E3 checker graph built from bound 0342 arithmetic base."""
import sys,pathlib,copy,json
q=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else 'q0360')
p=next((q/'inputs').rglob('2026-12-23-DOT-0342-REAL-ROOTS-WITH-CERTIFICATES'));sys.path.insert(0,str(p))
import fraction_base as fb
from fraction_base import V,L,C,T,K,A,S,G,B,Q,M,P,N,O,eq,gt,lt,Z,I,E,Case,z
F=fb.F
def yes(e,ok,bad=Z):return eq(e,I,ok,bad)
def all_(es,ok=I):
 for e in reversed(es):ok=yes(e,ok)
 return ok
def any_(es):
 out=Z
 for e in reversed(es):out=yes(e,I,out)
 return out
def shape(x,k):return C('q_nat_eq',('length',x),L(k))
def nil(x):return shape(x,0)
def h(x):return G(x,0)
def tail(x):return G(x,1)
def cons(x,y):return T(x,y)
def zz(x):return eq(C('size',x),Z,I,Z)
def peq(x,y):return C('q_order_eq',C('cmp',x,y))
def op(k,*a):return C('f_'+k,*a)
a,b,c,d,p,n,r,s,x,y,i,k,t,u,v,f,g,m=map(V,'a b c d p n r s x y i k t u v f g m'.split())
F('f_valid','a',yes(nil(a),I,yes(shape(a,2),all_([C('q_isint',h(a)),op('valid',tail(a))],yes(nil(tail(a)),yes(zz(h(a)),Z,I),I)))))
F('f_len','a',yes(nil(a),Z,A(I,op('len',tail(a)))))
F('f_top','a',yes(nil(tail(a)),h(a),op('top',tail(a))))
F('f_monic','a',all_([op('valid',a),yes(nil(a),Z,I),yes(nil(tail(a)),Z,I)],peq(op('top',a),P(I))))
F('f_cons','a b',all_([nil(b),zz(a)],E) if False else yes(all_([nil(b),zz(a)]),E,cons(a,b)))
F('f_add','a b',yes(nil(a),b,yes(nil(b),a,op('cons',C('add',h(a),h(b)),op('add',tail(a),tail(b))))))
F('f_scale','a b',yes(nil(a),E,yes(zz(b),E,cons(C('mul',h(a),b),op('scale',tail(a),b)))))
F('f_mul','a b',yes(nil(a),E,yes(nil(b),E,op('add',op('scale',b,h(a)),op('cons',P(Z),op('mul',tail(a),b))))))
F('f_eq','a b',yes(nil(a),nil(b),yes(nil(b),Z,yes(peq(h(a),h(b)),op('eq',tail(a),tail(b))))))
F('f_shift','a',yes(nil(a),E,op('add',op('cons',h(a),E),op('mul',T(P(I),T(P(I),E)),op('shift',tail(a))))))
F('f_prime','p',any_([eq(p,L(2),I,Z),eq(p,L(3),I,Z),eq(p,L(5),I,Z),eq(p,A(L(3),L(4)),I,Z)]))
# Signed Euclidean remainder for positive p: magnitude rem adjusted if negative.
F('f_remint','a p',B('r',C('q_rem',C('size',a),p),M(a,r,'x',eq(r,Z,Z,S(p,r)),'x')))
F('f_eisenlower','a p',yes(nil(tail(a)),I,yes(eq(op('remint',h(a),p),Z,I,Z),op('eisenlower',tail(a),p))))
F('f_eisen','f p s',all_([op('prime',p),any_([eq(s,Z,I,Z),eq(s,I,I,Z)])],B('a',eq(s,Z,f,op('shift',f)),all_([op('eisenlower',a,p),yes(eq(op('remint',h(a),C('nmul',p,p)),Z,I,Z),Z,I)]))))
# residues as natural linked lists (fixed remainder vectors may end zero).
F('f_res','a p',yes(nil(a),E,cons(op('remint',h(a),p),op('res',tail(a),p))))
F('f_nlist_eq','a b',yes(nil(a),nil(b),yes(nil(b),Z,yes(C('q_nat_eq',h(a),h(b)),op('nlist_eq',tail(a),tail(b))))))
F('f_resvalid','a p',yes(nil(a),I,yes(shape(a,2),all_([lt(h(a),p,I,Z),op('resvalid',tail(a),p)]))))
F('f_natpoly','a',yes(nil(a),E,cons(P(h(a)),op('natpoly',tail(a)))))
F('f_zeros','k',eq(k,Z,E,cons(Z,op('zeros',S(k,I)))))
F('f_nz','a',yes(nil(a),Z,eq(h(a),Z,op('nz',tail(a)),I)))
F('f_addmod','a b p',B('r',A(a,b),lt(r,p,r,S(r,p))))
F('f_submod','a b p',lt(a,b,S(A(a,p),b),S(a,b)))
F('f_mmul','a b p',eq(b,Z,Z,op('addmod',a,op('mmul',a,S(b,I),p),p)))
F('f_step','r d t c p',yes(nil(d),E,cons(op('submod',c,op('mmul',t,h(d),p),p),op('step',tail(r),tail(d),t,h(r),p))))
F('f_fieldrem','f d p k',yes(nil(f),op('zeros',k),B('r',op('fieldrem',tail(f),d,p,k),op('step',r,d,op('top',r),h(f),p))))
# enumerate monic divisor low coefficients of fixed length k, implicit leading 1
F('f_enum','f p k n d',eq(n,k,op('nz',op('fieldrem',f,d,p,k)),op('digits',f,p,k,n,d,Z)))
F('f_digits','f p k n d i',eq(i,p,I,yes(op('enum',f,p,k,A(n,I),cons(i,d)),op('digits',f,p,k,n,d,A(i,I)))))
F('f_irdegrees','f p n k',gt(A(k,k),n,I,yes(op('enum',f,p,k,Z,E),op('irdegrees',f,p,n,A(k,I)))))
F('f_irred','f p',all_([yes(nil(f),Z,I),yes(nil(tail(f)),Z,I),op('resvalid',f,p),eq(op('top',f),I,I,Z)],op('irdegrees',f,p,S(op('len',f),I),I)))
# multiply signed factors (given as natural residues)
F('f_factorsok','a p',yes(nil(a),I,yes(shape(a,2),yes(op('irred',h(a),p),op('factorsok',tail(a),p)))))
F('f_factorprod','a',yes(nil(a),cons(P(I),E),op('mul',op('natpoly',h(a)),op('factorprod',tail(a)))))
F('f_rowok','f r',yes(shape(r,2),B('p',h(r),B('a',G(r,1),all_([op('prime',p),yes(nil(a),Z,I),op('factorsok',a,p),op('nlist_eq',op('res',f,p),op('res',op('factorprod',a),p))])))))
F('f_rowsok','f s',yes(nil(s),I,yes(shape(s,2),yes(op('rowok',f,h(s)),op('rowsok',f,tail(s))))))
# subset of degrees, repeated factors independent
F('f_subset','a k',eq(k,Z,I,yes(nil(a),Z,B('n',S(op('len',h(a)),I),yes(op('subset',tail(a),k),I,gt(n,k,Z,op('subset',tail(a),S(k,n))))))))
F('f_allallow','s k',yes(nil(s),I,yes(op('subset',G(h(s),1),k),op('allallow',tail(s),k))))
F('f_exclude','s n k',gt(A(k,k),n,I,yes(op('allallow',s,k),Z,op('exclude',s,n,A(k,I)))))
F('f_mod','f s',all_([lt(op('len',f),A(L(4),L(4)),I,Z),yes(nil(s),Z,I),op('rowsok',f,s)],op('exclude',s,S(op('len',f),I),I)))
# Input tuple (f, claim case: factor(a,b) / eisenstein(p,shift) / modular(rows)).
cert=V('cert')
F('f_claim','f cert',('caseof',cert,'claim',[
 (0,'a',yes(shape(a,2),yes(all_([op('monic',G(a,0)),op('monic',G(a,1)),op('eq',f,op('mul',G(a,0),G(a,1)))]),K('answer',0,E)))),
 (1,'a',yes(shape(a,2),yes(op('eisen',f,G(a,0),G(a,1)),K('answer',1,E)))),
 (2,'a',yes(op('mod',f,a),K('answer',2,E)))
]))
F('main','x',yes(shape(x,2),B('f',G(x,0),yes(op('monic',f),op('claim',f,G(x,1))))))
# Bridge direct/let-peeled analysis per E3 B14.
F('f_bridge','a',a)
def transport(e):
 if isinstance(e,tuple):
  y=tuple(transport(t) for t in e)
  if y and y[0] in ('prim','get','length'):
   def guard(z):
    x=z
    while x[0]=='let':x=x[3]
    return C('f_bridge',z) if x[0]=='caseof' else z
   k=2 if y[0]=='prim' else 1
   return y[:k]+tuple(guard(z) for z in y[k:])
  return y
 if isinstance(e,list):return [transport(x) for x in e]
 return e
fb.defs={k:(ps,transport(body)) for k,(ps,body) in fb.defs.items()}
fb.rules={k:(ps,[(pat,transport(b),vs) for pat,b,vs in rs]) for k,(ps,rs) in fb.rules.items()}
need=set()
def visit(k):
 if k in need:return
 need.add(k)
 for b in ([fb.defs[k][1]] if k in fb.defs else [b for _,b,_ in fb.rules[k][1]]):walk(b)
def walk(x):
 if isinstance(x,tuple):
  if x and x[0]=='call':visit(x[1])
  for z in x:walk(z)
 elif isinstance(x,list):
  for z in x:walk(z)
visit('main')
fb.defs={k:v for k,v in fb.defs.items() if k in need};fb.rules={k:v for k,v in fb.rules.items() if k in need}
DOC=fb.compile_defs();DOC['declarations']=[['zrow',2],['claim',3],['answer',3]]
def linked(xs):
 r=()
 for x in reversed(xs):r=(x,r)
 return r
def poly(xs):return linked(list(map(z,xs)))
def payload(c):
 f=poly(c['f']);k=c['kind']
 if k=='factor':a=Case('claim',0,(poly(c['a']),poly(c['b'])))
 elif k=='eisenstein':a=Case('claim',1,(c['p'],c['shift']))
 else:a=Case('claim',2,linked([(r['p'],linked([linked(f) for f in r['factors']])) for r in c['rows']]))
 return f,a
def model(c,cap=250000):
 mt=fb.Meter(DOC);mt.cap=cap;mt.pay('entry',1,0);out=mt.call('main',[payload(c)]);return out,mt
def start(c,key,W,C):
 pool=DOC['pool'].copy();by={v:k for k,v in pool.items() if type(v)==int};by[()]='empty';counts=dict(DOC['declarations']);counts.update(order=3,option=2,truth=2)
 def install(v):
  if v in by:return by[v]
  if type(v)==int:val=v
  elif isinstance(v,Case):val=['case',v.ch,counts[v.ch],v.j,install(v.v)]
  else:val=['tuple',[install(x) for x in v]]
  k='p'+str(len(pool));by[v]=k;pool[k]=val;return k
 label=install(payload(c))
 return dict(batch='DOT0360',start=key,context={'admission':'demo','admission_map':'map','build':'dot-linux-reference','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'poly-cert','schedule':'no-external-interruption','scope':'serial-root'},pool=pool,admissions={'input':label},offered=['input'],grant={'W':W,'C':C},declarations=DOC['declarations'],program=DOC['program'],selection=['main','entry',1],builtin_pool=[])
