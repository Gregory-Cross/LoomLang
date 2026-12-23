"""Generate actual resolved-graph-shaped candidates using the sealed 0435 API.
No native admission claim. Functions use the existing seven-op proposed rows,
natural read/compare, tuples, calls and lets. No host transcendental in candidate.
"""
import sys,pathlib
PARENT=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,str(next((PARENT/'inputs/dot-deliveries').glob('*0435*'))))
from checker import *
M=lambda a,b:P('mul',a,b)
Div=lambda a,b:G(P('divmod',a,b),L(0))
Rem=lambda a,b:G(P('divmod',a,b),L(1))
Sh=lambda a,b:P('shr',a,b)
def make(kind):
 p=Program('a4-pair')
 a,b,c,d,e,f,i,j,k,l,u,v,s,t,n,q,z,x,y,lo,hi,h,sl,sh,pl,ph,nl,nh=map(V,'a b c d e f i j k l u v s t n q z x y lo hi h sl sh pl ph nl nh'.split())
 def fun(name,args,body):p.d(name,args,body)
 # unsigned rational pair n,d (d>0; no normalization needed)
 fun('frac_add','a b',T(Add(M(G(a,L(0)),G(b,L(1))),M(G(b,L(0)),G(a,L(1)))),M(G(a,L(1)),G(b,L(1)))))
 fun('frac_mul','a b',T(M(G(a,L(0)),G(b,L(0))),M(G(a,L(1)),G(b,L(1)))))
 fun('frac_div','a b',Lt(L(0),G(b,L(0)),T(L(1),T(M(G(a,L(0)),G(b,L(1))),M(G(a,L(1)),G(b,L(0))))),T(L(0),T(L(0),L(1)))))
 fun('ceil','n d',Div(Add(n,Sub(d,L(1))),d))
 fun('interval','a s',T(Div(M(G(a,L(0)),s),G(a,L(1))),C('ceil',M(G(a,L(0)),s),G(a,L(1)))))
 fun('iv_add','a b',T(Add(G(a,L(0)),G(b,L(0))),Add(G(a,L(1)),G(b,L(1)))))
 fun('iv_sub_nonnegative','a b',T(Sub(G(a,L(0)),G(b,L(1))),Sub(G(a,L(1)),G(b,L(0)))))
 fun('iv_mul','a b s',T(Div(M(G(a,L(0)),G(b,L(0))),s),C('ceil',M(G(a,L(1)),G(b,L(1))),s)))
 fun('iv_div','a b s',Lt(L(0),G(b,L(0)),T(L(1),T(Div(M(G(a,L(0)),s),G(b,L(1))),C('ceil',M(G(a,L(1)),s),G(b,L(0))))),T(L(0),T(L(0),L(0)))))
 # Output flags: 0 undecided, 1 all decimal digits certified. Bounds included.
 fun('print_digits','l h s d',Let('x',Div(M(l,d),s),Let('y',Div(M(h,d),s),T(Eq(x,y),l,h,x,y))))
 # invariant l*l <= n < h*h; bisection
 fun('root_loop','n l h',Le(Sub(h,l),L(1),T(l,h),Let('m',Sh(Add(l,h),L(1)),Le(M(V('m'),V('m')),n,C('root_loop',n,V('m'),h),C('root_loop',n,l,V('m'))))))
 fun('root','n s',C('root_loop',M(n,M(s,s)),L(0),M(Add(n,L(1)),s)))
 # Validate arbitrary widened bracket; strict upper > sqrt unless exact lower.
 fun('check_root','n s l h',Let('z',M(n,M(s,s)),All(Lt(l,h),Le(M(l,l),z),Lt(z,M(h,h)))))
 # atan sum with alternating sign (phase toggles 0 positive, 1 negative).
 # pl/ph tally positive lower/upper, nl/nh negative lower/upper.
 r=V('r');power=V('power');phase=V('phase')
 fun('atan_loop','s q power k phase pl ph nl nh',Let('r',Div(s,M(k,power)),Eq(r,L(0),T(Sub(pl,Add(nh,L(1))),Add(Sub(ph,nl),L(1))),Eq(phase,L(0),C('atan_loop',s,q,M(power,M(q,q)),Add(k,L(2)),L(1),Add(pl,r),Add(ph,Add(r,L(1))),nl,nh),C('atan_loop',s,q,M(power,M(q,q)),Add(k,L(2)),L(0),pl,ph,Add(nl,r),Add(nh,Add(r,L(1))))))))
 fun('atan','s q',C('atan_loop',s,q,q,L(1),L(0),L(0),L(0),L(0),L(0)))
 fun('pi_bounds','s',Let('a',C('atan',s,L(5)),Let('b',C('atan',s,L(239)),T(Sub(M(L(16),G(a,L(0))),M(L(4),G(b,L(1)))),Sub(M(L(16),G(a,L(1))),M(L(4),G(b,L(0))))))))
 # atanh(1/3). At first quotient 0, tail < 9/8 units, so +2.
 fun('log_loop','s power k l i',Let('r',Div(s,M(power,k)),Eq(r,L(0),T(M(L(2),l),M(L(2),Add(Add(l,i),L(2)))),C('log_loop',s,M(power,L(9)),Add(k,L(2)),Add(l,r),Add(i,L(1))))))
 fun('log_bounds','s',C('log_loop',s,L(3),L(1),L(0),L(0)))
 # e positive series. n! denominator; first omitted floor 0 and n>=2.
 fun('e_loop','s n power l i',Let('r',Div(s,power),Eq(r,L(0),T(l,Add(Add(l,i),L(2))),C('e_loop',s,Add(n,L(1)),M(power,Add(n,L(1))),Add(l,r),Add(i,L(1))))))
 fun('e_bounds','s',C('e_loop',s,L(0),L(1),L(0),L(0)))
 fun('phi','s a',T(Sh(Add(s,G(a,L(0))),L(1)),C('ceil',Add(s,G(a,L(1))),L(2))))
 # data [scale, decimal scale, bound_lo, bound_hi] where last two only certificate
 a=V('a'); result=V('result')
 if kind in ('sqrt2','phi'):
  rad=L(2 if kind=='sqrt2' else 5)
  calc=C('root',rad,s)
  if kind=='phi':calc=C('phi',s,calc)
 elif kind in ('pi','log2','e'):calc=C({'pi':'pi_bounds','log2':'log_bounds','e':'e_bounds'}[kind],s)
 elif kind.startswith('check_'):
  rad=L(2 if kind=='check_sqrt2' else 5)
  supplied=T(G(a,L(2)),G(a,L(3)))
  calc=C('phi',s,supplied) if kind=='check_phi' else supplied
 elif kind=='library':
  # small finite known sample, each function actually reached.
  p.d('entrypoint','a',T(C('frac_add',G(a,L(0)),G(a,L(1))),C('frac_mul',G(a,L(0)),G(a,L(1))),C('frac_div',G(a,L(0)),G(a,L(1))),C('interval',G(a,L(0)),G(a,L(2))),C('iv_add',G(a,L(3)),G(a,L(4))),C('iv_sub_nonnegative',G(a,L(3)),G(a,L(4))),C('iv_mul',G(a,L(3)),G(a,L(4)),G(a,L(2))),C('iv_div',G(a,L(3)),G(a,L(4)),G(a,L(2)))))
  return p
 else:raise ValueError(kind)
 body=Let('result',calc,C('print_digits',G(result,L(0)),G(result,L(1)),s,d))
 if kind.startswith('check_'):
  body=Eq(C('check_root',rad,s,G(a,L(2)),G(a,L(3))),L(1),body,T(L(2),L(0),L(0),L(0),L(0)))
 # Scale 0 divides by zero below, and both floors would agree at 0: answer 'invalid' instead.
 p.d('entrypoint','a',Let('s',G(a,L(0)),Let('d',G(a,L(1)),Lt(L(0),s,body,T(L(2),L(0),L(0),L(0),L(0))))))
 return p
