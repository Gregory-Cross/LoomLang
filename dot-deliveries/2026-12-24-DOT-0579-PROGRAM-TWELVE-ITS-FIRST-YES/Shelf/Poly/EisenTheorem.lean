import Shelf.Poly.RawEisen
import Shelf.Poly.Shift
namespace LoomE3.Poly12.IntList
open Generated LoomE3.Poly12

theorem certIrreducible {as : List Int} {p s : Nat} (h : EisenCertGood as p s) :
    MathGauss.IrreducibleQ as := by
  obtain ⟨hn,hm,hp,hs,hd,hc⟩ := h
  exact MathGauss.eisen_shift_irreducible as p s hm hn hp hs hd hc

/-- Actual return, arbitrary Value, schedule and allowance, exact submitted input and certificate. -/
theorem ordinaryEisenYes {x : Value} {σ : Schedule} {k : Pair} {o : Outcome}
    (h : Runs program σ x k o) (hr : o.result=.returned (ans 1)) :
    ∃ as : List Int, ∃ p s : Nat,
    x=eisenInput as p s ∧ EisenCertGood as p s ∧ MathGauss.IrreducibleQ as := by
  obtain ⟨as,p,s,hx,hg⟩ := runEisenExtract h hr
  exact ⟨as,p,s,hx,hg,certIrreducible hg⟩

/-- Exactly the accepted certificate inputs have a unique uncut price. Returns includes
both sufficient grants (ordinary answer, exact total and balance) and insufficient
grants (cut with a deficient axis). -/
theorem ordinaryEisenPrice (x : Value) :
    (∃ as p s, x=eisenInput as p s ∧ EisenCertGood as p s) ↔
    ∃ price, Returns program x (ans 1) price ∧
      ∀ q, Returns program x (ans 1) q → q=price := by
  rw [exactEisenPrice]
  constructor
  · rintro ⟨price,h⟩
    exact ⟨price,h,fun q hq => (Returns.unique hq h).2⟩
  · rintro ⟨price,h,_⟩; exact ⟨price,h⟩

#print axioms ordinaryEisenYes
#print axioms certIrreducible
#print axioms ordinaryEisenPrice
end LoomE3.Poly12.IntList
