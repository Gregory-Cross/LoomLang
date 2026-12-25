/-
Paying several steps at once, and when that is the same as paying them one by one. No library beyond Lean itself.
An event has a price (w, c). What is left is (W, C). One by one: work is asked first, then construction; a refused event pays nothing and ends the run.
Nothing here speaks of C, of a program or of Loom's price table: the events are a given list.
-/
namespace Pass

inductive Cause where | work | construction
deriving DecidableEq, Repr

/-- How a list of payments ends: all paid, with what is left; or stopped at event number `at` (from 0), its cause and the amount that is missing. -/
inductive End where
  | through (W C : Nat)
  | stop (at_ : Nat) (cause : Cause) (missing : Nat)
deriving DecidableEq, Repr

abbrev Price := Nat × Nat
def work : List Price → Nat | [] => 0 | e :: l => e.1 + work l
def cons : List Price → Nat | [] => 0 | e :: l => e.2 + cons l

/-- One by one, the first event having number i. -/
def run (i W C : Nat) : List Price → End
  | [] => .through W C
  | e :: l => if W < e.1 then .stop i .work (e.1 - W) else if C < e.2 then .stop i .construction (e.2 - C) else run (i + 1) (W - e.1) (C - e.2) l

/-- If the sums are there, every single payment is, and exactly the sums are gone. -/
theorem run_fits : ∀ l i W C, work l ≤ W → cons l ≤ C → run i W C l = .through (W - work l) (C - cons l)
  | [], i, W, C, _, _ => rfl
  | e :: l, i, W, C, h, k => by
    simp only [work, cons] at h k ⊢
    rw [run, ite_eq_right (by omega), ite_eq_right (by omega), run_fits l _ _ _ (by omega) (by omega)]
    congr 1 <;> omega

/-- If not, the run stops inside: at the first event that the sums up to it no longer cover. The place, the cause and the missing amount are given. -/
theorem run_short : ∀ l i W C, ¬ (work l ≤ W ∧ cons l ≤ C) → ∃ a e b, l = a ++ e :: b ∧ work a ≤ W ∧ cons a ≤ C ∧
    ((W < work a + e.1 ∧ run i W C l = .stop (i + a.length) .work (work a + e.1 - W)) ∨
     (work a + e.1 ≤ W ∧ C < cons a + e.2 ∧ run i W C l = .stop (i + a.length) .construction (cons a + e.2 - C)))
  | [], i, W, C, h => absurd ⟨Nat.zero_le _, Nat.zero_le _⟩ h
  | e :: l, i, W, C, h => by
    by_cases hw : W < e.1
    · exact ⟨[], e, l, rfl, Nat.zero_le _, Nat.zero_le _, .inl ⟨by simp [work]; omega, by simp [run, hw, work]⟩⟩
    by_cases hc : C < e.2
    · exact ⟨[], e, l, rfl, Nat.zero_le _, Nat.zero_le _, .inr ⟨by simp [work]; omega, by simp [cons]; omega, by simp [run, hw, hc, cons]⟩⟩
    obtain ⟨a, f, b, rfl, ha, ka, r⟩ := run_short l (i + 1) (W - e.1) (C - e.2) (by simp only [work, cons] at h; omega)
    refine ⟨e :: a, f, b, rfl, by simp only [work]; omega, by simp only [cons]; omega, ?_⟩
    simp only [run, ite_eq_right hw, ite_eq_right hc, work, cons, List.length_cons]
    rcases r with ⟨x, r⟩ | ⟨x, y, r⟩
    · refine .inl ⟨by omega, ?_⟩; rw [r]; congr 1 <;> omega
    · refine .inr ⟨by omega, by omega, ?_⟩; rw [r]; congr 1 <;> omega

/-- **The run goes through the whole list exactly if both sums are there, and then this is left.** -/
theorem through_iff (l i W C V D) : run i W C l = .through V D ↔ work l ≤ W ∧ cons l ≤ C ∧ V = W - work l ∧ D = C - cons l := by
  constructor
  · intro h
    by_cases k : work l ≤ W ∧ cons l ≤ C
    · rw [run_fits l i W C k.1 k.2] at h; injection h with a b; exact ⟨k.1, k.2, a.symm, b.symm⟩
    · obtain ⟨a, e, b, _, _, _, r⟩ := run_short l i W C k
      rcases r with ⟨_, r⟩ | ⟨_, _, r⟩ <;> rw [r] at h <;> cases h
  · rintro ⟨h, k, rfl, rfl⟩; exact run_fits l i W C h k

/-- What was paid before doesn't matter for what comes: a run through a then b. -/
theorem run_append (a b : List Price) (i W C) (h : work a ≤ W) (k : cons a ≤ C) :
    run i W C (a ++ b) = run (i + a.length) (W - work a) (C - cons a) b := by
  induction a generalizing i W C with
  | nil => rfl
  | cons e a ih =>
    simp only [work, cons] at h k
    simp only [List.cons_append, run, ite_eq_right (show ¬ W < e.1 by omega), ite_eq_right (show ¬ C < e.2 by omega), work, cons, List.length_cons]
    rw [ih _ _ _ (by omega) (by omega)]; congr 1 <;> omega

/-- One stretch paid at once; if a sum isn't there, the way back to its beginning. -/
def once (i W C : Nat) (l : List Price) : End :=
  if work l ≤ W ∧ cons l ≤ C then .through (W - work l) (C - cons l) else run i W C l

theorem once_right (i W C l) : once i W C l = run i W C l := by
  unfold once; split
  · next h => exact (run_fits l i W C h.1 h.2).symm
  · rfl

/-- A whole run, stretch after stretch. Each pays at once. The first that can't gives `none`: "begin again". -/
def fast (W C : Nat) : List (List Price) → Option (Nat × Nat)
  | [] => some (W, C)
  | l :: ls => if work l ≤ W ∧ cons l ≤ C then fast (W - work l) (C - cons l) ls else none

/-- The trial's program: the fast way, and if it gives up, the same run once more from its very beginning, one by one. -/
def program (W C : Nat) (ls : List (List Price)) : End :=
  match fast W C ls with | some (V, D) => .through V D | none => run 0 W C ls.flatten

/-- **It ends as the run one by one does: same end, same place, same cause, same missing amount, same rest.** -/
theorem program_right (W C ls) : program W C ls = run 0 W C ls.flatten := by
  have : ∀ ls i W C V D, fast W C ls = some (V, D) → run i W C ls.flatten = .through V D := by
    intro ls; induction ls with
    | nil => intro i W C V D h; simp only [fast, Option.some.injEq, Prod.mk.injEq] at h; simp [run, h.1, h.2]
    | cons l ls ih =>
      intro i W C V D h; simp only [fast] at h; split at h
      · next k => rw [List.flatten_cons, run_append _ _ _ _ _ k.1 k.2]; exact ih _ _ _ _ _ h
      · cases h
  unfold program; split
  · next V D h => exact (this ls 0 W C V D h).symm
  · rfl

/-- The fast way gives up only if the run one by one does stop. So the second run is never for nothing. -/
theorem gives_up (W C ls) (h : fast W C ls = none) : ∃ n k m, run 0 W C ls.flatten = .stop n k m := by
  have : ∀ ls i W C, fast W C ls = none → ∃ n k m, run i W C ls.flatten = .stop n k m := by
    intro ls; induction ls with
    | nil => intro i W C h; cases h
    | cons l ls ih =>
      intro i W C h; simp only [fast] at h; split at h
      · next k => rw [List.flatten_cons, run_append _ _ _ _ _ k.1 k.2]; exact ih _ _ _ h
      · next k =>
        obtain ⟨a, e, b, rfl, ha, ka, r⟩ := run_short l i W C k
        rw [List.flatten_cons, List.append_assoc, run_append _ _ _ _ _ ha ka, List.cons_append]
        rcases r with ⟨x, _⟩ | ⟨x, y, _⟩
        · exact ⟨_, _, _, by rw [run, ite_eq_left (by omega)]⟩
        · exact ⟨_, _, _, by rw [run, ite_eq_right (by omega), ite_eq_left (by omega)]⟩
  exact this ls 0 W C h

/-! ## In machine words -/

/-- The sum as C adds it: `uint64_t`, whatever runs over is lost. -/
def sum64 (l : List UInt64) : UInt64 := l.foldl (· + ·) 0

/-- **It is the true sum if no price is above B and n * B stays below 2^64.** -/
theorem sum64_right (l : List UInt64) (B : Nat) (h : ∀ x ∈ l, x.toNat ≤ B) (small : l.length * B < 2 ^ 64) :
    (sum64 l).toNat = (l.map UInt64.toNat).sum := by
  have : ∀ (l : List UInt64) (a : UInt64), (∀ x ∈ l, x.toNat ≤ B) → a.toNat + l.length * B < 2 ^ 64 →
      (l.foldl (· + ·) a).toNat = a.toNat + (l.map UInt64.toNat).sum := by
    intro l; induction l with
    | nil => intro a _ _; simp
    | cons x l ih =>
      intro a h k
      have hx := h x (by simp)
      rw [List.length_cons, Nat.add_mul, Nat.one_mul] at k
      have e : (a + x).toNat = a.toNat + x.toNat := by rw [UInt64.toNat_add]; exact Nat.mod_eq_of_lt (by omega)
      rw [List.foldl_cons, ih (a + x) (fun y hy => h y (by simp [hy])) (by omega), e]
      simp only [List.map_cons, List.sum_cons]; omega
  simpa [sum64] using this l 0 h (by simpa using small)

/-! ## The one rule of bounds.py that uses the allowance -/

/-- `Grows b m x p`: the number x has a history that begins at most at b, in which p work was paid. A step that makes it larger adds at most m and is a
paid event of its own that costs at least 24. -/
inductive Grows (b m : Nat) : Nat → Nat → Prop where
  | start {x} : x ≤ b → Grows b m x 0
  | same {x y p q} : Grows b m x p → y ≤ x → Grows b m y (p + q)
  | more {x y p q} : Grows b m x p → y ≤ x + m → 24 ≤ q → Grows b m y (p + q)

/-- **With W work in all such a number is at most b + m * (W / 24).** -/
theorem grows_bound {b m x p W} (h : Grows b m x p) (paid : p ≤ W) : x ≤ b + m * (W / 24) := by
  have : x ≤ b + m * (p / 24) := by
    clear paid; induction h with
    | start h => omega
    | @same x y p q _ hy ih =>
      have := Nat.mul_le_mul_left m (Nat.div_le_div_right (c := 24) (Nat.le_add_right p q)); omega
    | @more x y p q _ hy hq ih =>
      have := Nat.mul_le_mul_left m (show p / 24 + 1 ≤ (p + q) / 24 by omega)
      rw [Nat.mul_add, Nat.mul_one] at this; omega
  exact Nat.le_trans this (Nat.add_le_add_left (Nat.mul_le_mul_left m (Nat.div_le_div_right paid)) b)

/-- Why 24: the price of a sum of numbers of widths a and b is a+b + (m+1) + 4p + 2(m+1) with p = bits(2(a+b+2)), and a, b ≥ 1. Here p ≥ 4 is a hypothesis;
2(1+1+2) = 8 has four binary digits. -/
theorem sum_costs (a b p : Nat) (ha : 1 ≤ a) (hb : 1 ≤ b) (hp : 4 ≤ p) : 24 ≤ a + b + (max a b + 1) + 4 * p + 2 * (max a b + 1) := by omega

example : run 0 10 5 [(3, 1), (4, 2), (5, 0), (1, 1)] = .stop 2 .work 2 := by decide
example : program 10 5 [[(3, 1)], [(4, 2), (5, 0)], [(1, 1)]] = .stop 2 .work 2 := by decide
example : program 13 4 [[(3, 1)], [(4, 2), (5, 0)], [(1, 1)]] = .through 0 0 := by decide
end Pass
#print axioms Pass.through_iff
#print axioms Pass.run_short
#print axioms Pass.once_right
#print axioms Pass.program_right
#print axioms Pass.gives_up
#print axioms Pass.sum64_right
#print axioms Pass.grows_bound
