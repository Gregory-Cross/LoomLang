import Shelf4.Inequalities.Answered
/-
Right evidence gets its yes, and there always is some.
-/
namespace LoomE4.Inequalities

/-- A whole number as the program reads it. -/
def num (z : Int) : Value := .case ⟨"signed", 2⟩ (if z < 0 then 1 else 0) (.nat z.natAbs)
theorem num_is (z : Int) : IsNum (num z) ∧ int (num z) = z := by
  unfold num; split
  · exact ⟨⟨1, _, by omega, rfl⟩, by simp only [int]; omega⟩
  · exact ⟨⟨0, _, by omega, rfl⟩, by simp only [int]; omega⟩
def nums (n : Nat) (w : Nat → Int) : Value := .tuple ((List.range n).map fun j => num (w j))
theorem nums_get {n w j} (h : j < n) : (nums n w)⟦j⟧ = num (w j) := get_inside (by simp [h])
theorem nums_is (n : Nat) (w : Nat → Int) : Numbers (nums n w) n w := ⟨_, rfl, by simp, fun j hj => by rw [nums_get hj]; exact num_is _⟩

theorem asks_wide {A R : List Value} {n m : Nat} {a : Nat → Nat → Int} {s : Nat → Sign} (hA : A.length = m)
    (h : ∀ i, i < m → Numbers (Value.tuple A)⟦i⟧ (n + 1) (a i) ∧ SignIs (Value.tuple R)⟦i⟧ (s i)) :
    Is Yes (program.value 10 [.tuple A, (primEvent .add (.nat n) (.nat 1)).2, .nat A.length]) :=
  wide_yes.2 fun i hi => by obtain ⟨vs, h1, h2, _⟩ := (h i (hA ▸ hi)).1; exact ⟨vs, h1, h2⟩

variable {x : Value} {n m : Nat} {a : Nat → Nat → Int} {s : Nat → Sign}

theorem point_accepted {A R : List Value} (hA : A.length = m) (h : ∀ i, i < m → Numbers (Value.tuple A)⟦i⟧ (n + 1) (a i) ∧ SignIs (Value.tuple R)⟦i⟧ (s i))
    {W : Value} {w : Nat → Int} {d : Nat} (hW : Numbers W n w) (hd : 0 < d) (hs : SolvesRows n m a s fun j => (w j : Rat) / d) :
    Is Yes (program.value 11 [.tuple A, .tuple R, .nat n, .nat A.length, W, .nat d]) := by
  obtain ⟨ws, rfl, hl, hw⟩ := hW
  exact point_yes.2 ⟨ws, d, rfl, by rw [hl], rfl, hd, fun i hi => hl ▸ (rowOk_iff hd (h i (hA ▸ hi)).1 (h i (hA ▸ hi)).2 ⟨ws, rfl, hl, hw⟩).2 (hs i (hA ▸ hi))⟩

/-- A point that solves the rows gets its yes. -/
theorem accepts_solution {W : Value} {w : Nat → Int} {d : Nat} (hx : Asks x n m a s (.case ⟨"evidence", 3⟩ 0 (.tuple [W, .nat d]))) (hW : Numbers W n w)
    (hd : 0 < d) (hs : SolvesRows n m a s fun j => (w j : Rat) / d) : program.value 12 [x] = some solution := by
  obtain ⟨A, R, rfl, hA, hR, h⟩ := hx
  obtain ⟨_, h, rfl⟩ := (main_is (S := (· = solution)) not_none fun _ => not_truth).2
    ⟨_, A, R, _, rfl, by omega, asks_wide hA h, .inl ⟨W, _, rfl, point_accepted hA h hW hd hs, rfl⟩⟩
  exact h

/-- The multipliers of the rows with ≤ and < are written as `signed.0`. -/
def Written (Y : Value) (m : Nat) (s : Nat → Sign) : Prop := ∀ i, i < m → s i ≠ .eq → ∃ u, Y⟦i⟧ = .case ⟨"signed", 2⟩ 0 (.nat u)

theorem refutes_accepted {A R : List Value} (hA : A.length = m) (h : ∀ i, i < m → Numbers (Value.tuple A)⟦i⟧ (n + 1) (a i) ∧ SignIs (Value.tuple R)⟦i⟧ (s i))
    {Y g : Value} {y : Nat → Int} {f : Nat} {N c} (hg : Begins g N c) (hN : ∀ j, j < n + 1 → N j) (hY : Numbers Y m y) (hw : Written Y m s) (hf : 0 < f)
    (hc : ∀ j, j < n → (sum m fun i => (y i : Rat) * a i j) = c j)
    (hr : (sum m fun i => (y i : Rat) * a i n) < c n ∨ (sum m fun i => (y i : Rat) * a i n) = c n ∧ (1 < f ∨ ∃ i, i < m ∧ s i = .lt ∧ 0 < y i)) :
    Is Yes (program.value 9 [.tuple A, .tuple R, Y, .nat n, .nat A.length, g, .nat f]) := by
  subst hA
  have cols (j : Nat) (hj : j < n + 1) : ((col (.tuple A) Y A.length j : Int) : Rat) = sum A.length fun i => (y i : Rat) * (a i j : Rat) := by
    rw [col, isum_rat]; exact sum_congr fun i hi => by rw [(numbers_int (h i hi).1 hj).2, (numbers_int hY hi).2, Rat.intCast_mul, Rat.mul_comm]
  have cells (j : Nat) (hj : j < n + 1) : Cells (.tuple A) Y A.length j := fun i hi => ⟨(numbers_int (h i hi).1 hj).1, (numbers_int hY hi).1⟩
  refine (refutes_yes hg).2 ⟨f, rfl, by omega, fun i hi => ⟨s i, (h i hi).2, fun hs => (hw i hi hs).elim fun u h => ⟨.nat u, h⟩, fun hs => hw i hi (by simp [hs])⟩,
    fun j hj => ⟨hN j (by omega), cells j (by omega), ?_⟩, hN n (by omega), cells n (by omega), ?_⟩
  · have := hc j hj; rw [← cols j (by omega)] at this; exact_mod_cast this
  · rw [← cols n (by omega)] at hr
    rcases hr with hr | ⟨hr, hr'⟩
    · exact .inl (by exact_mod_cast hr)
    · refine .inr ⟨by exact_mod_cast hr, ?_⟩
      rcases hr' with hr' | ⟨i, hi, hs, hp⟩
      · omega
      · have : 0 < nsum A.length fun i => gain (Value.tuple R)⟦i⟧ Y⟦i⟧ := nsum_pos.2 ⟨i, hi, by
          obtain ⟨v, hv⟩ := (h i hi).2
          rw [hv, hs]; simp only [gain, Sign.no, (numbers_int hY hi).2]; omega⟩
        omega

/-- Multipliers that refute the rows get their yes. -/
theorem accepts_noSolution {Y : Value} {y : Nat → Int} (hx : Asks x n m a s (.case ⟨"evidence", 3⟩ 1 Y)) (hY : Numbers Y m y) (hw : Written Y m s)
    (h : Refutes m n (fun i j => (a i j : Rat)) s (fun i => (a i n : Rat)) fun i => (y i : Rat)) : program.value 12 [x] = some noSolution := by
  obtain ⟨A, R, rfl, hA, hR, ha⟩ := hx
  obtain ⟨ys, rfl, hl, hy⟩ := hY
  have := refutes_accepted hA ha (no_goal (v := .tuple [])) (fun _ _ => trivial) ⟨ys, rfl, hl, hy⟩ hw (f := 1) (by omega) (fun j hj => h.columns j hj)
    (h.right.imp id fun ⟨h1, i, hi, hs, hp⟩ => ⟨h1, .inr ⟨i, hi, hs, by exact_mod_cast hp⟩⟩)
  obtain ⟨_, h, rfl⟩ := (main_is (S := (· = noSolution)) not_none fun _ => not_truth).2
    ⟨_, A, R, _, rfl, by omega, asks_wide hA ha, .inr (.inl ⟨ys, rfl, by omega, this, rfl⟩)⟩
  exact h

/-- A point that reaches g n, and multipliers whose sum is k times the goal with a right side of at most k · g n, get their yes. -/
theorem accepts_largest {G Y W : Value} {g y w : Nat → Int} {k d : Nat} (hx : Asks x n m a s (.case ⟨"evidence", 3⟩ 2 (.tuple [G, .nat k, Y, W, .nat d])))
    (hG : Numbers G (n + 1) g) (hW : Numbers W n w) (hd : 0 < d) (hs : SolvesRows n m a s fun j => (w j : Rat) / d)
    (hat : (sum n fun j => (g j : Rat) * ((w j : Rat) / d)) = g n) (hY : Numbers Y m y) (hw : Written Y m s) (hk : 0 < k)
    (hc : ∀ j, j < n → (sum m fun i => (y i : Rat) * a i j) = k * g j) (hr : (sum m fun i => (y i : Rat) * a i n) ≤ k * g n) :
    program.value 12 [x] = some largest := by
  obtain ⟨A, R, rfl, hA, hR, ha⟩ := hx
  obtain ⟨ys, rfl, hyl, hy⟩ := hY
  obtain ⟨gs, rfl, hgl, hg⟩ := hG
  have e (j : Nat) (hj : j < n + 1) : ((int (Value.tuple gs)⟦j⟧ * (k : Int) : Int) : Rat) = k * g j := by
    rw [(hg j hj).2, Rat.intCast_mul, Rat.intCast_natCast, Rat.mul_comm]
  have := refutes_accepted hA ha (a_goal (G := .tuple gs) (K := .nat k)) (fun j hj => ⟨(hg j hj).1, k, rfl⟩) ⟨ys, rfl, hyl, hy⟩ hw (f := 1 + k) (by omega)
    (fun j hj => by rw [hc j hj]; exact (e j (by omega)).symm) (by
      show _ < (((int (Value.tuple gs)⟦n⟧ * (k : Int) : Int)) : Rat) ∨ _ = (((int (Value.tuple gs)⟦n⟧ * (k : Int) : Int)) : Rat) ∧ _
      rw [e n (by omega)]
      by_cases h : (sum m fun i => (y i : Rat) * a i n) < k * g n
      · exact .inl h
      · exact .inr ⟨by grind, .inl (by omega)⟩)
  obtain ⟨_, h, rfl⟩ := (main_is (S := (· = largest)) not_none fun _ => not_truth).2
    ⟨_, A, R, _, rfl, by omega, asks_wide hA ha, .inr (.inr ⟨gs, .nat k, ys, W, .nat d, rfl, by rw [hgl]; rfl, by omega, point_accepted hA ha hW hd hs,
      row_yes.2 ⟨d, rfl, (rowOk_iff (s := .eq) hd ⟨gs, rfl, hgl, hg⟩ ⟨_, rfl⟩ hW).2 hat⟩, this, rfl⟩)⟩
  exact h

/-! ## There always is some -/

theorem whole_point (n : Nat) (z : Nat → Rat) : ∃ (w : Nat → Int) (d : Nat), 0 < d ∧ ∀ j, j < n → (w j : Rat) / d = z j := by
  obtain ⟨d, hd, w, h⟩ := whole_numbers n z
  refine ⟨w, d, hd, fun j hj => ?_⟩
  have h0 : (d : Rat) ≠ 0 := by have := nat_pos hd; grind
  have : (w j : Rat) / d * d = w j := Rat.div_mul_cancel h0
  rw [h j hj] at this ⊢
  have h2 : (d : Rat) * ((d : Rat) * z j / d - z j) = 0 := by grind
  rcases Rat.mul_eq_zero.1 h2 with h2 | h2 <;> grind
theorem solves_congr {z z' : Nat → Rat} (h : ∀ j, j < n → z j = z' j) (hz : SolvesRows n m a s z) : SolvesRows n m a s z' := fun i hi => by
  have e : (sum n fun j => (a i j : Rat) * z' j) = sum n fun j => (a i j : Rat) * z j := sum_congr fun j hj => by rw [h j hj]
  show (s i).says _ _
  rw [e]; exact hz i hi

/-- Whole multipliers: a refutation, all times the same number. -/
theorem whole_refutation {n m : Nat} {a : Nat → Nat → Rat} {s b y} (h : Refutes m n a s b y) :
    ∃ z : Nat → Int, Refutes m n a s b fun i => (z i : Rat) := by
  obtain ⟨d, hd, z, hz⟩ := whole_numbers m y
  have hd := nat_pos hd
  have e (f : Nat → Rat) : sum m (fun i => (z i : Rat) * f i) = d * sum m fun i => y i * f i := by
    rw [← sum_mul]; exact sum_congr fun i hi => by rw [hz i hi]; grind
  refine ⟨z, fun i hi hs => by rw [hz i hi]; exact Rat.mul_nonneg (Rat.le_of_lt hd) (h.sign i hi hs), fun j hj => by rw [e, h.columns j hj]; grind, ?_⟩
  rw [e]
  rcases h.right with h | ⟨h, i, hi, hs, hp⟩
  · exact .inl (by have := Rat.mul_lt_mul_of_pos_left h hd; grind)
  · exact .inr ⟨by rw [h]; grind, i, hi, hs, by rw [hz i hi]; exact Rat.mul_pos hd hp⟩
theorem written_of {y : Nat → Int} (h : ∀ i, i < m → s i ≠ .eq → (0 : Rat) ≤ y i) : Written (nums m y) m s := fun i hi hs => by
  have : 0 ≤ y i := by exact_mod_cast h i hi hs
  exact ⟨(y i).natAbs, by rw [nums_get hi, num, ite_eq_right (by omega)]⟩

/-- For every question there is an input that asks it, with evidence that gets a yes: the first or the second. -/
theorem one_is_accepted {e : Value} (hx : Asks x n m a s e) : ∃ x' e', Asks x' n m a s e' ∧
    (program.value 12 [x'] = some solution ∨ program.value 12 [x'] = some noSolution) := by
  obtain ⟨A, R, rfl, hA, hR, h⟩ := hx
  have ask (e' : Value) : Asks (.tuple [.nat n, .tuple A, .tuple R, e']) n m a s e' := ⟨A, R, rfl, hA, hR, h⟩
  rcases one_of_two m n (fun i j => (a i j : Rat)) s fun i => (a i n : Rat) with ⟨z, hz⟩ | ⟨y, hy⟩
  · obtain ⟨w, d, hd, hw⟩ := whole_point n z
    exact ⟨_, _, ask (.case ⟨"evidence", 3⟩ 0 (.tuple [nums n w, .nat d])), .inl (accepts_solution (ask _) (nums_is n w) hd
      (solves_congr (fun j hj => (hw j hj).symm) hz))⟩
  · obtain ⟨y, hy⟩ := whole_refutation hy
    exact ⟨_, _, ask (.case ⟨"evidence", 3⟩ 1 (nums m y)), .inr (accepts_noSolution (ask _) (nums_is m y) (written_of hy.sign) hy)⟩

/-- And if a goal has a largest value over the solutions, which one of them reaches, there is evidence for that too. -/
theorem largest_accepted {e : Value} {g : Nat → Int} {z : Nat → Rat} (hx : Asks x n m a s e) (hz : SolvesRows n m a s z)
    (hat : (sum n fun j => (g j : Rat) * z j) = g n) (hbest : ∀ z, SolvesRows n m a s z → (sum n fun j => (g j : Rat) * z j) ≤ g n) :
    ∃ x' K Y W D, Asks x' n m a s (.case ⟨"evidence", 3⟩ 2 (.tuple [nums (n + 1) g, K, Y, W, D])) ∧ program.value 12 [x'] = some largest := by
  obtain ⟨A, R, rfl, hA, hR, h⟩ := hx
  -- one row more: something is better
  let a' (i j : Nat) : Rat := if i < m then a i j else -(g j : Rat)
  let s' (i : Nat) : Sign := if i < m then s i else .lt
  have neg (z : Nat → Rat) : (sum n fun j => -(g j : Rat) * z j) = -1 * sum n fun j => (g j : Rat) * z j := by
    rw [← sum_mul]; exact sum_congr fun _ _ => by grind
  rcases one_of_two (m + 1) n a' s' (fun i => a' i n) with ⟨u, hu⟩ | ⟨y, hy⟩
  · exfalso
    have h1 := hbest u fun i hi => by have := hu i (by omega); simpa only [a', s', hi, ite_true] using this
    have h2 := hu m (by omega)
    simp only [a', s', Nat.lt_irrefl, ite_false, Sign.says, neg] at h2
    grind
  · obtain ⟨y, hy⟩ := whole_refutation hy
    have old (j : Nat) : (sum m fun i => (y i : Rat) * a' i j) = sum m fun i => (y i : Rat) * a i j := sum_congr fun i hi => by simp only [a', hi, ite_true]
    have last (j : Nat) : (y m : Rat) * a' m j = -(y m * g j) := by simp only [a', Nat.lt_irrefl, ite_false]; grind
    have hc (j : Nat) (hj : j < n) : (sum m fun i => (y i : Rat) * a i j) = y m * g j := by
      have := hy.columns j hj; rw [sum, old, last] at this; grind
    have hr := hy.right
    rw [sum, old, last] at hr
    have sign (i : Nat) (hi : i < m) (hs : s i ≠ .eq) : (0 : Rat) ≤ y i := hy.sign i (by omega) (by simpa only [s', hi, ite_true] using hs)
    have hm : (0 : Rat) ≤ y m := hy.sign m (by omega) (by simp [s'])
    -- the multiplier of the new row is above 0, for the old rows alone have the solution z
    have hpos : (0 : Rat) < y m := by
      refine Rat.not_le.1 fun hn => ?_
      have h0 : (y m : Rat) = 0 := by grind
      refine (Refutes.none (n := n) (a := fun i j => (a i j : Rat)) (s := s) (b := fun i => (a i n : Rat)) (y := fun i => (y i : Rat)) (m := m)
        ⟨sign, fun j hj => by rw [hc j hj, h0]; grind, ?_⟩) ⟨z, hz⟩
      rw [h0] at hr
      rcases hr with hr | ⟨hr, i, hi, hs, hp⟩
      · exact .inl (by grind)
      · refine .inr ⟨by grind, i, ?_, ?_, hp⟩
        · refine Nat.lt_of_le_of_ne (by omega) fun h => ?_; subst h; grind
        · have : i < m := Nat.lt_of_le_of_ne (by omega) fun h => by subst h; grind
          simpa only [s', this, ite_true] using hs
    obtain ⟨w, d, hd, hw⟩ := whole_point n z
    have hk : ((y m).toNat : Rat) = y m := by
      have : 0 < y m := by exact_mod_cast hpos
      have : (((y m).toNat : Int) : Rat) = ((y m : Int) : Rat) := by rw [Int.toNat_of_nonneg (by omega)]
      rwa [Rat.intCast_natCast] at this
    have ask : Asks (.tuple [.nat n, .tuple A, .tuple R, .case ⟨"evidence", 3⟩ 2 (.tuple [nums (n + 1) g, .nat (y m).toNat, nums m y, nums n w, .nat d])]) n m a s _ :=
      ⟨A, R, rfl, hA, hR, h⟩
    have hk' : 0 < (y m).toNat := by have : 0 < y m := by exact_mod_cast hpos
                                     omega
    refine ⟨_, _, _, _, _, ask, accepts_largest ask (nums_is _ g) (nums_is n w) hd (solves_congr (fun j hj => (hw j hj).symm) hz)
      (by rw [← hat]; exact sum_congr fun j hj => by rw [hw j hj]) (nums_is m y) (written_of sign) hk' (fun j hj => by rw [hc j hj, hk]) ?_⟩
    rw [hk]; rcases hr with hr | ⟨hr, _⟩ <;> grind

/-! ## What the edition lets in -/

theorem admitted : program.admitted = true := by decide +kernel
theorem screened : program.screened = true := by decide +kernel
/-- Edition 4 lets every input in whose cases the program knows, with right evidence or wrong. -/
theorem enters (x : Value) : program.enters none x = x.ok program := by
  simp [Program.enters, admitted, screened, Program.scheduleOk]
end LoomE4.Inequalities
