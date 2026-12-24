import Shelf.Poly.Enum
import Shelf.Poly.FactorIff
namespace LoomE3.Poly12
open Generated
set_option linter.unusedSimpArgs false
set_option maxHeartbeats 4000000

def degreesN (p : Nat) (f : List Nat) (n k : Nat) : Bool :=
  if 2*k≤n then enumN p f k [] && degreesN p f n (k+1) else true
termination_by n+1-k
decreasing_by omega

theorem degreesVal (p : Nat) (hp : 0<p) (f : List Nat) (hf : PolyMath.Reduced p f)
    (n k : Nat) (hk : 0<k) :
    program.value 39 [nl f,.nat p,.nat n,.nat k] = some (natBool (degreesN p f n k)) := by
  rw [f_irdegrees_value,body_f_irdegrees];read
  simp only [add_nat,cmp_nat]
  rw [degreesN]
  by_cases h:2*k≤n
  · have he := enumVal p hp f hf k [] (by simpa using hk)
    change program.value 37 [nl f,.nat p,.nat k,.nat 0,.tuple []] = _ at he
    have ih := degreesVal p hp f hf n (k+1) (by omega)
    simp only [he,ih,Option.bind_some,natBool,h,ite_true]
    cases h' : enumN p f k [] <;> simp [h',cmp_nat]
    all_goals by_cases hlt:k+k<n <;> by_cases he:k+k=n <;> try omega <;> simp [hlt,he]
  · have hn:¬k+k<n := by omega
    have he:k+k≠n := by omega
    simp [h,hn,he,natBool]
termination_by n+1-k
decreasing_by omega

theorem degrees_iff (p : Nat) (f : List Nat) (n k : Nat) :
    degreesN p f n k=true ↔ ∀ j, k≤j → 2*j≤n → enumN p f j []=true := by
  rw [degreesN]
  by_cases h:2*k≤n
  · simp only [h,ite_true,Bool.and_eq_true,degrees_iff p f n (k+1)]
    constructor
    · rintro ⟨ha,hb⟩ j hj hn
      by_cases he:j=k
      · subst j; exact ha
      · exact hb j (by omega) hn
    · intro h'
      exact ⟨h' k (Nat.le_refl _) h,fun j hj hn=>h' j (by omega) hn⟩
  · simp [h]
    intro j hj hn; omega
termination_by n+1-k
decreasing_by omega

/-- The actual typed degree checker accepting forbids any monic residue divisor in the
enumerated half-degree range. Establishing that all factorization witnesses reduce to
such monic divisors over a field belongs to the mathematical final theorem. -/
theorem noSmallMonicDivisor (p : Nat) (hp : 0<p) (f : List Nat) (hf : PolyMath.Reduced p f)
    (n : Nat) (h : program.value 39 [nl f,.nat p,.nat n,.nat 1] = some (.nat 1)) :
    ∀ d : List Nat, 0<d.length → 2*d.length≤n → PolyMath.Reduced p d →
      ¬ PolyMath.Factor p f (d++[1]) := by
  rw [degreesVal p hp f hf n 1 (by decide)] at h
  have he : degreesN p f n 1 = true := by cases hz:degreesN p f n 1 <;> simp [hz,natBool] at h ⊢
  intro d hd hlen hr hF
  have henum := (degrees_iff p f n 1).1 he d.length (by omega) hlen
  have hc : Completion p d.length [] d := by simpa using completion_append p d [] hr
  have hn := (enum_iff p f d.length []).1 henum d hc
  apply hn
  have hz := PolyMath.horner_factor_converse hp d f (by intro h; simp [h] at hd) hf hF
  rw [sameRem]
  exact hz

#print axioms degreesVal
#print axioms noSmallMonicDivisor
end LoomE3.Poly12
