import ColourTheorem631
import Price631
namespace LoomE4.Colour631
open PackedColour ColourPrice631
set_option maxRecDepth 100000
set_option maxHeartbeats 40000000
theorem priced_exists (x:Value):
 ∃ p, Priced program (.enter x) (.nat (mainCode x)) p := by
 apply gives_to_priced
 apply Gives.enter
 exact value_iff.mp (main_value x)
theorem priced_iff_returns (x:Value)(p:Pair):Priced program (.enter x) (.nat (mainCode x)) p ↔ Returns program x (.nat (mainCode x)) p := by
 constructor
 · exact priced_returns
 · intro hr
   obtain ⟨q,hq⟩:=priced_exists x
   have h: q=p := (Returns.unique (priced_returns hq) hr).2
   subst p;exact hq
theorem exact_ordinary_price (x:Value)(p:Pair)(h:Priced program (.enter x) (.nat (mainCode x)) p)
 {k o}(hr:Runs program none x k o)(hv:o.result=.returned (.nat (mainCode x))) :
 total o.trace=p := by
 have hf:o.result.finished=true:=by rw [hv];rfl
 have hb:=behaves_of_finished hr hf
 rw [hv] at hb
 exact (Returns.unique hb (priced_returns h)).2
theorem work_short (x:Value)(p:Pair)(h:Priced program (.enter x) (.nat (mainCode x)) p)
 {o}(hr:Runs program none x ⟨p.W-1,p.C⟩ o):
 ∃ r,o.result=.cut r ∧ r.axis=.work :=
 (priced_returns h).one_work_less hr
theorem construction_short (x:Value)(p:Pair)(h:Priced program (.enter x) (.nat (mainCode x)) p)
 (hp:0<p.C) {o}(hr:Runs program none x ⟨p.W,p.C-1⟩ o):
 ∃ r,o.result=.cut r ∧ r.axis=.construction :=
 (priced_returns h).one_construction_less hp hr
#print axioms priced_exists
#print axioms priced_iff_returns
#print axioms exact_ordinary_price
#print axioms work_short
#print axioms construction_short
end LoomE4.Colour631
