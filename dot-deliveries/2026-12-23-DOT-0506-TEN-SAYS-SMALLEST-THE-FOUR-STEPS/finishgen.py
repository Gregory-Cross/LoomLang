"""Generate universal positive-mode finish path proof, using helper theorems."""
from pathlib import Path
# use definitions only (first emitted imports mark boundary)
exec(Path(__file__).with_name('entrygen.py').read_text().split("print('import LoomE3.Programs.Loop")[0])
V1=V
def V(v):
 if isinstance(v,tuple) and v and v[0]=='raw':return v[1]
 return V1(v)
class FG(PG):
 def expr(self,k,scope,vs):
  tag,*a=defs[self.n]['sites'][k]
  if tag=='call' and a[0]=='pair':
   triples=[self.expr(f,scope,vs) for f in a[1]];argv=[x[0] for x in triples];p,t=self.obtains(triples)
   x,y,pv,qv,m=argv
   assert str(m)=='0'
   v=('raw',f'(if ({x})=({pv}) ∧ ({y})=({qv}) then .case ⟨"pell",3⟩ 0 .empty else .case truth 0 .empty)')
   self.seq+=1;h='hhpair'+str(self.seq);c='price'+str(self.seq)
   self.emit(f'obtain ⟨{c},{h}⟩ := pairPositive ({x}) ({y}) ({pv}) ({qv})')
   price=plus(p,'callQuote.price',c)
   self.seq+=1;hh='hh'+str(self.seq)
   self.emit(f'have {hh} : Computes shelf {L(map(V,vs))} {E(self.n,k,scope)} {V(v)} {price} := computes_call ({t}) rfl rfl {h}')
   return v,price,hh
  return super().expr(k,scope,vs)
print('import Ladder\nopen LoomE3 Shelf10 Proof506\nset_option maxRecDepth 100000\nset_option maxHeartbeats 10000000\nnamespace Finish506')
print('def answer (p q odd : Nat) : Nat × Nat := if odd=0 then (p,q) else (p*p+p*p+1,p*q+p*q)')
print('def result (x y p q odd : Nat) : Value := if (x,y)=answer p q odd then .case ⟨"pell",3⟩ 0 .empty else .case truth 0 .empty')
print('theorem finishPositive (x y p q odd : Nat) (hodd : odd≤1) : ∃ price, Computes shelf [.nat x,.nat y,.nat p,.nat q,.nat odd,.nat 0] (root finishDef) (result x y p q odd) price := by\n  by_cases hz : odd=0\n  ·')
for tags,header,oddproof in [([0,0,1,1],'','if_pos hz'),([0,0,1,2],'  ·','if_neg hz')]:
 if header:print(header)
 g=FG('finish',tags)
 v,p,h=run(g,['x','y','p','q','odd','0'])
 print(f'    exact ⟨_,by simpa only [root,finishDef,Value.empty,result,answer,{oddproof},Prod.mk.injEq] using {h}⟩')
print('#print axioms finishPositive\nend Finish506')
