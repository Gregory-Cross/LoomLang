"""Generate finite paid proof of typed check entry, conditional on prime helper Computes."""
import pathlib,sys,json
s=pathlib.Path(__file__).with_name('resolve.py').read_text();exec(s[:s.index("print('import")])
def N(x):return ('nat',x)
def T(*xs):return ('tuple',list(xs))
def C(n,j,p):return ('case',n,j,p)
def V(x):return ('var',x)
empty=T()
def show(v):
 if v[0]=='nat':return '(.nat '+str(v[1])+')'
 if v[0]=='tuple':return '(.tuple ['+', '.join(map(show,v[1]))+'])'
 if v[0]=='case':return f'(.case {choice(v[1])} {v[2]} {show(v[3])})'
 assert v[0]=='var';return v[1]
def decode(k):
 v=x['pool'][k]
 if type(v)==int:return N(v)
 if v[0]=='tuple':return T(*(decode(y) for y in v[1]))
 return C(v[1],v[3],decode(v[4]))
print('import PrimeBridge\nnamespace LoomE3.ShelfPrime\nset_option maxRecDepth 20000\nset_option maxHeartbeats 2000000')
for j in [1,0]:
 print('theorem checkFromPrime'+str(j)+' (n : Nat) (c : Value) (p : Pair) (hn : 0<n)\n    (hp : Computes program [.nat n,c] primeBody (.case truth '+str(j)+' .empty) p) :\n    ∃ cost, Computes program [question n c] checkBody '+show(C('prime',0,empty) if j==1 else C('truth',0,empty))+' cost := by')
 def walk(o,env,vs):
  a=D['check']['sites'][o];tag=a[0]
  def e(s):return walk(s,env,vs)
  if tag=='local':v=vs[env.index(a[1])];pr='computes_loc rfl'
  elif tag=='literal':v=decode(a[1]);pr='computes_lit'
  elif tag=='length':
   vv,h=e(a[1]);v=N(len(vv[1]));pr=f'computes_len {h}'
  elif tag=='get':
   vv,h=e(a[1]);ii,k=e(a[2]);v=vv[1][ii[1]];pr=f'computes_get {h} {k}'
  elif tag=='prim':
   assert a[1]=='compare'
   u,h=e(a[2][0]);v,k=e(a[2][1]);assert u[0]==v[0]=='nat'
   if u[1]=='n':assert v[1]==0;z=2
   else:z=0 if u[1]<v[1] else 1 if u[1]==v[1] else 2
   lhs,rhs=u[1],v[1]
   v=C('order',z,empty)
   name='h_'+o
   ast=expr('check',o,env,[])
   print(f'  have {name} : Computes program [{", ".join(map(show,vs))}] {ast} (orderOf {lhs} {rhs}) _ := computes_compare {h} {k}')
   tactic='rfl' if lhs!='n' else 'by simp [orderOf,order,Value.empty, show n ≠ 0 by omega]'
   print(f'  rw [show orderOf {lhs} {rhs} = {show(v)} from {tactic}] at {name}')
   return v,name
  elif tag=='let':
   u,h=e(a[1]);v,k=walk(a[2],['check.'+o]+env,[u]+vs);pr=f'computes_let {h} {k}'
  elif tag=='case_of':
   u,h=e(a[1]);assert u[0]=='case';num=u[2];t=dict(a[3])[num]
   v,k=walk(t,['check.'+o+'.b'+str(num)]+env,[u[3]]+vs)
   pr=f'computes_caseOf {h} (by rfl) {k}'
  elif tag=='call':
   assert a[1]=='prime';args=[e(s) for s in a[2]]
   v=C('truth',j,empty);pr=f'computes_call (obtains_two {args[0][1]} {args[1][1]}) rfl rfl hp'
  else:raise ValueError(a)
  name='h_'+o
  ast=expr('check',o,env,[])
  print(f'  have {name} : Computes program [{", ".join(map(show,vs))}] {ast} {show(v)} _ := {pr}')
  return v,name
 v,h=walk('s0',['check.input'],[T(N('n'),C('claim',0,V('c')))])
 print('  exact ⟨_, '+h+'⟩')
 print('#print axioms checkFromPrime'+str(j))
print('end LoomE3.ShelfPrime')
