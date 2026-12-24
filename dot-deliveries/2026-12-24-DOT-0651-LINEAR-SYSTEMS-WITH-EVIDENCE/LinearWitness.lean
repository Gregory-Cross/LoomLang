import Init
import Init.Data.Rat.Lemmas

namespace LinearWitness

-- A finite prefix, including the empty sum. Function values outside the
-- indicated finite range do not participate.
def sumN {T : Type} [OfNat T 0] [Add T] : Nat → (Nat → T) → T
  | 0, _ => 0
  | k+1, f => sumN k f + f k

theorem sumR_congr (n : Nat) (f g : Nat → Rat)
    (h : ∀ j, j < n → f j = g j) : sumN n f = sumN n g := by
  induction n with
  | zero => rfl
  | succ n ih =>
    change sumN n f + f n = sumN n g + g n
    rw [ih (fun j hj => h j (Nat.lt_trans hj (Nat.lt_succ_self n))), h n (Nat.lt_succ_self n)]

theorem sumR_zero (n : Nat) : sumN n (fun _ => (0 : Rat)) = 0 := by
  induction n with
  | zero => rfl
  | succ n ih => simp [sumN, ih, Rat.add_zero]

theorem sumR_add (n : Nat) (f g : Nat → Rat) :
    sumN n (fun j => f j + g j) = sumN n f + sumN n g := by
  induction n with
  | zero => simp [sumN, Rat.add_zero]
  | succ n ih =>
    simp [sumN, ih, Rat.add_assoc, Rat.add_comm, Rat.add_left_comm]

theorem sumR_mul_left (n : Nat) (a : Rat) (f : Nat → Rat) :
    sumN n (fun j => a * f j) = a * sumN n f := by
  induction n with
  | zero => simp [sumN]
  | succ n ih => simp [sumN, ih, Rat.mul_add]

theorem sumR_mul_right (n : Nat) (a : Rat) (f : Nat → Rat) :
    sumN n (fun j => f j * a) = sumN n f * a := by
  induction n with
  | zero => simp [sumN]
  | succ n ih => simp [sumN, ih, Rat.add_mul]

theorem sumR_swap (m n : Nat) (f : Nat → Nat → Rat) :
    sumN m (fun i => sumN n (fun j => f i j)) =
    sumN n (fun j => sumN m (fun i => f i j)) := by
  induction m with
  | zero =>
    change 0 = sumN n (fun _ => 0)
    exact (sumR_zero n).symm
  | succ m ih =>
    change sumN m (fun i => sumN n (fun j => f i j)) + sumN n (fun j => f m j) =
      sumN n (fun j => sumN m (fun i => f i j) + f m j)
    rw [sumR_add, ih]

theorem int_sum_cast (n : Nat) (f : Nat → Int) :
    ((sumN n f : Int) : Rat) = sumN n (fun j => (f j : Rat)) := by
  induction n with
  | zero => rfl
  | succ n ih =>
    change ((sumN n f + f n : Int) : Rat) = sumN n (fun j => (f j : Rat)) + (f n : Rat)
    rw [Rat.intCast_add, ih]

-- Rows are indexed by i < m and columns by j < n. These are finite rectangular
-- mathematical matrices, not source-value or raw-document encodings.
def Solves (m n : Nat) (A : Nat → Nat → Rat) (b : Nat → Rat) (x : Nat → Rat) : Prop :=
  ∀ i, i < m → sumN n (fun j => A i j * x j) = b i

def SolvesInt (m n : Nat) (A : Nat → Nat → Int) (b : Nat → Int) (x : Nat → Rat) : Prop :=
  Solves m n (fun i j => (A i j : Rat)) (fun i => (b i : Rat)) x

theorem positiveWitness_sound (m n : Nat) (A : Nat → Nat → Int) (b : Nat → Int)
    (w : Nat → Int) (d : Int) (hd : 0 < d)
    (hw : ∀ i, i < m → sumN n (fun j => A i j * w j) = d * b i) :
    SolvesInt m n A b (fun j => (w j : Rat) / (d : Rat)) := by
  have hdn : (d : Rat) ≠ 0 := fun h => (Int.ne_of_gt hd) (Rat.intCast_eq_zero_iff.mp h)
  intro i hi
  change sumN n (fun j => (A i j : Rat) * ((w j : Rat) / (d : Rat))) = (b i : Rat)
  simp only [Rat.div_def, ← Rat.mul_assoc, ← Rat.intCast_mul]
  rw [sumR_mul_right, ← int_sum_cast, hw i hi, Rat.intCast_mul]
  rw [Rat.mul_comm (d : Rat) (b i : Rat), Rat.mul_assoc, Rat.mul_inv_cancel _ hdn, Rat.mul_one]

-- A nonzero right-hand combination of rows that vanishes on every
-- coefficient column excludes every rational solution (not just the ones
-- supplied in one chosen common-denominator encoding).
theorem negativeWitness_sound (m n : Nat) (A : Nat → Nat → Int) (b : Nat → Int)
    (v : Nat → Int)
    (hz : ∀ j, j < n → sumN m (fun i => v i * A i j) = 0)
    (hn : sumN m (fun i => v i * b i) ≠ 0) :
    ¬ ∃ x : Nat → Rat, SolvesInt m n A b x := by
  intro h
  obtain ⟨x, hx⟩ := h
  have hzero : ((sumN m (fun i => v i * b i) : Int) : Rat) = 0 := by
    calc
      _ = sumN m (fun i => (v i : Rat) * (b i : Rat)) := by
        rw [int_sum_cast]
        simp only [Rat.intCast_mul]
      _ = sumN m (fun i => (v i : Rat) * sumN n (fun j => (A i j : Rat) * x j)) := by
        apply sumR_congr
        intro i hi
        rw [hx i hi]
      _ = sumN m (fun i => sumN n (fun j => ((v i : Rat) * (A i j : Rat)) * x j)) := by
        apply sumR_congr
        intro i _
        rw [← sumR_mul_left]
        simp only [Rat.mul_assoc]
      _ = sumN n (fun j => sumN m (fun i => ((v i : Rat) * (A i j : Rat)) * x j)) :=
        sumR_swap m n _
      _ = sumN n (fun j => sumN m (fun i => ((v i : Rat) * (A i j : Rat))) * x j) := by
        apply sumR_congr
        intro j _
        exact sumR_mul_right m _ _
      _ = sumN n (fun _ => (0 : Rat)) := by
        apply sumR_congr
        intro j hj
        simp only [← Rat.intCast_mul]
        rw [← int_sum_cast, hz j hj]
        simp
      _ = 0 := sumR_zero n
  exact hn (Rat.intCast_eq_zero_iff.mp hzero)

-- Integer-row equations can be related to original rational equations by a
-- single nonzero scale. This proves the claimed cancellation, conditional on
-- the actual coefficient/rhs scale correspondence.
theorem scaled_equations_iff (m n : Nat) (A : Nat → Nat → Rat) (b : Nat → Rat)
    (B : Nat → Nat → Int) (c : Nat → Int) (x : Nat → Rat) (D : Rat) (hD : D ≠ 0)
    (hA : ∀ i, i < m → ∀ j, j < n → (B i j : Rat) = D * A i j)
    (hb : ∀ i, i < m → (c i : Rat) = D * b i) :
    SolvesInt m n B c x ↔ Solves m n A b x := by
  have hs : ∀ i, i < m →
      sumN n (fun j => (B i j : Rat) * x j) = D * sumN n (fun j => A i j * x j) := by
    intro i hi
    calc
      _ = sumN n (fun j => D * (A i j * x j)) := by
        apply sumR_congr
        intro j hj
        rw [hA i hi j hj, Rat.mul_assoc]
      _ = _ := sumR_mul_left n _ _
  constructor
  · intro hh i hi
    have he := hh i hi
    change sumN n (fun j => (B i j : Rat) * x j) = (c i : Rat) at he
    rw [hs i hi, hb i hi] at he
    have he' := congrArg (fun z : Rat => D⁻¹ * z) he
    simpa only [← Rat.mul_assoc, Rat.inv_mul_cancel _ hD, Rat.one_mul] using he'
  · intro hh i hi
    change sumN n (fun j => (B i j : Rat) * x j) = (c i : Rat)
    rw [hs i hi, hb i hi, hh i hi]

#print axioms positiveWitness_sound
#print axioms negativeWitness_sound
#print axioms scaled_equations_iff
#print axioms sumR_swap

end LinearWitness
