"""Generate metered Passes one-turn/last-turn proofs for original loop body."""
from pathlib import Path
exec(Path(__file__).with_name('entrygen.py').read_text().split("print('import LoomE3.Programs.Loop")[0])
class TG(PG):
 def expr(self,k,scope,vs):
  tag,*a=defs[self.n]['sites'][k]
  if tag=='get' and k=='s1':
   x,p,h=self.expr(a[0],scope,vs);i,r,j=self.expr(a[1],scope,vs)
   assert x==('rawtuple','rs') and i=='i'
   v=('M','Z','A');price=plus(p,r,'Quote.price (.known .getInside (2 + bits i) 0)')
   self.seq+=1;hh='hh'+str(self.seq);self.emit(f'have {hh} : Computes shelf {L(map(V,vs))} {E(self.n,k,scope)} {V(v)} {price} := computes_get_inside {h} {j} hrow')
   return v,price,hh
  return super().expr(k,scope,vs)
print('import Entry\nopen LoomE3 Shelf10 Proof506 Entry506\nset_option maxRecDepth 100000\nset_option maxHeartbeats 16000000\nnamespace Turn506')
params='(d a0 x y i mp dp ap p2 p1 q2 q1 odd M Z A : Nat) (rs : List Value)'
env='[.nat d,.nat a0,.tuple rs,.nat rs.length,.nat i,.nat mp,.nat dp,.nat ap,.nat p2,.nat p1,.nat q2,.nat q1,.nat odd,.nat 0,.nat x,.nat y]'
common='(hrow : rs[i]? = some (.tuple [.nat M,.nat Z,.nat A])) (hZ : 0<Z) (hA : 0<A) (hM : M≤a0) (hstep : M+mp=ap*dp) (hnorm : d=M*M+dp*Z) (hlow : A*Z≤a0+M) (hhigh : a0+M<(A+1)*Z)'
nextenv='[.nat d,.nat a0,.tuple rs,.nat rs.length,.nat (i+1),.nat M,.nat Z,.nat A,.nat p1,.nat (ap*p1+p2),.nat q1,.nat (ap*q1+q2),.nat (1-odd),.nat 0,.nat x,.nat y]'
args=['d','a0',('rawtuple','rs'),'rs.length','i','mp','dp','ap','p2','p1','q2','q1','odd','0','x','y']
scope=['loop.'+x for x in defs['loop']['parameters']]
print(f'theorem interior {params} {common} (hi : i+1<rs.length) (hinterior : 1<Z) : ∃ price, Passes shelf {env} (root loopDef) {nextenv} (root loopDef) price := by')
print('  by_cases hm : M<a0\n  · by_cases hl : A*Z<a0+M\n    ·')
for J,K,head,pad in [(0,0,'','      '),(0,1,'    ·','      '),(1,0,'  · by_cases hl : A*Z<a0+M\n    ·','      '),(1,1,'    ·','      ')]:
 if head:print(head)
 g=TG('loop',[1,1,1,1,1,J,2,2,1,1,K,0,0,2],pad=pad)
 v,p,h=g.passage(defs['loop']['root'],scope,args,'loop','loopDef');print('\n'.join(g.lines));print(f'{pad}exact ⟨_,{h}⟩')
print('#print axioms interior')
print(f'theorem lastTransfer {params} {common} (hi : i+1=rs.length) (hfinalM : M=a0) (hfinalZ : Z=1) (hfinalA : A=a0+a0) : ∃ price, Passes shelf {env} (root loopDef) [.nat x,.nat y,.nat (ap*p1+p2),.nat (ap*q1+q2),.nat (1-odd),.nat 0] (root finishDef) price := by')
print('  have hlowEq : A*Z=a0+M := by rw [hfinalZ,Nat.mul_one,hfinalM,hfinalA]')
g=TG('loop',[1,1,1,1,1,1,2,2,1,1,1,0,1,1,1,1],pad='  ')
v,p,h=g.passage(defs['loop']['root'],scope,args,'finish','finishDef');print('\n'.join(g.lines));print(f'  exact ⟨_,{h}⟩')
print('#print axioms lastTransfer\nend Turn506')
