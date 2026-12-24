import Shelf4.Inequalities.Steps
/-
When the checks of program 24 say yes, for inputs of any kind.
-/
namespace LoomE4.Inequalities

/-- The number of the case that stands for a sign. -/
def Sign.no : Sign → Nat
  | .le => 0
  | .lt => 1
  | .eq => 2
/-- What the sign says of two whole numbers. -/
def Sign.int : Sign → Int → Int → Prop
  | .le, p, q => p ≤ q
  | .lt, p, q => p < q
  | .eq, p, q => p = q
/-- The value v is the sign s: `relation.0` is ≤, `relation.1` is <, `relation.2` is =; the payload doesn't matter. -/
def SignIs (v : Value) (s : Sign) : Prop := ∃ w, v = .case ⟨"relation", 3⟩ s.no w

theorem pair_first {z w} (h : Pair2 z w) : ∃ p q : Nat, w⟦0⟧ = .nat p ∧ w⟦1⟧ = .nat q ∧ (p : Int) - q = z := by
  obtain ⟨p, q, rfl, h⟩ := h; exact ⟨p, q, rfl, rfl, h⟩
theorem two_of {z o} (h : Is (Pair2 z) o) : Is Two o := by
  obtain ⟨w, h, h'⟩ := h; obtain ⟨p, q, h1, h2, _⟩ := pair_first h'; exact ⟨w, h, p, q, h1, h2⟩

theorem fits_yes {R P Q : Value} : Is Yes (program.value 3 [R, P, Q]) ↔ ∃ s p q, SignIs R s ∧ P = .nat p ∧ Q = .nat q ∧ s.int p q := by
  rw [value_plain (e := fitsBody) rfl rfl, fitsBody]; reads
  rw [is_onCase not_yes_none]
  constructor
  · rintro ⟨j, v, rfl, h⟩
    split at h
    · subst_vars; simp only [is_cmp not_yes_none, is_some, yes_yes, not_yes_no, and_true, and_false, or_false] at h
      obtain ⟨p, q, rfl, rfl, hh⟩ := h; exact ⟨.le, p, q, ⟨v, rfl⟩, rfl, rfl, by simp only [Sign.int]; omega⟩
    · split at h
      · subst_vars; simp only [is_cmp not_yes_none, is_some, yes_yes, not_yes_no, and_true, and_false, or_false] at h
        obtain ⟨p, q, rfl, rfl, hh⟩ := h; exact ⟨.lt, p, q, ⟨v, rfl⟩, rfl, rfl, by simp only [Sign.int]; omega⟩
      · split at h
        · subst_vars; simp only [is_cmp not_yes_none, is_some, yes_yes, not_yes_no, and_true, and_false, or_false, false_or] at h
          obtain ⟨p, q, rfl, rfl, hh⟩ := h; exact ⟨.eq, p, q, ⟨v, rfl⟩, rfl, rfl, by simp only [Sign.int]; omega⟩
        · exact absurd h is_none
  · rintro ⟨s, p, q, ⟨v, rfl⟩, rfl, rfl, h⟩
    refine ⟨s.no, v, rfl, ?_⟩
    cases s <;> simp only [Sign.no, Sign.int] at h ⊢ <;> simp [is_cmp not_yes_none, is_some, yes_yes, not_yes_no] <;> omega

/-- Row r of n numbers and a right side holds for the numbers x over d. -/
def RowOk (r R x : Value) (n : Nat) (d : Nat) : Prop :=
  IsNum r⟦n⟧ ∧ (∀ j, j < n → IsNum r⟦j⟧ ∧ IsNum x⟦j⟧) ∧ ∃ s, SignIs R s ∧ s.int (isum n fun j => int r⟦j⟧ * int x⟦j⟧) (int r⟦n⟧ * d)

theorem Sign.int_sub {s : Sign} {p q p' q' : Int} (h : p - q = p' - q') : s.int p q ↔ s.int p' q' := by
  cases s <;> simp only [Sign.int] <;> omega

theorem row_yes {r R x D : Value} {n : Nat} : Is Yes (program.value 4 [r, R, x, .nat n, D]) ↔ ∃ d, D = .nat d ∧ RowOk r R x n d := by
  rw [value_plain (e := rowBody) rfl rfl, rowBody]; reads
  constructor
  · intro h
    obtain ⟨w, hw, h⟩ := is_bind.1 h
    obtain ⟨t, ht, h⟩ := is_bind.1 h
    obtain ⟨s, p, q, hs, hp, hq, hh⟩ := fits_yes.1 h
    obtain ⟨⟨m, k, hm, hk⟩, ha⟩ := along_two ⟨t, ht, p, q, hp, hq⟩
    obtain ⟨hb, d, rfl⟩ := minus_two ⟨w, hw, m, k, hm, hk⟩
    obtain ⟨w', hw', hz⟩ := minus_value (m := d) hb
    rw [hw] at hw'; cases hw'
    obtain ⟨m', k', hm', hk', hz⟩ := pair_first hz
    rw [hm'] at hm ht; rw [hk'] at hk ht; cases hm; cases hk
    obtain ⟨t', ht', hz'⟩ := along_value ha m k
    rw [ht] at ht'; cases ht'
    obtain ⟨p', q', hp', hq', hz'⟩ := pair_first hz'
    rw [hp'] at hp; rw [hq'] at hq; cases hp; cases hq
    exact ⟨d, rfl, hb, ha, s, hs, (Sign.int_sub (by omega)).1 hh⟩
  · rintro ⟨d, rfl, hb, ha, s, hs, h⟩
    obtain ⟨w, hw, hz⟩ := minus_value (m := d) hb
    obtain ⟨m, k, hm, hk, hz⟩ := pair_first hz
    obtain ⟨t, ht, hz'⟩ := along_value ha m k
    obtain ⟨p, q, hp, hq, hz'⟩ := pair_first hz'
    refine is_bind.2 ⟨w, hw, is_bind.2 ⟨t, by rw [hm, hk]; exact ht, fits_yes.2 ⟨s, p, q, hs, hp, hq, (Sign.int_sub (by omega)).2 h⟩⟩⟩

theorem holds_yes {A R x N D : Value} {i : Nat} : Is Yes (program.value 5 [A, R, x, N, D, .nat i]) ↔ ∀ j, j < i → Is Yes (program.value 4 [A⟦j⟧, R⟦j⟧, x, N, D]) := by
  induction i with
  | zero => rw [value_plain (e := holdsBody) rfl rfl, holdsBody]; reads; rw [cmp_00]; exact ⟨fun _ _ h => by omega, fun _ => ⟨_, rfl, yes_yes⟩⟩
  | succ i ih =>
    rw [value_plain (e := holdsBody) rfl rfl, holdsBody]; reads
    rw [cmp_zero, sub_nat, Nat.add_sub_cancel, is_if not_yes_none, ih, is_some]
    simp only [not_yes_no, and_false, false_or]
    exact ⟨fun ⟨h, h'⟩ j hj => if e : j = i then e ▸ h else h' j (by omega), fun h => ⟨h i (by omega), fun j hj => h j (by omega)⟩⟩

/-! ## Signs of the multipliers -/

/-- Row R allows the multiplier y: a row with ≤ or < only one written as `signed.0`, a row with < only a natural there. -/
def Allows (R y : Value) : Prop := ∃ s, SignIs R s ∧ (s ≠ .eq → ∃ v, y = .case ⟨"signed", 2⟩ 0 v) ∧ (s = .lt → ∃ u, y = .case ⟨"signed", 2⟩ 0 (.nat u))
/-- What a row adds to the count of the rows with <. -/
def gain (R y : Value) : Nat := match R with
  | .case _ 1 _ => (int y).toNat
  | _ => 0
def nsum (n : Nat) (f : Nat → Nat) : Nat := match n with
  | 0 => 0
  | n + 1 => nsum n f + f n
theorem nsum_pos {n f} : 0 < nsum n f ↔ ∃ i, i < n ∧ 0 < f i := by
  induction n with
  | zero => simp [nsum]
  | succ n ih =>
    rw [nsum]
    constructor
    · intro h
      by_cases h' : 0 < f n
      · exact ⟨n, by omega, h'⟩
      · obtain ⟨i, hi, h⟩ := ih.1 (by omega); exact ⟨i, by omega, h⟩
    · rintro ⟨i, hi, h⟩
      by_cases e : i = n
      · subst e; omega
      · have := ih.2 ⟨i, by omega, h⟩; omega

/-- A natural above 0. -/
def Pos (w : Value) : Prop := ∃ t, w = .nat (t + 1)
theorem not_pos_none : ¬ Pos .none := by simp [Pos, Value.none, option]
theorem not_pos_zero : ¬ Pos (.nat 0) := by simp [Pos]

theorem signs_step {R y T : Value} {i : Nat} : program.value 6 [R, y, .nat (i + 1), T] =
    onCase ⟨"relation", 3⟩ R⟦i⟧ fun _ j =>
      if 0 = j then onCase ⟨"signed", 2⟩ y⟦i⟧ fun _ j => if 0 = j then program.value 6 [R, y, .nat i, T] else if 1 = j then some (.nat 0) else none
      else if 1 = j then onCase ⟨"signed", 2⟩ y⟦i⟧ fun v j => if 0 = j then program.value 6 [R, y, .nat i, (primEvent .add T v).2] else if 1 = j then some (.nat 0) else none
      else if 2 = j then program.value 6 [R, y, .nat i, T] else none := by
  rw [value_plain (e := signsBody) rfl rfl, signsBody]; reads
  rw [cmp_zero, sub_nat, Nat.add_sub_cancel]
theorem signs_end {R y T : Value} : program.value 6 [R, y, .nat 0, T] = some T := by
  rw [value_plain (e := signsBody) rfl rfl, signsBody]; reads; rw [cmp_00]

theorem signs_pos {R y T : Value} {i : Nat} (h : Is Pos (program.value 6 [R, y, .nat i, T])) :
    (∃ t, T = .nat t) ∧ ∀ j, j < i → Allows R⟦j⟧ y⟦j⟧ := by
  induction i generalizing T with
  | zero => rw [signs_end, is_some] at h; obtain ⟨t, rfl⟩ := h; exact ⟨⟨_, rfl⟩, fun _ h => by omega⟩
  | succ i ih =>
    rw [signs_step, is_onCase not_pos_none] at h
    obtain ⟨j, v, hR, h⟩ := h
    have all {T'} (h : Is Pos (program.value 6 [R, y, .nat i, T'])) (hi : Allows R⟦i⟧ y⟦i⟧) : ∀ j, j < i + 1 → Allows R⟦j⟧ y⟦j⟧ :=
      fun j hj => if e : j = i then e ▸ hi else (ih h).2 j (by omega)
    split at h
    · subst_vars; rw [is_onCase not_pos_none] at h; obtain ⟨k, u, hy, h⟩ := h
      split at h
      · subst_vars; exact ⟨(ih h).1, all h ⟨.le, ⟨v, hR⟩, fun _ => ⟨u, hy⟩, fun h => by cases h⟩⟩
      · split at h
        · exact absurd (is_some.1 h) not_pos_zero
        · exact absurd h is_none
    · split at h
      · subst_vars; rw [is_onCase not_pos_none] at h; obtain ⟨k, u, hy, h⟩ := h
        split at h
        · subst_vars
          obtain ⟨t, ht⟩ := (ih h).1
          obtain ⟨a, b, rfl, rfl, _⟩ := add_is.1 ht
          exact ⟨⟨a, rfl⟩, all h ⟨.lt, ⟨v, hR⟩, fun _ => ⟨_, hy⟩, fun _ => ⟨b, hy⟩⟩⟩
        · split at h
          · exact absurd (is_some.1 h) not_pos_zero
          · exact absurd h is_none
      · split at h
        · subst_vars; exact ⟨(ih h).1, all h ⟨.eq, ⟨v, hR⟩, fun h => absurd rfl h, fun h => by cases h⟩⟩
        · exact absurd h is_none
theorem signs_value {R y : Value} {i : Nat} (h : ∀ j, j < i → Allows R⟦j⟧ y⟦j⟧) (t : Nat) :
    program.value 6 [R, y, .nat i, .nat t] = some (.nat (t + nsum i fun j => gain R⟦j⟧ y⟦j⟧)) := by
  induction i generalizing t with
  | zero => rw [signs_end]; simp [nsum]
  | succ i ih =>
    have ih := ih fun j hj => h j (by omega)
    obtain ⟨s, ⟨v, hR⟩, h0, h1⟩ := h i (by omega)
    rw [signs_step, nsum, hR]
    cases s
    · obtain ⟨u, hy⟩ := h0 (by simp)
      rw [hy]; simp [onCase, Sign.no, ih, gain]
    · obtain ⟨u, hy⟩ := h1 rfl
      rw [hy]; simp [onCase, Sign.no, add_nat, ih, gain, int]; omega
    · simp [onCase, Sign.no, ih, gain]

/-! ## The sums of the columns -/

/-- The goal g begins column j with − c j; `N j` says that this can be computed. -/
def Begins (g : Value) (N : Nat → Prop) (c : Nat → Int) : Prop :=
  ∀ j, (Is Two (program.value 7 [g, .nat j]) → N j) ∧ (N j → Is (Pair2 (-(c j))) (program.value 7 [g, .nat j]))

theorem no_goal {v : Value} : Begins (.case ⟨"option", 2⟩ 0 v) (fun _ => True) fun _ => 0 := fun j => by
  rw [value_plain (e := startBody) rfl rfl, startBody]; reads
  exact ⟨fun _ => trivial, fun _ => ⟨_, rfl, 0, 0, rfl, rfl⟩⟩
theorem a_goal {G K : Value} : Begins (.case ⟨"option", 2⟩ 1 (.tuple [G, K])) (fun j => IsNum G⟦j⟧ ∧ ∃ k, K = .nat k)
    fun j => int G⟦j⟧ * (match K with | .nat k => (k : Int) | _ => 0) := fun j => by
  have e : program.value 7 [.case ⟨"option", 2⟩ 1 (.tuple [G, K]), .nat j] = program.value 0 [G⟦j⟧, K] := by
    rw [value_plain (e := startBody) rfl rfl, startBody]; reads; rfl
  rw [e]
  exact ⟨minus_two, fun ⟨h, k, hk⟩ => by subst hk; exact minus_value h⟩

/-- Column j of the first m rows can be added up, each row y times. -/
def Cells (A y : Value) (m j : Nat) : Prop := ∀ i, i < m → IsNum A⟦i⟧⟦j⟧ ∧ IsNum y⟦i⟧
def col (A y : Value) (m j : Nat) : Int := isum m fun i => int A⟦i⟧⟦j⟧ * int y⟦i⟧

theorem column {A y g : Value} {N c} (hg : Begins g N c) {m j : Nat} {a b d : Option Value} {S : Value → Prop} (hS : ¬ S .none) :
    Is S ((program.value 7 [g, .nat j]).bind fun s => (program.value 2 [A, y, .nat j, .nat m, s⟦0⟧, s⟦1⟧]).bind fun t => cmp t⟦0⟧ t⟦1⟧ a b d) ↔
      N j ∧ Cells A y m j ∧ (col A y m j < c j ∧ Is S a ∨ col A y m j = c j ∧ Is S b ∨ c j < col A y m j ∧ Is S d) := by
  constructor
  · intro h
    obtain ⟨s, hs, h⟩ := is_bind.1 h
    obtain ⟨t, ht, h⟩ := is_bind.1 h
    obtain ⟨m', n', hm, hn, hh⟩ := (is_cmp hS).1 h
    obtain ⟨⟨p, q, hp, hq⟩, ha⟩ := down_two ⟨t, ht, m', n', hm, hn⟩
    have hN := (hg j).1 ⟨s, hs, p, q, hp, hq⟩
    obtain ⟨s', hs', hz⟩ := (hg j).2 hN
    rw [hs] at hs'; cases hs'
    obtain ⟨p', q', hp', hq', hz⟩ := pair_first hz
    rw [hp', hq'] at ht
    obtain ⟨t', ht', hz'⟩ := down_value ha p' q'
    rw [ht] at ht'; cases ht'
    obtain ⟨m, n, hm', hn', hz'⟩ := pair_first hz'
    rw [hm'] at hm; rw [hn'] at hn; cases hm; cases hn
    refine ⟨hN, ha, ?_⟩
    unfold col
    rcases hh with ⟨h1, h2⟩ | ⟨h1, h2⟩ | ⟨h1, h2⟩
    · exact .inl ⟨by omega, h2⟩
    · exact .inr (.inl ⟨by omega, h2⟩)
    · exact .inr (.inr ⟨by omega, h2⟩)
  · rintro ⟨hN, ha, hh⟩
    obtain ⟨s, hs, hz'⟩ := (hg j).2 hN
    obtain ⟨p, q, hp, hq, hz'⟩ := pair_first hz'
    obtain ⟨t', ht', hz''⟩ := down_value ha p q
    obtain ⟨m', n', hm', hn', hz''⟩ := pair_first hz''
    have e : (m' : Int) - n' = col A y m j - c j := by rw [col]; omega
    refine is_bind.2 ⟨s, hs, is_bind.2 ⟨t', by rw [hp, hq]; exact ht', (is_cmp hS).2 ⟨m', n', hm', hn', ?_⟩⟩⟩
    rcases hh with ⟨h1, h2⟩ | ⟨h1, h2⟩ | ⟨h1, h2⟩
    · exact .inl ⟨by omega, h2⟩
    · exact .inr (.inl ⟨by omega, h2⟩)
    · exact .inr (.inr ⟨by omega, h2⟩)

theorem cancel_yes {A y g : Value} {N c} (hg : Begins g N c) {m i : Nat} :
    Is Yes (program.value 8 [A, y, g, .nat m, .nat i]) ↔ ∀ j, j < i → N j ∧ Cells A y m j ∧ col A y m j = c j := by
  induction i with
  | zero => rw [value_plain (e := cancelBody) rfl rfl, cancelBody]; reads; rw [cmp_00]; exact ⟨fun _ _ h => by omega, fun _ => ⟨_, rfl, yes_yes⟩⟩
  | succ i ih =>
    rw [value_plain (e := cancelBody) rfl rfl, cancelBody]; reads
    rw [cmp_zero, sub_nat, Nat.add_sub_cancel, column hg not_yes_none, ih, is_some]
    simp only [not_yes_no, and_false, false_or, or_false]
    exact ⟨fun ⟨h1, h2, h3, h'⟩ j hj => if e : j = i then e ▸ ⟨h1, h2, h3⟩ else h' j (by omega),
      fun h => ⟨(h i (by omega)).1, (h i (by omega)).2.1, (h i (by omega)).2.2, fun j hj => h j (by omega)⟩⟩

/-- When the rows, each y times, refute that something is better than the goal. -/
theorem refutes_yes {A R y g F : Value} {N c} (hg : Begins g N c) {n m : Nat} :
    Is Yes (program.value 9 [A, R, y, .nat n, .nat m, g, F]) ↔ ∃ f, F = .nat f ∧ 0 < f + (nsum m fun i => gain R⟦i⟧ y⟦i⟧) ∧
      (∀ i, i < m → Allows R⟦i⟧ y⟦i⟧) ∧ (∀ j, j < n → N j ∧ Cells A y m j ∧ col A y m j = c j) ∧ N n ∧ Cells A y m n ∧
      (col A y m n < c n ∨ col A y m n = c n ∧ 1 < f + nsum m fun i => gain R⟦i⟧ y⟦i⟧) := by
  rw [value_plain (e := refutesBody) rfl rfl, refutesBody]; reads
  have body (t : Value) : Is Yes (cmp t (.nat 0) (some (.case ⟨"truth", 2⟩ 0 (.tuple []))) (some (.case ⟨"truth", 2⟩ 0 (.tuple [])))
      ((program.value 7 [g, .nat n]).bind fun s => (program.value 2 [A, y, .nat n, .nat m, s⟦0⟧, s⟦1⟧]).bind fun u => cmp u⟦0⟧ u⟦1⟧
        (program.value 8 [A, y, g, .nat m, .nat n]) (cmp t (.nat 1) (some (.case ⟨"truth", 2⟩ 0 (.tuple []))) (some (.case ⟨"truth", 2⟩ 0 (.tuple [])))
          (program.value 8 [A, y, g, .nat m, .nat n])) (some (.case ⟨"truth", 2⟩ 0 (.tuple []))))) ↔
      ∃ k, t = .nat k ∧ 0 < k ∧ (∀ j, j < n → N j ∧ Cells A y m j ∧ col A y m j = c j) ∧ N n ∧ Cells A y m n ∧ (col A y m n < c n ∨ col A y m n = c n ∧ 1 < k) := by
    simp only [is_cmp not_yes_none, column hg not_yes_none, cancel_yes hg, is_some, not_yes_no, and_false, false_or, or_false]
    constructor
    · rintro ⟨k, _, rfl, h0, hk, h1, h2, h3⟩; cases h0
      rcases h3 with ⟨h3, h4⟩ | ⟨h3, k', _, hk', h5, hk1, h4⟩
      · exact ⟨k, rfl, hk, h4, h1, h2, .inl h3⟩
      · cases hk'; cases h5; exact ⟨k, rfl, hk, h4, h1, h2, .inr ⟨h3, hk1⟩⟩
    · rintro ⟨k, rfl, hk, h4, h1, h2, h3⟩
      refine ⟨k, 0, rfl, rfl, hk, h1, h2, ?_⟩
      rcases h3 with h3 | ⟨h3, h5⟩
      · exact .inl ⟨h3, h4⟩
      · exact .inr ⟨h3, k, 1, rfl, rfl, h5, h4⟩
  rw [is_bind]
  constructor
  · rintro ⟨w, hw, h⟩
    obtain ⟨k, rfl, hk, h1⟩ := (body w).1 h
    obtain ⟨⟨f, rfl⟩, ha⟩ := signs_pos ⟨_, hw, k - 1, by rw [Nat.sub_add_cancel hk]⟩
    rw [signs_value ha] at hw; cases hw
    exact ⟨f, rfl, hk, ha, h1⟩
  · rintro ⟨f, rfl, hk, ha, h1⟩
    exact ⟨_, signs_value ha f, (body _).2 ⟨_, rfl, hk, h1⟩⟩

theorem wide_yes {A : Value} {W i : Nat} : Is Yes (program.value 10 [A, .nat W, .nat i]) ↔ ∀ j, j < i → ∃ vs, A⟦j⟧ = .tuple vs ∧ vs.length = W := by
  induction i with
  | zero => rw [value_plain (e := wideBody) rfl rfl, wideBody]; reads; rw [cmp_00]; exact ⟨fun _ _ h => by omega, fun _ => ⟨_, rfl, yes_yes⟩⟩
  | succ i ih =>
    rw [value_plain (e := wideBody) rfl rfl, wideBody]; reads
    rw [cmp_zero, sub_nat, Nat.add_sub_cancel, is_cmp not_yes_none, ih, is_some]
    simp only [not_yes_no, and_false, false_or, or_false]
    constructor
    · rintro ⟨_, _, hl, hW, rfl, h⟩ j hj; cases hW
      exact if e : j = i then e ▸ length_nat.1 hl else h j (by omega)
    · intro h; exact ⟨W, W, length_nat.2 (h i (by omega)), rfl, rfl, fun j hj => h j (by omega)⟩

theorem point_yes {A R N w D : Value} {m : Nat} : Is Yes (program.value 11 [A, R, N, .nat m, w, D]) ↔
    ∃ ws d, w = .tuple ws ∧ N = .nat ws.length ∧ D = .nat d ∧ 0 < d ∧ ∀ i, i < m → RowOk A⟦i⟧ R⟦i⟧ w ws.length d := by
  rw [value_plain (e := pointBody) rfl rfl, pointBody]; reads
  simp only [is_cmp not_yes_none, is_some, not_yes_no, and_false, false_or, or_false, holds_yes]
  constructor
  · rintro ⟨n, _, hw, rfl, rfl, d, _, rfl, h0, hd, h⟩; cases h0
    obtain ⟨ws, rfl, rfl⟩ := length_nat.1 hw
    refine ⟨ws, d, rfl, rfl, rfl, hd, fun i hi => ?_⟩
    obtain ⟨d', e, h⟩ := row_yes.1 (h i hi); cases e; exact h
  · rintro ⟨ws, d, rfl, rfl, rfl, hd, h⟩
    exact ⟨ws.length, _, rfl, rfl, rfl, d, 0, rfl, rfl, hd, fun i hi => row_yes.2 ⟨d, rfl, h i hi⟩⟩
end LoomE4.Inequalities
