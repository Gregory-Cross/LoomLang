import Shelf4.Inequalities.Checks
/-
What the three yeses of program 24 mean, for every input, and that there always is evidence for one of them.
-/
namespace LoomE4.Inequalities

/-- v is a tuple of n numbers with signs, and they stand for w 0, …, w (n-1). -/
def Numbers (v : Value) (n : Nat) (w : Nat → Int) : Prop := ∃ vs, v = .tuple vs ∧ vs.length = n ∧ ∀ j, j < n → IsNum v⟦j⟧ ∧ int v⟦j⟧ = w j

/-- The input x asks about m rows in n unknowns, row i being a i 0 · x 0 + … + a i (n-1) · x (n-1), then the sign s i, then a i n; `e` is its evidence. -/
def Asks (x : Value) (n m : Nat) (a : Nat → Nat → Int) (s : Nat → Sign) (e : Value) : Prop :=
  ∃ A R, x = .tuple [.nat n, .tuple A, .tuple R, e] ∧ A.length = m ∧ R.length = m ∧
    ∀ i, i < m → Numbers (Value.tuple A)⟦i⟧ (n + 1) (a i) ∧ SignIs (Value.tuple R)⟦i⟧ (s i)

/-- x solves the m rows of whole numbers. -/
def SolvesRows (n m : Nat) (a : Nat → Nat → Int) (s : Nat → Sign) (x : Nat → Rat) : Prop :=
  Solves m n (fun i j => (a i j : Rat)) s (fun i => (a i n : Rat)) x

def solution : Value := .case ⟨"system", 3⟩ 0 (.tuple [])
def noSolution : Value := .case ⟨"system", 3⟩ 1 (.tuple [])
def largest : Value := .case ⟨"system", 3⟩ 2 (.tuple [])

/-! ## From the program's sums to fractions -/

theorem numbers_int {v n w} (h : Numbers v n w) {j} (hj : j < n) : IsNum v⟦j⟧ ∧ int v⟦j⟧ = w j := by
  obtain ⟨_, _, _, h⟩ := h; exact h j hj
theorem numbers_self {vs : List Value} {n : Nat} (hl : vs.length = n) (h : ∀ j, j < n → IsNum (Value.tuple vs)⟦j⟧) :
    Numbers (.tuple vs) n fun j => int (Value.tuple vs)⟦j⟧ := ⟨vs, rfl, hl, fun j hj => ⟨h j hj, rfl⟩⟩
theorem isum_congr {n f g} (h : ∀ j, j < n → f j = g j) : isum n f = isum n g := by
  induction n with
  | zero => rfl
  | succ n ih => rw [isum, isum, ih fun j hj => h j (by omega), h n (by omega)]

theorem nat_pos {d : Nat} (h : 0 < d) : (0 : Rat) < d := by exact_mod_cast h
theorem says_int {s : Sign} {p q : Int} : s.int p q ↔ s.says (p : Rat) (q : Rat) := by
  cases s <;> simp only [Sign.int, Sign.says] <;> norm_cast
theorem says_scaled {s : Sign} {u v d : Rat} (hd : 0 < d) : s.says (d * u) (d * v) ↔ s.says u v := by
  have e (a b : Rat) (h : 0 < b - a) : 0 < d * b - d * a := by have := Rat.mul_pos hd h; grind
  cases s <;> simp only [Sign.says]
  · exact ⟨fun h => Rat.not_lt.1 fun h' => by have := e v u (by grind); grind, fun h => Rat.mul_le_mul_of_nonneg_left h (Rat.le_of_lt hd)⟩
  · exact ⟨fun h => Rat.not_le.1 fun h' => by have := Rat.mul_le_mul_of_nonneg_left h' (Rat.le_of_lt hd); grind, fun h => Rat.mul_lt_mul_of_pos_left h hd⟩
  · exact ⟨fun h => by have := e u v; have := e v u; grind, fun h => by rw [h]⟩

/-- One row at w over d, in whole numbers and in fractions. -/
theorem row_says {s : Sign} {n d : Nat} {r w : Nat → Int} (hd : 0 < d) :
    s.int (isum n fun j => r j * w j) (r n * d) ↔ s.says (sum n fun j => (r j : Rat) * ((w j : Rat) / d)) (r n) := by
  have h0 : (d : Rat) ≠ 0 := by have := nat_pos hd; grind
  rw [says_int, isum_rat, ← says_scaled (v := (r n : Rat)) (nat_pos hd), ← sum_mul, Rat.intCast_mul, Rat.intCast_natCast]
  rw [show (r n : Rat) * (d : Rat) = d * (r n : Rat) from Rat.mul_comm _ _, sum_congr fun j _ => show (((r j * w j : Int)) : Rat) = d * ((r j : Rat) * ((w j : Rat) / d)) by
    rw [Rat.intCast_mul]; have : (w j : Rat) / d * d = w j := Rat.div_mul_cancel h0
    grind]

theorem rowOk_iff {r R x : Value} {n d : Nat} {a w : Nat → Int} {s : Sign} (hd : 0 < d) (hr : Numbers r (n + 1) a) (hR : SignIs R s) (hx : Numbers x n w) :
    RowOk r R x n d ↔ s.says (sum n fun j => (a j : Rat) * ((w j : Rat) / d)) (a n) := by
  rw [← row_says hd]
  have e : (isum n fun j => int r⟦j⟧ * int x⟦j⟧) = isum n fun j => a j * w j :=
    isum_congr fun j hj => by rw [(numbers_int hr (by omega)).2, (numbers_int hx hj).2]
  rw [RowOk, e, (numbers_int hr (Nat.lt_succ_self n)).2]
  constructor
  · rintro ⟨_, _, s', ⟨v, hv⟩, h⟩
    obtain ⟨v', hv'⟩ := hR
    rw [hv] at hv'; injection hv' with _ h' _
    have : s = s' := by cases s <;> cases s' <;> simp [Sign.no] at h' ⊢
    exact this ▸ h
  · exact fun h => ⟨(numbers_int hr (by omega)).1, fun j hj => ⟨(numbers_int hr (by omega)).1, (numbers_int hx hj).1⟩, s, hR, h⟩

/-! ## The whole program -/

theorem wide_nat {A W : Value} {i : Nat} (h : Is Yes (program.value 10 [A, W, .nat (i + 1)])) : ∃ w, W = .nat w := by
  revert h
  rw [value_plain (e := wideBody) rfl rfl, wideBody]; reads
  rw [cmp_zero, is_cmp not_yes_none]
  rintro ⟨_, w, _, rfl, _⟩; exact ⟨w, rfl⟩

def noGoal : Value := .case ⟨"option", 2⟩ 0 (.tuple [])
def goal (G K : Value) : Value := .case ⟨"option", 2⟩ 1 (.tuple [G, K])

/-- Without rows nothing is refuted, whatever n is. -/
theorem refutes_no_rows {A R y N : Value} : ¬ Is Yes (program.value 9 [A, R, y, N, .nat 0, noGoal, .nat 1]) := by
  have e : program.value 7 [noGoal, N] = some (.tuple [.nat 0, .nat 0]) := by rw [value_plain (e := startBody) rfl rfl, startBody]; reads; rfl
  rw [value_plain (e := refutesBody) rfl rfl, refutesBody]; reads
  rw [signs_end, Option.bind_some, e]
  simp only [Option.bind_some, down_end, get_first, get_second, cmp, Nat.lt_irrefl, ite_false, ite_true, is_some, not_yes_no, not_false_eq_true, Nat.one_ne_zero, Nat.not_lt_zero]

/-- What the entry returns, for answers S that are neither none nor `truth.0`. -/
theorem main_is {S : Value → Prop} (hS : ¬ S .none) (h0 : ∀ v, ¬ S (.case ⟨"truth", 2⟩ 0 v)) {x : Value} : Is S (program.value 12 [x]) ↔
    ∃ N A R e, x = .tuple [N, .tuple A, .tuple R, e] ∧ R.length = A.length ∧ Is Yes (program.value 10 [.tuple A, (primEvent .add N (.nat 1)).2, .nat A.length]) ∧
      ((∃ w d, e = .case ⟨"evidence", 3⟩ 0 (.tuple [w, d]) ∧ Is Yes (program.value 11 [.tuple A, .tuple R, N, .nat A.length, w, d]) ∧ S solution) ∨
       (∃ ys, e = .case ⟨"evidence", 3⟩ 1 (.tuple ys) ∧ ys.length = A.length ∧
          Is Yes (program.value 9 [.tuple A, .tuple R, .tuple ys, N, .nat A.length, noGoal, .nat 1]) ∧ S noSolution) ∨
       (∃ gs K ys w d, e = .case ⟨"evidence", 3⟩ 2 (.tuple [.tuple gs, K, .tuple ys, w, d]) ∧ (primEvent .add N (.nat 1)).2 = .nat gs.length ∧ ys.length = A.length ∧
          Is Yes (program.value 11 [.tuple A, .tuple R, N, .nat A.length, w, d]) ∧ Is Yes (program.value 4 [.tuple gs, .case ⟨"relation", 3⟩ 2 (.tuple []), w, N, d]) ∧
          Is Yes (program.value 9 [.tuple A, .tuple R, .tuple ys, N, .nat A.length, goal (.tuple gs) K, (primEvent .add (.nat 1) K).2]) ∧ S largest)) := by
  have five {vs : List Value} (h : vs.length = 5) : ∃ a b c d e, vs = [a, b, c, d, e] := by
    rcases vs with _ | ⟨a, _ | ⟨b, _ | ⟨c, _ | ⟨d, _ | ⟨e, _ | ⟨f, r⟩⟩⟩⟩⟩⟩ <;> simp at h ⊢
  have four {vs : List Value} (h : vs.length = 4) : ∃ a b c d, vs = [a, b, c, d] := by
    rcases vs with _ | ⟨a, _ | ⟨b, _ | ⟨c, _ | ⟨d, _ | ⟨e, r⟩⟩⟩⟩⟩ <;> simp at h ⊢
  have two {vs : List Value} (h : vs.length = 2) : ∃ a b, vs = [a, b] := by
    rcases vs with _ | ⟨a, _ | ⟨b, _ | ⟨c, r⟩⟩⟩ <;> simp at h ⊢
  rw [value_plain (e := mainBody) rfl rfl, mainBody]; reads
  simp only [is_cmp hS, is_if hS, is_some, h0, and_false, false_or, or_false, is_onCase hS]
  constructor
  · rintro ⟨k, _, hx, h4, rfl, _, m, hR, hA, rfl, hw, j, v, he, h⟩
    cases h4
    obtain ⟨xs, rfl, hx4⟩ := length_nat.1 hx
    obtain ⟨N, A, R, e, rfl⟩ := four hx4
    simp only [get_nat, List.getElem?_cons_zero, List.getElem?_cons_succ, Option.getD_some] at *
    obtain ⟨A, rfl, rfl⟩ := length_nat.1 hA
    obtain ⟨R, rfl, hRl⟩ := length_nat.1 hR
    subst he
    simp only [length_tuple] at hw h
    refine ⟨N, A, R, _, rfl, hRl, hw, ?_⟩
    split at h
    · subst_vars
      simp only [is_cmp hS, is_if hS, is_some, h0, and_false, false_or, or_false] at h
      obtain ⟨_, _, hv, h2, rfl, hh, hs⟩ := h; cases h2
      obtain ⟨vs, rfl, hvl⟩ := length_nat.1 hv
      obtain ⟨w, d, rfl⟩ := two hvl
      exact .inl ⟨w, d, rfl, hh, hs⟩
    · split at h
      · subst_vars
        simp only [is_cmp hS, is_if hS, is_some, h0, and_false, false_or, or_false] at h
        obtain ⟨_, _, hv, h2, rfl, hh, hs⟩ := h; cases h2
        obtain ⟨ys, rfl, hvl⟩ := length_nat.1 hv
        exact .inr (.inl ⟨ys, rfl, hvl, hh, hs⟩)
      · split at h
        · subst_vars
          simp only [is_cmp hS, is_if hS, is_some, h0, and_false, false_or, or_false] at h
          obtain ⟨_, _, hv, h2, rfl, hh⟩ := h; cases h2
          obtain ⟨vs, rfl, hvl⟩ := length_nat.1 hv
          obtain ⟨g, K, y, w, d, rfl⟩ := five hvl
          simp only [get_nat, List.getElem?_cons_zero, List.getElem?_cons_succ, Option.getD_some] at hh
          obtain ⟨l, _, hg, hn, rfl, l', _, hy, hm, rfl, h1, h2, h3, hs⟩ := hh
          obtain ⟨gs, rfl, rfl⟩ := length_nat.1 hg
          cases hm
          obtain ⟨ys, rfl, hyl⟩ := length_nat.1 hy
          exact .inr (.inr ⟨gs, K, ys, w, d, rfl, hn, hyl, h1, h2, h3, hs⟩)
        · exact absurd h is_none
  · rintro ⟨N, A, R, e, rfl, hR, hw, h⟩
    refine ⟨4, 4, rfl, rfl, rfl, A.length, A.length, by rw [← hR]; rfl, rfl, rfl, hw, ?_⟩
    rcases h with ⟨w, d, rfl, h, hs⟩ | ⟨ys, rfl, hy, h, hs⟩ | ⟨gs, K, ys, w, d, rfl, hg, hy, h1, h2, h3, hs⟩
    · refine ⟨0, _, rfl, ?_⟩
      simp only [is_cmp hS, is_if hS, is_some, h0, and_false, false_or, or_false, ite_true]
      exact ⟨2, 2, rfl, rfl, rfl, h, hs⟩
    · refine ⟨1, _, rfl, ?_⟩
      simp only [is_cmp hS, is_if hS, is_some, h0, and_false, false_or, or_false, ite_true, Nat.zero_ne_one, ite_false]
      exact ⟨A.length, A.length, by rw [← hy]; rfl, rfl, rfl, h, hs⟩
    · refine ⟨2, _, rfl, ?_⟩
      simp only [is_cmp hS, is_if hS, is_some, h0, and_false, false_or, or_false, ite_true, show ¬ 0 = 2 by omega, show ¬ 1 = 2 by omega, ite_false]
      exact ⟨5, 5, rfl, rfl, rfl, gs.length, gs.length, rfl, hg, rfl, A.length, A.length, by rw [← hy]; rfl, rfl, rfl, h1, h2, h3, hs⟩

end LoomE4.Inequalities
