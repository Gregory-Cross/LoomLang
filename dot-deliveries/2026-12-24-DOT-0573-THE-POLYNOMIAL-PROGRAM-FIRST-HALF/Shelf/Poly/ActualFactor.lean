import Shelf.Poly.ModList
import Shelf.Poly.PolyMath
namespace LoomE3.Poly12

theorem sameStep (p t c : Nat) (r d : List Nat) :
    stepN p t c r d = PolyMath.stepN p t c r d := by
  induction d generalizing r c with
  | nil => cases r <;> rfl
  | cons b ds ih => cases r <;> simp [stepN,PolyMath.stepN,ih]

theorem sameRem (p : Nat) (d f : List Nat) :
    remN p d f = PolyMath.remN p d f := by
  induction f with
  | nil => rfl
  | cons c cs ih => simp [remN,PolyMath.remN,ih,sameStep]

theorem actualRem (p : Nat) (hp : 0<p) (d f : List Nat) (hd : d≠[]) (hf : PolyMath.Reduced p f) :
    Generated.program.value 36 [nl f,nl d,.nat p,.nat d.length] =
    some (nl (PolyMath.remN p d f)) := by rw [← sameRem]; exact remVal p hp d f hd hf

theorem nl_inj {a b : List Nat} (h : nl a = nl b) : a=b := by
  induction a generalizing b with
  | nil => cases b <;> simp_all [nl,Value.empty]
  | cons c cs ih =>
    cases b with
    | nil => simp [nl,Value.empty] at h
    | cons b bs =>
      have hh : c=b ∧ nl cs=nl bs := by simpa [nl] using h
      rw [hh.1,ih hh.2]

/-- If the actual source remainder returns the encoded zero vector, the submitted monic
divisor divides modulo p, coefficientwise, not merely at the p possible field points. -/
theorem actualZeroFactor (p : Nat) (hp : 0<p) (d f : List Nat) (hd : d≠[]) (hf : PolyMath.Reduced p f)
    (h : Generated.program.value 36 [nl f,nl d,.nat p,.nat d.length] =
      some (nl (List.replicate d.length 0))) : PolyMath.Factor p f (d++[1]) := by
  have hv := actualRem p hp d f hd hf
  rw [h] at hv
  have hr := nl_inj (Option.some.inj hv)
  apply PolyMath.horner_factor hp d f hd hf
  rw [← hr]
  intro x hx
  simpa using (List.mem_replicate.mp hx).2

theorem actualZeroTestFactor (p : Nat) (hp : 0<p) (d f : List Nat) (hd : d≠[]) (hf : PolyMath.Reduced p f)
    (v : Value) (hv : Generated.program.value 36 [nl f,nl d,.nat p,.nat d.length] = some v)
    (hz : Generated.program.value 31 [v] = some (.nat 0)) : PolyMath.Factor p f (d++[1]) := by
  have z := actualRem p hp d f hd hf
  rw [hv] at z
  obtain rfl := Option.some.inj z
  rw [nzNat] at hz
  apply PolyMath.horner_factor hp d f hd hf
  rw [← sameRem] at hz ⊢
  split at hz
  · rename_i h; simpa using h
  · cases hz

#print axioms actualZeroTestFactor
#print axioms sameStep
#print axioms sameRem
#print axioms actualRem
#print axioms actualZeroFactor
end LoomE3.Poly12
