"""Static cost-envelope formula for the three E3 source programs.
No program values are evaluated here. The recurrence uses branch maxima and costs
of bounded body activations; source digest checks are the caller's responsibility.
"""
from functools import lru_cache
def bits(x):return max(1,x.bit_length())
def plus(*pairs):return tuple(sum(p[j] for p in pairs) for j in (0,1))
def times(k,p):return k*p[0],k*p[1]
def maximum(*p):return tuple(max(x[j]for x in p)for j in (0,1))
ZERO=(0,0)
class Formula:
 def __init__(self,program):
  self.p=program['program']['definitions']
 @lru_cache(None)
 def local(self,name,D,weights=()):
  """Bound a body (exclude caller's 1) using widths <= D and call body weights.
  Branches use coordinatewise maxima, never infer an answer."""
  weights=dict(weights);s=self.p[name]['sites'];P=bits(4*D+4)
  @lru_cache(None)
  def go(k):
   e=s[k];t=e[0]
   if t in ('literal','local'):return 1,0
   if t=='let':return plus(go(e[1]),go(e[2]))
   if t=='case_of':return plus(go(e[1]),maximum(ZERO,*(go(a[1])for a in e[3]),*( [go(e[4])] if e[4]else [])))
   if t=='call':return plus((1,0),weights.get(e[1],ZERO),*(go(a)for a in e[2]))
   if t=='prim':
    q={'compare':(4*D+4+4*P,2),'add':(5*D+3+4*P,D+1),'sub':(5*D+2+4*P,D)}[e[1]]
    return plus(q,*(go(a)for a in e[2]))
   if t=='tuple':return plus((len(e[1])*(D+1)+1,len(e[1])+1),*(go(a)for a in e[1]))
   if t=='case':return plus((D+2,2),go(e[3]))
   if t=='get':return plus((2*D+1,0),go(e[1]),go(e[2]))
   if t=='length':return plus((D+1,D),go(e[1]))
   raise ValueError(t)
  d=self.p[name]
  return go(d['root']) if 'root' in d else maximum(ZERO,*(go(r['body'])for r in d['rules']))
 def cost(self,n,D,**w):return self.local(n,D,tuple(sorted(w.items())))

def pell(p,data):
 f=Formula(p);q,e=data['question'],data['evidence'];d,x,y=q['d'],q['x'],q['y'];a0=e['a0'];rows=e['period'];L=len(rows)
 if q['claim']!='plus' or min(d,x,y)<=0 or a0<0 or any(len(r)!=3 or min(r)<0 for r in rows):raise ValueError('shape')
 A=max([a0,1,*[max(r)for r in rows]])
 B=bits(max(A,L,6,d));Q=bits(max(x,y,1))
 # Multiplication uses ladder driven by the smaller operand; its doubled weight
 # and partial product fit within product operand width sum +2.
 def mul(s,t):
  D=s+t+2
  ladder=times(min(s,t)+1,f.cost('ladder',D))
  return f.cost('mul',D,ladder=ladder)
 def helper(D):
  return f.cost('isnat',D,orderNat=f.cost('orderNat',D))
 # main's two possible squared arguments (a0 and a0+1)
 D=max(2*B+3,Q)
 total=plus((1,0),f.cost('main',D,isnat=helper(D),eqtag=f.cost('eqtag',D),mul=mul(B+1,B+1)))
 # After i continuant steps, both continuants <= max(a0,1)*prod(1+previous coefficient).
 U=bits(max(a0,1));ap=a0
 for r in rows:
  c=bits(ap+1)
  T=max(2*B+3,U+c+3,Q)
  costmul=maximum(mul(B+1,B+1),mul(c,U))
  total=plus(total,f.cost('loop',T,isnat=helper(T),eqtag=f.cost('eqtag',T),mul=costmul))
  U+=c;ap=r[2]
 # final odd-period doubling, optional final comparison; at most one call to finish
 D=max(2*U+3,Q,3)
 total=plus(total,f.cost('finish',D,pair=f.cost('pair',D),mul=mul(U,U)))
 return total

def prime(p,data):
 f=Formula(p);q,e=data['question'],data['evidence']
 if q['claim']!='prime' or q['n']<2:raise ValueError('shape')
 # use actual visible node labels and magnitude cap, not primality
 def node(n,tree):
  rows=tree.get('factors',[]);B=bits(max(n,len(rows),6));D=2*B+3
  def mul(s,t):return f.cost('mul',s+t+2,mulstep=times(min(s,t)+1,f.cost('mulstep',s+t+2)))
  def mmul():
   Z=B+2;return f.cost('mmul',Z,mmstep=times(B+1,f.cost('mmstep',Z,addmod=f.cost('addmod',Z))))
  def pw(t):
   return f.cost('pow',B+2,mmul=mmul(),powstep=times(bits(max(1,t))+1,f.cost('powstep',B+2,mmul=mmul())))
  def rowcost(r):
   k,t,child=r['k'],r['t'],r['q']
   v=max(B,bits(max(k,t,child)))
   # failed row checking may compare labels wider than n; only guard-passed arithmetic uses operands <= n.
   prod=times(min(k,B+1)+1,f.cost('prod',D,mul=mul(B,B)))
   childcost=node(child,r['proof']) if 1<child<n else ZERO
   return f.cost('rows',max(D,v),mul=mul(B,B),prime=childcost,pow=pw(min(t,n)),prod=prod)
  # For leaf, no recursive rows or pow can occur; omit their sub-body charges,
  # but the own-body maximum still covers alternatives.
  rowsbound=plus(f.cost('rows',D),*(rowcost(r)for r in rows)) if rows else ZERO
  return f.cost('prime',max(D,bits(max(tree.get('g',0),0))),rows=rowsbound,pow=pw(n) if rows else ZERO)
 B=bits(max(q['n'],6))
 return plus((1,0),f.cost('check',2*B+3,prime=node(q['n'],e['proof'])))

def eisen(p,data):
 f=Formula(p);q,e=data['question'],data['evidence'];a=q['coefficients'];L=len(a);s=e['shift'];p0=e['prime']
 if q['claim']!='eisenstein' or L<2 or a[-1]!=1 or p0 not in (2,3,5,7) or s not in (0,1):raise ValueError('shape / mode')
 B=bits(max(6,*(abs(v)for v in a)))
 # Horner shift x+1: coefficient norm <= 2^L * max original absolute coeff.
 D=B+(L+2 if s else 1)+3
 z={}
 for n in ('f_bridge','q_order_eq','size','cmp','mixed'):
  z[n]=f.cost(n,D)
 z['q_nat_eq']=f.cost('q_nat_eq',D,q_order_eq=z['q_order_eq'])
 z['q_isnat']=f.cost('q_isnat',D,q_nat_eq=z['q_nat_eq'])
 z['q_isint']=f.cost('q_isint',D,q_isnat=z['q_isnat'])
 def cost(n,**extra):return f.cost(n,D,**{**z,**extra})
 z['f_cons']=cost('f_cons')
 z['f_valid']=times(L+1,cost('f_valid'))
 z['f_top']=times(L,cost('f_top'))
 z['f_monic']=cost('f_monic')
 z['f_prime']=cost('f_prime')
 # Only p*p or, in shift, polynomial products with coefficients 0/1 in first factor.
 z['q_rem']=times(D+1,cost('q_rem'))
 z['f_remint']=cost('f_remint')
 z['f_eisenlower']=times(L,cost('f_eisenlower'))
 z['nmul']=cost('nmul',ladder=times(D+1,cost('ladder')))
 if s:
  z['mulmix']=cost('mulmix')
  z['mul']=cost('mul')
  z['f_scale']=times(L+1,cost('f_scale'))
  z['add']=cost('add')
  z['f_add']=times(L+2,cost('f_add'))
  # first factor always x+1 (two coefficients), so at most 3 f_mul bodies.
  z['f_mul']=times(3,cost('f_mul'))
  z['f_shift']=times(L+1,cost('f_shift'))
 z['f_eisen']=cost('f_eisen')
 z['f_claim']=cost('f_claim')
 return plus((1,0),cost('main'))
