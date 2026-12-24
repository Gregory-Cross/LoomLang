import Shelf4.Inequalities.Proved
/-
What the three yeses of program 24 mean, for every input, and that right evidence gets them, and that there always is some.
-/
namespace LoomE4.Inequalities

theorem signIs_no {v : Value} {s t : Sign} (h : SignIs v s) (h' : SignIs v t) : s = t := by
  obtain ⟨_, rfl⟩ := h; obtain ⟨_, h'⟩ := h'; injection h' with _ h' _
  cases s <;> cases t <;> simp [Sign.no] at h' ⊢
def signAt : Value → Sign
  | .case _ 0 _ => .le
  | .case _ 1 _ => .lt
  | _ => .eq
theorem signAt_is {v s} (h : SignIs v s) : signAt v = s := by obtain ⟨_, rfl⟩ := h; cases s <;> rfl

/-- The parts of an input whose rows have been read. -/
theorem asks_of {n : Nat} {A R : List Value} {e : Value} (hR : R.length = A.length)
    (hw : Is Yes (program.value 10 [.tuple A, (primEvent .add (.nat n) (.nat 1)).2, .nat A.length]))
    (hn : ∀ i, i < A.length → ∀ j, j < n + 1 → IsNum (Value.tuple A)⟦i⟧⟦j⟧) (hs : ∀ i, i < A.length → ∃ s, SignIs (Value.tuple R)⟦i⟧ s) :
    Asks (.tuple [.nat n, .tuple A, .tuple R, e]) n A.length (fun i j => int (Value.tuple A)⟦i⟧⟦j⟧) (fun i => signAt (Value.tuple R)⟦i⟧) e := by
  refine ⟨A, R, rfl, rfl, hR, fun i hi => ?_⟩
  obtain ⟨vs, hv, hl⟩ := wide_yes.1 (show Is Yes (program.value 10 [.tuple A, .nat (n + 1), _]) from hw) i hi
  have h := hn i hi
  obtain ⟨s, hs⟩ := hs i hi
  exact ⟨⟨vs, hv, hl, fun j hj => ⟨h j hj, rfl⟩⟩, show SignIs _ (signAt _) by rw [signAt_is hs]; exact hs⟩

/-- What the check of the multipliers says of a solution: in rows of fractions, for a goal c with right side c n. -/
theorem goal_bound {A R y : Value} {n m f : Nat} {a : Nat → Nat → Int} {s : Nat → Sign} {c : Nat → Int} {x : Nat → Rat}
    (ha : ∀ i, i < m → Numbers A⟦i⟧ (n + 1) (a i) ∧ SignIs R⟦i⟧ (s i))
    (hall : ∀ i, i < m → Allows R⟦i⟧ y⟦i⟧) (hc : ∀ j, j < n → col A y m j = c j)
    (hr : col A y m n < c n ∨ col A y m n = c n ∧ 1 < f + nsum m fun i => gain R⟦i⟧ y⟦i⟧) (hx : SolvesRows n m a s x) :
    (sum n fun j => (c j : Rat) * x j) ≤ c n ∧ ((sum n fun j => (c j : Rat) * x j) = c n → 1 < f) := by
  have cols (j : Nat) (hj : j < n + 1) : ((col A y m j : Int) : Rat) = sum m fun i => (int y⟦i⟧ : Rat) * (a i j : Rat) := by
    rw [col, isum_rat]; exact sum_congr fun i hi => by rw [(numbers_int (ha i hi).1 hj).2, Rat.intCast_mul, Rat.mul_comm]
  have ⟨h1, h2⟩ := combined (y := fun i => (int y⟦i⟧ : Rat)) (c := fun j => (c j : Rat)) hx (fun i hi hs => by
    obtain ⟨t, ht, h0, _⟩ := hall i hi
    obtain ⟨v, hv⟩ := h0 (signIs_no (ha i hi).2 ht ▸ hs)
    show (0 : Rat) ≤ (int y⟦i⟧ : Rat)
    rw [hv]
    have : 0 ≤ int (.case ⟨"signed", 2⟩ 0 v) := by cases v <;> simp [int]
    exact_mod_cast this) (fun j hj => by rw [← cols j (by omega), hc j hj])
  rw [← cols n (Nat.lt_succ_self n)] at h1 h2
  rcases hr with hr | ⟨hr, hg⟩
  · have hr : ((col A y m n : Int) : Rat) < c n := by exact_mod_cast hr
    exact ⟨by grind, fun h => by grind⟩
  · rw [hr] at h1 h2
    refine ⟨h1, fun h => ?_⟩
    by_cases hp : 0 < nsum m fun i => gain R⟦i⟧ y⟦i⟧
    · obtain ⟨i, hi, hp⟩ := nsum_pos.1 hp
      have hs := (ha i hi).2
      have := h2 ⟨i, hi, by
        obtain ⟨w, hw⟩ := hs
        rw [hw] at hp
        cases h : s i <;> rw [h] at hp <;> simp [gain, Sign.no] at hp ⊢, by
        have : 0 < int y⟦i⟧ := by
          revert hp; unfold gain; split <;> omega
        exact_mod_cast this⟩
      grind
    · omega

/-! ## The three yeses, for every input, allowance and schedule -/

/-- The point w over d: its place j is `int w⟦j⟧ / d`. -/
def at_point (W : Value) (d : Nat) (j : Nat) : Rat := (int W⟦j⟧ : Rat) / d

theorem not_none {j} : Value.none ≠ .case ⟨"system", 3⟩ j (.tuple []) := by simp [Value.none, option]
theorem not_truth {i j v} : Value.case ⟨"truth", 2⟩ i v ≠ .case ⟨"system", 3⟩ j (.tuple []) := by simp

/-- What a checked point gives. -/
theorem point_solves {A R : List Value} {N W D e : Value} (hR : R.length = A.length)
    (hw : Is Yes (program.value 10 [.tuple A, (primEvent .add N (.nat 1)).2, .nat A.length]))
    (h : Is Yes (program.value 11 [.tuple A, .tuple R, N, .nat A.length, W, D])) :
    ∃ n d, N = .nat n ∧ D = .nat d ∧ 0 < d ∧ (∃ ws, W = .tuple ws ∧ ws.length = n) ∧ (0 < A.length → ∀ j, j < n → IsNum W⟦j⟧) ∧
      Asks (.tuple [.nat n, .tuple A, .tuple R, e]) n A.length (fun i j => int (Value.tuple A)⟦i⟧⟦j⟧) (fun i => signAt (Value.tuple R)⟦i⟧) e ∧
      SolvesRows n A.length (fun i j => int (Value.tuple A)⟦i⟧⟦j⟧) (fun i => signAt (Value.tuple R)⟦i⟧) (at_point W d) := by
  obtain ⟨ws, d, rfl, rfl, rfl, hd, h⟩ := point_yes.1 h
  have hask := asks_of (e := e) hR hw (fun i hi j hj =>
    if e : j = ws.length then e ▸ (h i hi).1 else ((h i hi).2.1 j (by omega)).1) fun i hi => (h i hi).2.2.imp fun _ h => h.1
  have read : 0 < A.length → ∀ j, j < ws.length → IsNum (Value.tuple ws)⟦j⟧ := fun hm j hj => ((h 0 hm).2.1 j hj).2
  refine ⟨_, d, rfl, rfl, hd, ⟨ws, rfl, rfl⟩, read, hask, fun i hi => ?_⟩
  obtain ⟨A', R', e1, _, _, ha⟩ := hask
  cases e1
  exact (rowOk_iff hd (ha i hi).1 (ha i hi).2 (numbers_self rfl (read (by omega)))).1 (h i hi)

/-- `system.0`: the input asks about rows, its evidence names a point, and the point solves them all. (If there is no row, the places of the point were
not looked at, and `at_point` reads a place that holds no number as 0.) -/
theorem solution_value (h : program.value 12 [x] = some solution) : ∃ n m a s W d, 0 < d ∧ (∃ ws, W = .tuple ws ∧ ws.length = n) ∧
    (0 < m → ∀ j, j < n → IsNum W⟦j⟧) ∧ Asks x n m a s (.case ⟨"evidence", 3⟩ 0 (.tuple [W, .nat d])) ∧ SolvesRows n m a s (at_point W d) := by
  obtain ⟨N, A, R, e, rfl, hR, hw, h⟩ := (main_is (S := (· = solution)) not_none fun _ => not_truth).1 ⟨_, h, rfl⟩
  rcases h with ⟨W, D, rfl, h, _⟩ | ⟨_, _, _, _, h⟩ | ⟨_, _, _, _, _, _, _, _, _, _, _, h⟩
  · obtain ⟨n, d, rfl, rfl, hd, hW, hr, hask, hs⟩ := point_solves (e := .case ⟨"evidence", 3⟩ 0 (.tuple [W, D])) hR hw h
    exact ⟨n, _, _, _, W, d, hd, hW, hr, hask, hs⟩
  · simp [noSolution, solution] at h
  · simp [largest, solution] at h

/-- `system.1`: the input asks about rows, and no fractions solve them all. -/
theorem noSolution_value (h : program.value 12 [x] = some noSolution) : ∃ n m a s Y, Asks x n m a s (.case ⟨"evidence", 3⟩ 1 Y) ∧
    ¬ ∃ x, SolvesRows n m a s x := by
  obtain ⟨N, A, R, e, rfl, hR, hw, h⟩ := (main_is (S := (· = noSolution)) not_none fun _ => not_truth).1 ⟨_, h, rfl⟩
  rcases h with ⟨_, _, _, _, h⟩ | ⟨ys, rfl, hy, h, _⟩ | ⟨_, _, _, _, _, _, _, _, _, _, _, h⟩
  · simp [noSolution, solution] at h
  · have hm : 0 < A.length := by
      refine Nat.pos_of_ne_zero fun h0 => ?_
      rw [h0] at h; exact refutes_no_rows h
    obtain ⟨n, rfl⟩ : ∃ n, N = .nat n := by
      obtain ⟨m, hm⟩ : ∃ m, A.length = m + 1 := ⟨A.length - 1, by omega⟩
      rw [hm] at hw; obtain ⟨_, hw⟩ := wide_nat hw; obtain ⟨n, _, hn, _⟩ := add_is.1 hw; exact ⟨n, hn⟩
    obtain ⟨f, hf, _, hall, hc, _, hcell, hr⟩ := (refutes_yes no_goal).1 h
    cases hf
    have hask := asks_of (e := .case ⟨"evidence", 3⟩ 1 (.tuple ys)) hR hw (fun i hi j hj =>
      if e : j = n then e ▸ (hcell i hi).1 else ((hc j (by omega)).2.1 i hi).1) fun i hi => (hall i hi).imp fun _ h => h.1
    refine ⟨n, _, _, _, _, hask, fun ⟨z, hz⟩ => ?_⟩
    obtain ⟨A', R', e1, _, _, ha⟩ := hask
    cases e1
    have ⟨_, h2⟩ := goal_bound (f := 1) ha hall (fun j hj => (hc j hj).2.2) hr hz
    have := h2 (by rw [sum_zero fun _ _ => by grind]; rfl)
    omega
  · simp [largest, noSolution] at h

/-- `system.2`: the input asks about rows, its evidence names a goal g and a point; the point solves the rows, there g 0 · x 0 + … + g (n-1) · x (n-1)
is g n, and no solution of the rows makes it larger. -/
theorem largest_value (h : program.value 12 [x] = some largest) : ∃ n m a s G g K Y W d, 0 < d ∧ Numbers G (n + 1) g ∧ (∃ ws, W = .tuple ws ∧ ws.length = n) ∧
    (∀ j, j < n → IsNum W⟦j⟧) ∧ Asks x n m a s (.case ⟨"evidence", 3⟩ 2 (.tuple [G, K, Y, W, .nat d])) ∧ SolvesRows n m a s (at_point W d) ∧
    (sum n fun j => (g j : Rat) * at_point W d j) = g n ∧ ∀ z, SolvesRows n m a s z → (sum n fun j => (g j : Rat) * z j) ≤ g n := by
  obtain ⟨N, A, R, e, rfl, hR, hw, h⟩ := (main_is (S := (· = largest)) not_none fun _ => not_truth).1 ⟨_, h, rfl⟩
  rcases h with ⟨_, _, _, _, h⟩ | ⟨_, _, _, _, h⟩ | ⟨gs, K, ys, W, D, rfl, hg, hy, h1, h2, hh, _⟩
  · simp [largest, solution] at h
  · simp [largest, noSolution] at h
  · obtain ⟨n, d, rfl, rfl, hd, ⟨ws, rfl, hl⟩, _, hask, hs⟩ := point_solves (e := .case ⟨"evidence", 3⟩ 2 (.tuple [.tuple gs, K, .tuple ys, W, D])) hR hw h1
    obtain ⟨d', e, hrow⟩ := row_yes.1 h2
    cases e
    injection hg with hg
    have hG : Numbers (.tuple gs) (n + 1) fun j => int (Value.tuple gs)⟦j⟧ :=
      numbers_self hg.symm fun j hj => if e : j = n then e ▸ hrow.1 else (hrow.2.1 j (by omega)).1
    have hW := fun j hj => (hrow.2.1 j hj).2
    have hat := (rowOk_iff (s := .eq) hd hG ⟨.tuple [], rfl⟩ (numbers_self hl hW)).1 hrow
    refine ⟨n, _, _, _, _, _, K, _, _, d, hd, hG, ⟨ws, rfl, hl⟩, hW, hask, hs, hat, fun z hz => ?_⟩
    obtain ⟨f, hf, _, hall, hc, ⟨_, k, rfl⟩, _, hr⟩ := (refutes_yes a_goal).1 hh
    obtain ⟨A', R', e1, _, _, ha⟩ := hask
    cases e1; cases hf
    have scale (z : Nat → Rat) : (sum n fun j => ((int (Value.tuple gs)⟦j⟧ * (k : Int) : Int) : Rat) * z j) = k * sum n fun j => (int (Value.tuple gs)⟦j⟧ : Rat) * z j := by
      rw [← sum_mul]; exact sum_congr fun j _ => by rw [Rat.intCast_mul, Rat.intCast_natCast]; grind
    have ⟨h1, h2⟩ := goal_bound ha hall (fun j hj => (hc j hj).2.2) hr hz
    have ⟨_, h3⟩ := goal_bound ha hall (fun j hj => (hc j hj).2.2) hr hs
    simp only at h1 h2 h3
    rw [scale, Rat.intCast_mul, Rat.intCast_natCast] at h1 h2 h3
    have hk : 0 < k := by
      have hat : (sum n fun j => (int (Value.tuple gs)⟦j⟧ : Rat) * at_point (.tuple ws) d j) = int (Value.tuple gs)⟦n⟧ := hat
      have := h3 (by rw [hat, Rat.mul_comm]); omega
    refine Rat.not_lt.1 fun hn => ?_
    have := Rat.mul_lt_mul_of_pos_left hn (nat_pos hk)
    grind

/-- The three together, about runs. -/
theorem inequalitiesRun (h : Runs program σ x k o) :
    (o.result = .returned solution → ∃ n m a s W d, 0 < d ∧ (∃ ws, W = .tuple ws ∧ ws.length = n) ∧ (0 < m → ∀ j, j < n → IsNum W⟦j⟧) ∧
      Asks x n m a s (.case ⟨"evidence", 3⟩ 0 (.tuple [W, .nat d])) ∧ SolvesRows n m a s (at_point W d)) ∧
    (o.result = .returned noSolution → ∃ n m a s Y, Asks x n m a s (.case ⟨"evidence", 3⟩ 1 Y) ∧ ¬ ∃ z, SolvesRows n m a s z) ∧
    (o.result = .returned largest → ∃ n m a s G g K Y W d, 0 < d ∧ Numbers G (n + 1) g ∧ (∃ ws, W = .tuple ws ∧ ws.length = n) ∧ (∀ j, j < n → IsNum W⟦j⟧) ∧
      Asks x n m a s (.case ⟨"evidence", 3⟩ 2 (.tuple [G, K, Y, W, .nat d])) ∧ SolvesRows n m a s (at_point W d) ∧
      (sum n fun j => (g j : Rat) * at_point W d j) = g n ∧ ∀ z, SolvesRows n m a s z → (sum n fun j => (g j : Rat) * z j) ≤ g n) :=
  ⟨fun hr => solution_value (value_of_run h hr), fun hr => noSolution_value (value_of_run h hr), fun hr => largest_value (value_of_run h hr)⟩
end LoomE4.Inequalities
