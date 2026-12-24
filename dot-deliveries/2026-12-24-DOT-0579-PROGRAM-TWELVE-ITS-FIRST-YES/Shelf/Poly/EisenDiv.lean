import Shelf.Poly.EisenClaim
namespace LoomE3.Poly12.IntList
open Generated LoomE3.Poly12
set_option linter.unusedSimpArgs false

theorem residueZero (a : Int) (p : Nat) (hp : 0<p) : intRes a p = 0 ↔ (Int.ofNat p) ∣ a := by
  have h : 0 ≤ a % Int.ofNat p := Int.emod_nonneg _ (by exact Int.ofNat_ne_zero.2 (Nat.ne_of_gt hp))
  unfold intRes
  rw [Int.toNat_eq_zero]
  constructor
  · intro he
    have hz : a % Int.ofNat p = 0 := by omega
    exact Int.dvd_of_emod_eq_zero hz
  · intro hd
    have hz : a % Int.ofNat p = 0 := Int.emod_eq_zero_of_dvd hd
    omega

theorem lowerOK_iff (p : Nat) (hp : 0<p) (as : List Int) :
  lowerOK p as = true ↔ ∀ i, i+1<as.length → (Int.ofNat p) ∣ coeffZ as i := by
  induction as with
  | nil => simp [lowerOK]
  | cons a as ih =>
    cases as with
    | nil => simp [lowerOK]
    | cons b bs =>
      simp only [lowerOK,Bool.and_eq_true,beq_iff_eq,residueZero a p hp,ih]
      constructor
      · rintro ⟨ha,ht⟩ i hi
        cases i with
        | zero => exact ha
        | succ i => exact ht i (by simpa using hi)
      · intro h
        exact ⟨h 0 (by simp),fun i hi => h (i+1) (by simpa using hi)⟩

theorem headCoeff (as : List Int) : as.headD 0=coeffZ as 0 := by cases as <;> rfl

theorem eisOK_iff (as : List Int) (p s : Nat) :
    eisOK as p s=true ↔
      (p=2∨p=3∨p=5∨p=7) ∧ (s=0∨s=1) ∧
      (∀ i, i+1<(shifted as s).length → Int.ofNat p ∣ coeffZ (shifted as s) i) ∧
      ¬ Int.ofNat (p*p) ∣ coeffZ (shifted as s) 0 := by
  unfold eisOK
  by_cases hp:p=2∨p=3∨p=5∨p=7
  · have hpos:0<p := by omega
    rw [headCoeff]
    simp [hp,Bool.and_eq_true,lowerOK_iff p hpos,residueZero _ _ (Nat.mul_pos hpos hpos),and_assoc]
  · simp [hp]

#print axioms residueZero
#print axioms lowerOK_iff
#print axioms eisOK_iff
end LoomE3.Poly12.IntList
