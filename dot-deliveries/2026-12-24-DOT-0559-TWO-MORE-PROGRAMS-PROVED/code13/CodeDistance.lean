import CodeEntry
import CodeClosure
namespace LoomE3.ShelfCode
open Invert CodeMath

theorem code13_exactPairDistance {v:Value} {σ:Schedule} {grant:Pair} {o:Outcome}
    (h:Runs program σ v grant o) (hr:o.result=.returned yes) :
    ∃ n G d wit lower, v=.tuple [.nat n,encMat G,.nat d,.nat 0,wit,lower] ∧
      0<d ∧ (∀ r∈G,Good n r) ∧
      (∃ a b,rowSpan n G a ∧ rowSpan n G b ∧ a≠b ∧ weight (wordXor a b)=d) ∧
      (∀ a b,rowSpan n G a→rowSpan n G b→a≠b→d≤weight (wordXor a b)) := by
  obtain ⟨n,G,d,wit,lower,hv,hd,hG,hw,hl⟩ := code13_sound h hr
  exact ⟨n,G,d,wit,lower,hv,hd,hG,minPairFromWeight hG hw hd hl⟩

#print axioms code13_exactPairDistance
end LoomE3.ShelfCode
