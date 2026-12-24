"""Compact exact proof generator for rejecting loop paths, based on the sealed AST.
Each site is named once. Shared prefixes are proved once per symbolic branch tree.
Uses the sealed 0506 generator's proof combinators, no unbound source.
"""
import sys,json,pathlib
root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);src=pathlib.Path(sys.argv[3]);out.mkdir(exist_ok=True,parents=True)
# Load only pure generator definitions, not prior output-printing code.
sys.argv=[sys.argv[0],str(root)]
__file__=str(src/'entrygen.py')
exec((src/'entrygen.py').read_text().split("print('import LoomE3.Programs.Loop")[0])
Eorig=E
# Named expression nodes, in dependency order. The exact resolved tree is recovered by unfolding.
node_defs={}
def E(n,k,scope):
 name='at_'+n+'_'+k
 if name not in node_defs:
  node_defs[name]=Eorig(n,k,scope)
 return name
E('loop',defs['loop']['root'],['loop.'+p for p in defs['loop']['parameters']])
# dict insert actually postorder because Eorig recursively builds children before assignment
header='import Entry\nopen LoomE3 Shelf10 Proof506 Entry506\nnamespace RejectSites511\nset_option maxRecDepth 100000\n'
(out/'RejectSites.lean').write_text(header+'\n'.join(f'@[reducible] def {n} : Expr := {e}' for n,e in node_defs.items())+'\nend RejectSites511\n')
class RG(PG):
 def expr(self,k,scope,vs):
  tag,*a=defs[self.n]['sites'][k]
  if tag=='get' and k=='s1':
   x,p,h=self.expr(a[0],scope,vs);i,r,j=self.expr(a[1],scope,vs)
   v=('M','Z','A');price=plus(p,r,'Quote.price (.known .getInside (2 + bits i) 0)')
   self.seq+=1;hh='hh'+str(self.seq);self.emit(f'have {hh} : Computes shelf {L(map(V,vs))} {E(self.n,k,scope)} {V(v)} {price} := computes_get_inside {h} {j} hrow')
   return v,price,hh
  return super().expr(k,scope,vs)
 def topcmp(self,k,scope,vs):
  tag,*a=defs[self.n]['sites'][k];assert tag=='prim' and a[0]=='compare'
  x,p,h=self.expr(a[1][0],scope,vs);y,r,j=self.expr(a[1][1],scope,vs);price=plus(p,r,f'(compareQuote ({x}) ({y})).price')
  self.seq+=1;hh='cmp'+str(self.seq)
  self.emit(f'have {hh} : Computes shelf {L(map(V,vs))} {E(self.n,k,scope)} (orderOf ({x}) ({y})) {price} := computes_compare {h} {j}')
  return x,y,price,hh
 def walk(self,k,scope,vs,prefix,mcase):
  n=self.n;tag,*a=defs[n]['sites'][k];pad=self.pad
  if tag=='let':
   x,p,h=self.expr(a[0],scope,vs);newscope=[n+'.'+k]+scope;nv=[x]+vs
   self.seq+=1;ph='prefix'+str(self.seq)
   self.emit(f'have {ph} := {prefix}.trans (passes_let (s:=⟨"loop","{k}"⟩) (b:={E(n,a[1],newscope)}) {h})')
   return self.walk(a[1],newscope,nv,ph,mcase)
  if tag=='case':
   assert a[:2]==['truth',0]
   self.emit(f'exact ⟨_,{prefix}.computes (computes_cas (s:=⟨"loop","{k}"⟩) (c:=truth) (j:=0) (computes_lit (s:=⟨"loop","{a[2]}"⟩) (v:=Value.empty)))⟩');return
  if tag=='call':
   assert a[0]in ('loop','finish')
   self.emit('exfalso; omega');return
  assert tag=='case_of',(k,tag)
  x,y,p,h=self.topcmp(a[0],scope,vs)
  # early shape and kind checks are known exactly. M comparison is fixed per module.
  fixed=1 if k in ('s4','s26','s33','s40') else mcase if k=='s47' else None
  arms=L(f'({t},{E(n,b,[f"{n}.{k}.b{i}"]+scope)})' for i,(t,b) in enumerate(a[2]))
  def branch(t,subpad):
   self.pad=subpad;i,b=next((i,b) for i,(u,b) in enumerate(a[2]) if t==u)
   newsc=[f'{n}.{k}.b{i}']+scope;nv=[()]+vs
   self.seq+=1;hh='tag'+str(self.seq);st=f'⟨"loop","{k}"⟩'
   cond={0:f'{x} < {y}',1:f'{x} = {y}',2:f'{y} < {x}'}[t]
   self.emit(f'have flag{self.seq} : {cond} := by omega')
   simp={0:f'if_pos flag{self.seq}',1:f'if_neg (show ¬ ({x} < {y}) from by omega), if_pos flag{self.seq}',2:f'if_neg (show ¬ ({x} < {y}) from by omega), if_neg (show ¬ ({x} = {y}) from by omega)'}[t]
   self.emit(f'have {hh} : Computes shelf {L(map(V,vs))} {E(n,a[0],scope)} (.case order {t} .empty) {p} := by simpa only [orderOf, if_true, if_false, {simp}] using {h}')
   self.seq+=1;ph='prefix'+str(self.seq)
   self.emit(f'have {ph} := {prefix}.trans (passes_caseOf (s:={st}) (c:=order) (arms:={arms}) (els:=none) {hh} (env\':={L(map(V,nv))}) (e\':={E(n,b,newsc)}) rfl)')
   self.walk(b,newsc,nv,ph,mcase)
  if fixed is not None:branch(fixed,pad)
  else:
   self.emit(f'by_cases lt_{k} : {x} < {y}')
   self.emit('·');branch(0,pad+'  ')
   self.pad=pad;self.emit(f'· by_cases eq_{k} : {x} = {y}')
   self.pad=pad+'  ';self.emit('·');branch(1,pad+'    ')
   self.pad=pad+'  ';self.emit('·');branch(2,pad+'    ')
  self.pad=pad
params='(d a0 x y i mp dp ap p2 p1 q2 q1 odd M Z A : Nat) (rs : List Value)'
env='[.nat d,.nat a0,.tuple rs,.nat rs.length,.nat i,.nat mp,.nat dp,.nat ap,.nat p2,.nat p1,.nat q2,.nat q1,.nat odd,.nat 0,.nat x,.nat y]'
bad='¬ (M≤a0 ∧ 0<Z ∧ 0<A ∧ M+mp=ap*dp ∧ d=M*M+dp*Z ∧ A*Z≤a0+M ∧ a0+M<(A+1)*Z ∧ (i+1<rs.length → 1<Z) ∧ (i+1=rs.length → M=a0 ∧ Z=1 ∧ A=a0+a0))'
args=['d','a0',('rawtuple','rs'),'rs.length','i','mp','dp','ap','p2','p1','q2','q1','odd','0','x','y'];scope=['loop.'+x for x in defs['loop']['parameters']]
for m,cond in [(0,'M<a0'),(1,'M=a0'),(2,'a0<M')]:
 g=RG('loop',[1],pad='  ')
 # The early nested eqtag compare uses exactly one fixed tag; all later top comparisons use topcmp.
 g.emit(f'have hstart : Passes shelf {env} (root loopDef) {env} at_loop_s0 ⟨0,0⟩ := fun k b t=>⟨t,.refl _⟩')
 g.walk('s0',scope,args,'hstart',m)
 hdr='import RejectSites\nopen LoomE3 Shelf10 Proof506 Entry506 RejectSites511\nset_option maxRecDepth 100000\nset_option maxHeartbeats 16000000\nnamespace Reject511\n'
 statement=f'theorem reject{m} {params} (hrow : rs[i]?=some (.tuple [.nat M,.nat Z,.nat A])) (hi : i<rs.length) (hm : {cond}) (bad : {bad}) : ∃ price, Computes shelf {env} (root loopDef) (.case truth 0 .empty) price := by\n'
 body='\n'.join(g.lines)
 (out/f'Reject{m}.lean').write_text(hdr+statement+body+f'\n#print axioms reject{m}\nend Reject511\n')
 print(m,len(g.lines),len(body))
