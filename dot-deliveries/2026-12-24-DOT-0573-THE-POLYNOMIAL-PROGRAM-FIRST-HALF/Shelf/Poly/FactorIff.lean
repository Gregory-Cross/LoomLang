import Shelf.Poly.ActualFactor
import Shelf.Poly.PolyConverse
namespace LoomE3.Poly12
theorem actualZeroIff (p : Nat) (hp : 0<p) (d f : List Nat) (hd : d≠[]) (hf : PolyMath.Reduced p f) :
    (Generated.program.value 36 [nl f,nl d,.nat p,.nat d.length] =
      some (nl (List.replicate d.length 0))) ↔ PolyMath.Factor p f (d++[1]) := by
  constructor
  · exact actualZeroFactor p hp d f hd hf
  · intro h
    rw [actualRem p hp d f hd hf]
    have hz := PolyMath.horner_factor_converse hp d f hd hf h
    have hl := PolyMath.rem_length p d f
    have eqZero (a : List Nat) (h : ∀ x ∈ a,x=0) : a=List.replicate a.length 0 := by
      induction a with
      | nil => rfl
      | cons a as ih =>
        have ha := h a (by simp)
        have ht : ∀ x ∈ as,x=0 := fun x hx=>h x (by simp [hx])
        rw [ha,List.length_cons,List.replicate_succ,ih ht]
        simp only [List.length_replicate]
    rw [eqZero _ hz,hl]

#print axioms actualZeroIff
end LoomE3.Poly12
