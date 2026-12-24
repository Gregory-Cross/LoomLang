import LinearWitness

namespace MixedWitness
open LinearWitness

def RowHolds (tag : Nat) (lhs rhs : Rat) : Prop :=
  (tag = 0 ∧ lhs ≤ rhs) ∨ (tag = 1 ∧ lhs < rhs) ∨ (tag = 2 ∧ lhs = rhs)

def Solves (m n : Nat) (tag : Nat → Nat) (A : Nat → Nat → Rat)
    (b x : Nat → Rat) : Prop :=
  ∀ i, i < m → RowHolds (tag i) (sumN n (fun j => A i j * x j)) (b i)

theorem add_le {a b c d : Rat} (h1 : a ≤ b) (h2 : c ≤ d) :
    a+c ≤ b+d :=
  Rat.le_trans (Rat.add_le_add_right.mpr h1) (Rat.add_le_add_left.mpr h2)

theorem add_lt_of_lt_le {a b c d : Rat} (h1 : a < b) (h2 : c ≤ d) :
    a+c < b+d := by
  apply Rat.not_le.mp
  intro h
  exact (Rat.not_le.mpr (Rat.add_lt_add_right.mpr h1))
    (Rat.le_trans (Rat.add_le_add_left.mpr h2) h)

theorem add_lt_of_le_lt {a b c d : Rat} (h1 : a ≤ b) (h2 : c < d) :
    a+c < b+d := by
  rw [Rat.add_comm a c, Rat.add_comm b d]
  exact add_lt_of_lt_le h2 h1

theorem sumR_le (m : Nat) (f g : Nat → Rat)
    (h : ∀ i, i < m → f i ≤ g i) : sumN m f ≤ sumN m g := by
  induction m with
  | zero => exact Rat.le_refl
  | succ m ih =>
    exact add_le (ih (fun i hi => h i (Nat.lt_trans hi (Nat.lt_succ_self m))))
      (h m (Nat.lt_succ_self m))

theorem sumR_lt (m : Nat) (f g : Nat → Rat)
    (h : ∀ i, i < m → f i ≤ g i)
    (hs : ∃ i, i < m ∧ f i < g i) : sumN m f < sumN m g := by
  induction m with
  | zero => obtain ⟨i,hi,_⟩ := hs; omega
  | succ m ih =>
    have hp := fun i hi => h i (Nat.lt_trans hi (Nat.lt_succ_self m))
    obtain ⟨i, hi, hs⟩ := hs
    by_cases he : i = m
    · subst i
      exact add_lt_of_le_lt (sumR_le m f g hp) hs
    · have hm : i < m := by omega
      exact add_lt_of_lt_le (ih hp ⟨i,hm,hs⟩) (h m (Nat.lt_succ_self m))

theorem weighted_row {tag : Nat} {a b v : Rat} (hr : RowHolds tag a b)
    (hv : tag ≠ 2 → 0 ≤ v) : v*a ≤ v*b := by
  rcases hr with ⟨ht,h⟩ | ⟨ht,h⟩ | ⟨_,h⟩
  · exact Rat.mul_le_mul_of_nonneg_left h (hv (by omega))
  · exact Rat.mul_le_mul_of_nonneg_left (Rat.le_of_lt h) (hv (by omega))
  · rw [h]; exact Rat.le_refl

theorem weighted_strict {a b v : Rat} (hr : RowHolds 1 a b)
    (hv : 0 < v) : v*a < v*b := by
  rcases hr with ⟨ht,_⟩ | ⟨_,h⟩ | ⟨ht,_⟩
  · omega
  · exact Rat.mul_lt_mul_of_pos_left h hv
  · omega

theorem weighted_zero (m n : Nat) (A : Nat → Nat → Rat) (v x : Nat → Rat)
    (hz : ∀ j, j < n → sumN m (fun i => v i * A i j) = 0) :
    sumN m (fun i => v i * sumN n (fun j => A i j * x j)) = 0 := by
  calc
    _ = sumN m (fun i => sumN n (fun j => (v i * A i j) * x j)) := by
      apply sumR_congr
      intro i _
      rw [← sumR_mul_left]
      simp only [Rat.mul_assoc]
    _ = sumN n (fun j => sumN m (fun i => (v i * A i j) * x j)) :=
      sumR_swap m n _
    _ = sumN n (fun j => sumN m (fun i => v i * A i j) * x j) := by
      apply sumR_congr
      intro j _
      exact sumR_mul_right m _ _
    _ = sumN n (fun _ => (0 : Rat)) := by
      apply sumR_congr
      intro j hj
      rw [hz j hj, Rat.zero_mul]
    _ = 0 := sumR_zero n

theorem negativeWitness_sound (m n : Nat) (tag : Nat → Nat) (A : Nat → Nat → Rat)
    (b v : Nat → Rat)
    (hv : ∀ i, i < m → tag i ≠ 2 → 0 ≤ v i)
    (hz : ∀ j, j < n → sumN m (fun i => v i * A i j) = 0)
    (hn : sumN m (fun i => v i * b i) < 0 ∨
      (sumN m (fun i => v i * b i) = 0 ∧ ∃ i, i < m ∧ tag i = 1 ∧ 0 < v i)) :
    ¬ ∃ x : Nat → Rat, Solves m n tag A b x := by
  rintro ⟨x, hx⟩
  let f := fun i => v i * sumN n (fun j => A i j * x j)
  let g := fun i => v i * b i
  have h0 : sumN m f = 0 := weighted_zero m n A v x hz
  have hle : ∀ i, i < m → f i ≤ g i := fun i hi => weighted_row (hx i hi) (hv i hi)
  rcases hn with hn | ⟨he, i, hi, ht, hp⟩
  · have hh := sumR_le m f g hle
    rw [h0] at hh
    exact (Rat.not_le.mpr hn) hh
  · have hlt : f i < g i := weighted_strict (ht ▸ hx i hi) hp
    have hh := sumR_lt m f g hle ⟨i, hi, hlt⟩
    rw [h0] at hh
    exact Rat.lt_irrefl (he ▸ hh)

#print axioms negativeWitness_sound


def SolvesInt (m n : Nat) (tag : Nat → Nat) (A : Nat → Nat → Int)
    (b : Nat → Int) (x : Nat → Rat) : Prop :=
  Solves m n tag (fun i j => (A i j : Rat)) (fun i => (b i : Rat)) x

theorem positiveWitness_int (m n : Nat) (tag : Nat → Nat) (A : Nat → Nat → Int)
    (b w : Nat → Int) (d : Int) (hd : 0 < d)
    (hw : ∀ i, i < m →
      let z := sumN n (fun j => A i j * w j)
      (tag i = 0 ∧ z ≤ d * b i) ∨ (tag i = 1 ∧ z < d * b i) ∨
      (tag i = 2 ∧ z = d * b i)) :
    SolvesInt m n tag A b (fun j => (w j : Rat) / (d : Rat)) := by
  have hdR : 0 < (d : Rat) := Rat.intCast_pos.mpr hd
  have hdn : (d : Rat) ≠ 0 := Rat.ne_of_gt hdR
  intro i hi
  let z := sumN n (fun j => A i j * w j)
  have he : sumN n (fun j => (A i j : Rat) * ((w j : Rat) / (d : Rat))) =
      (z : Rat) * (d : Rat)⁻¹ := by
    simp only [Rat.div_def, ← Rat.mul_assoc, ← Rat.intCast_mul]
    rw [sumR_mul_right, ← int_sum_cast]
  have hm : ((z : Rat) * (d : Rat)⁻¹) * (d : Rat) = (z : Rat) := by
    rw [Rat.mul_assoc, Rat.inv_mul_cancel _ hdn, Rat.mul_one]
  change RowHolds (tag i) _ _
  rw [he]
  rcases hw i hi with ⟨h, hle⟩ | ⟨h, hlt⟩ | ⟨h, heq⟩
  · left
    refine ⟨h, Rat.le_of_mul_le_mul_right ?_ hdR⟩
    rw [hm, Rat.mul_comm (b i : Rat), ← Rat.intCast_mul]
    exact Rat.intCast_le_intCast.mpr hle
  · right; left
    refine ⟨h, Rat.lt_of_mul_lt_mul_right ?_ (Rat.le_of_lt hdR)⟩
    rw [hm, Rat.mul_comm (b i : Rat), ← Rat.intCast_mul]
    exact Rat.intCast_lt_intCast.mpr hlt
  · right; right
    refine ⟨h, Rat.le_antisymm (Rat.le_of_mul_le_mul_right ?_ hdR)
      (Rat.le_of_mul_le_mul_right ?_ hdR)⟩
    · rw [hm, Rat.mul_comm (b i : Rat), ← Rat.intCast_mul]
      exact Rat.intCast_le_intCast.mpr (Int.le_of_eq heq)
    · rw [hm, Rat.mul_comm (b i : Rat), ← Rat.intCast_mul]
      exact Rat.intCast_le_intCast.mpr (Int.le_of_eq heq.symm)

theorem negativeWitness_int (m n : Nat) (tag : Nat → Nat) (A : Nat → Nat → Int)
    (b v : Nat → Int)
    (hv : ∀ i, i < m → tag i ≠ 2 → 0 ≤ v i)
    (hz : ∀ j, j < n → sumN m (fun i => v i * A i j) = 0)
    (hn : sumN m (fun i => v i * b i) < 0 ∨
      (sumN m (fun i => v i * b i) = 0 ∧ ∃ i, i < m ∧ tag i = 1 ∧ 0 < v i)) :
    ¬ ∃ x : Nat → Rat, SolvesInt m n tag A b x := by
  apply negativeWitness_sound m n tag (fun i j => (A i j : Rat)) (fun i => (b i : Rat))
      (fun i => (v i : Rat))
  · exact fun i hi ht => Rat.intCast_nonneg.mpr (hv i hi ht)
  · intro j hj
    simp only [← Rat.intCast_mul, ← int_sum_cast, hz j hj, Rat.intCast_zero]
  · simp only [← Rat.intCast_mul, ← int_sum_cast, Rat.intCast_eq_zero_iff,
      Rat.intCast_pos, Rat.intCast_neg_iff]
    exact hn

-- Strict improvement over the claimed feasible objective value q has row
-- -c*x < -q.  The certificate of infeasibility for this augmented system
-- implies that no feasible point has a larger objective.
theorem optimal_of_no_improvement (m n : Nat) (tag : Nat → Nat)
    (A : Nat → Nat → Rat) (b c x0 : Nat → Rat) (q : Rat)
    (h0 : Solves m n tag A b x0)
    (hq : sumN n (fun j => c j * x0 j) = q)
    (hn : ¬ ∃ x : Nat → Rat,
      Solves (m+1) n (fun i => if i < m then tag i else 1)
        (fun i j => if i < m then A i j else -c j)
        (fun i => if i < m then b i else -q) x) :
    Solves m n tag A b x0 ∧ sumN n (fun j => c j * x0 j) = q ∧
    ∀ x : Nat → Rat, Solves m n tag A b x → sumN n (fun j => c j * x j) ≤ q := by
  refine ⟨h0,hq,?_⟩
  intro x hx
  apply Rat.not_lt.mp
  intro h
  apply hn
  refine ⟨x,?_⟩
  intro i hi
  by_cases hm : i < m
  · simpa only [ite_eq_left hm] using hx i hm
  · have he : i=m := by omega
    subst i
    simp only [ite_eq_right (Nat.lt_irrefl m)]
    right; left
    refine ⟨rfl,?_⟩
    have hneg : sumN n (fun j => -c j * x j) = -sumN n (fun j => c j * x j) := by
      calc
        _ = sumN n (fun j => (-1 : Rat) * (c j * x j)) := by
          apply sumR_congr; intro j _
          simp [Rat.neg_mul]
        _ = _ := by rw [sumR_mul_left]; simp [Rat.neg_mul]
    rw [hneg]
    exact Rat.neg_lt_neg h

#print axioms positiveWitness_int
#print axioms negativeWitness_int
#print axioms optimal_of_no_improvement
end MixedWitness
