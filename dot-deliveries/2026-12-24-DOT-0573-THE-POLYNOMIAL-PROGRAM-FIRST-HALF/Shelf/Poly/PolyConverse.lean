import Shelf.Poly.PolyMath
namespace PolyMath
theorem congruent_mul {p : Nat} {a b : List Nat} (h : Congruent p a b) (d : List Nat) :
    Congruent p (mul a d) (mul b d) := by
  induction a generalizing b with
  | nil =>
    induction b with
    | nil => exact congruent_refl _ _
    | cons b bs ih =>
      have hb : b%p=0 := (h 0).symm
      have ht : Congruent p [] bs := fun i => h (i+1)
      intro i
      rw [coeff_mul_cons,Nat.add_mod,Nat.mul_mod b (coeff d i),hb]
      have hz : coeff (0::mul bs d) i % p = 0 := by
        cases i with
        | zero => rfl
        | succ i => exact (ih ht i).symm
      simp [hz,coeff,mul]
  | cons a as ih =>
    cases b with
    | nil =>
      have ha : a%p=0 := h 0
      have ht : Congruent p as [] := fun i => h (i+1)
      intro i
      rw [coeff_mul_cons,Nat.add_mod,Nat.mul_mod a (coeff d i),ha]
      have hz : coeff (0::mul as d) i % p = 0 := by
        cases i with
        | zero => rfl
        | succ i => exact ih ht i
      simp [hz,coeff,mul]
    | cons b bs =>
      have hh : a%p=b%p := h 0
      have ht : Congruent p as bs := fun i => h (i+1)
      intro i
      rw [coeff_mul_cons,coeff_mul_cons]
      apply mod_add_congr
      · rw [Nat.mul_mod a (coeff d i),Nat.mul_mod b (coeff d i),hh]
      · cases i with
        | zero => rfl
        | succ i => exact ih ht i
end PolyMath
namespace PolyMath
theorem mod_cancel_left {p a b c : Nat} (hp : 0<p)
    (h : (c+a)%p=(c+b)%p) : a%p=b%p := by
  let t := p-c%p
  have ht : (c+t)%p=0 := by
    rw [Nat.add_mod c t]
    have hle : c%p ≤ p := Nat.le_of_lt (Nat.mod_lt _ hp)
    have hsum : c%p + t = p := Nat.add_sub_of_le hle
    have hm := (Nat.add_mod (c%p) t p).symm
    simp only [Nat.mod_mod] at hm
    rw [hm]
    rw [hsum]
    simp
  have h' := mod_add_congr h (show t%p=t%p from rfl)
  rw [show c+a+t=c+t+a by omega, show c+b+t=c+t+b by omega] at h'
  rw [Nat.add_mod (c+t) a,Nat.add_mod (c+t) b,ht] at h'
  simpa using h'

theorem high_zero {p : Nat} (d a : List Nat)
    (h : ∀ i, d.length ≤ i → coeff (mul a (d++[1])) i % p = 0) :
    Congruent p a [] := by
  induction a with
  | nil => exact congruent_refl _ _
  | cons a as ih =>
    have htail : ∀ i, d.length ≤ i → coeff (mul as (d++[1])) i % p=0 := by
      intro i hi
      have hh := h (i+1) (by omega)
      rw [coeff_mul_cons,coeff_ge_length (show (d++[1]).length ≤ i+1 by simp;omega)] at hh
      simpa [coeff] using hh
    have ht := ih htail
    have hh := h d.length (by omega)
    rw [coeff_mul_cons,coeff_append_one,Nat.mul_one] at hh
    have hz : coeff (0::mul as (d++[1])) d.length % p=0 := by
      cases hd : d.length with
      | zero => rfl
      | succ k => simpa [coeff,hd,mul] using congruent_mul ht (d++[1]) k
    have ha : a%p=0 := by
      rw [Nat.add_mod a _,hz,Nat.add_zero,Nat.mod_mod] at hh
      exact hh
    intro i
    cases i with
    | zero => exact ha
    | succ i => exact ht i

theorem high_injective {p : Nat} (hp : 0<p) (d a b : List Nat)
    (h : ∀ i, d.length ≤ i → coeff (mul a (d++[1])) i % p = coeff (mul b (d++[1])) i % p) :
    Congruent p a b := by
  induction a generalizing b with
  | nil => exact congruent_symm (high_zero d b (fun i hi => (h i hi).symm))
  | cons a as ih =>
    cases b with
    | nil => exact high_zero d (a::as) h
    | cons b bs =>
      have htail : ∀ i, d.length ≤ i → coeff (mul as (d++[1])) i % p= coeff (mul bs (d++[1])) i%p := by
        intro i hi
        have hh := h (i+1) (by omega)
        rw [coeff_mul_cons,coeff_mul_cons,coeff_ge_length (show (d++[1]).length ≤ i+1 by simp;omega)] at hh
        simpa [coeff] using hh
      have ht := ih bs htail
      have hh := h d.length (by omega)
      rw [coeff_mul_cons,coeff_mul_cons,coeff_append_one,Nat.mul_one,Nat.mul_one] at hh
      have hz : coeff (0::mul as (d++[1])) d.length % p=coeff (0::mul bs (d++[1])) d.length % p := by
        cases hd : d.length with
        | zero => rfl
        | succ k => exact congruent_mul ht (d++[1]) k
      have heq := mod_add_congr (show b%p=b%p from rfl) hz
      have ha : a%p=b%p := mod_cancel_left hp (c:=coeff (0::mul as (d++[1])) d.length)
        (by rw [Nat.add_comm _ a,Nat.add_comm _ b]; exact hh.trans heq.symm)
      exact congruent_cons ha ht

theorem coeff_mem {a : List Nat} {x : Nat} (h : x ∈ a) : ∃ i, coeff a i=x := by
  induction a with
  | nil => simp at h
  | cons a as ih =>
      rcases List.mem_cons.mp h with h | h
      · exact ⟨0,h.symm⟩
      · rcases ih h with ⟨i,hi⟩
        exact ⟨i+1,hi⟩

theorem horner_factor_converse {p : Nat} (hp : 0<p) (d f : List Nat) (hd : d ≠ []) (hf : Reduced p f)
    (hF : Factor p f (d++[1])) : ∀ x ∈ remN p d f, x=0 := by
  rcases hF with ⟨q,hq⟩
  rcases horner_decomp hp d f hd hf with ⟨s,hs⟩
  have hhi : ∀ i, d.length ≤ i → coeff (mul s (d++[1])) i%p=coeff (mul q (d++[1])) i%p := by
    intro i hi
    have hh := (hs i).symm.trans (hq i)
    rw [coeff_add,coeff_ge_length (a:=remN p d f) (by rw [rem_length]; exact hi),Nat.add_zero] at hh
    exact hh
  have hsq := congruent_mul (high_injective hp d s q hhi) (d++[1])
  intro x hx
  rcases coeff_mem hx with ⟨i,hi⟩
  have hh := (hs i).symm.trans (hq i)
  simp only [coeff_add,hi] at hh
  have hbase := mod_add_congr (hsq i).symm (show 0%p=0%p from rfl)
  have hx0 : (coeff (mul s (d++[1])) i + x)%p = (coeff (mul s (d++[1])) i + 0)%p := by
    simpa using hh.trans (hsq i).symm
  have hhx : x%p=0 := by simpa using mod_cancel_left hp hx0
  simpa [Nat.mod_eq_of_lt (rem_reduced hp d f x hx)] using hhx
#print axioms horner_factor_converse
end PolyMath
