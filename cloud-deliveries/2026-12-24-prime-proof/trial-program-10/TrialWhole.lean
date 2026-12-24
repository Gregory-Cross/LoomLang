import Shelf.Trial
import Shelf.Pell.LoopBridge
/-
Program 10, positive mode: when the entry returns "least", for every input of the right shape, and what that means. The mathematics is that of
Shelf.Pell.Period; nothing of the old proof about runs is used, only the names `inputV`, `env`, `answer`, `checkedRows`.
-/
namespace LoomE3.Trial
open Shelf10 Pell Pell501

def least : Value := .case ⟨"pell", 3⟩ 0 .empty

theorem lag (d a0 i : Nat) : (state d a0 i).r = (before d a0 i).2.1 ∧ (state d a0 i).s = (before d a0 i).2.2.2 := by
  cases i <;> simp [state, before, Pell.start, next]

theorem finish_least (x y p q odd : Nat) : Is (· = least) (shelf.value 4 [.nat x, .nat y, .nat p, .nat q, .nat odd, .nat 0]) ↔
    (if odd = 0 then (p, q) else (2 * p * p + 1, 2 * p * q)) = (x, y) := by
  have e (a : Nat) : p * a + p * a = 2 * p * a := by rw [← Nat.two_mul, Nat.mul_assoc]
  rw [finish_value, ite_eq_left rfl]
  split <;> simp only [pair_value, is_some, e] <;> split <;> simp_all [least, no, eq_comm]

theorem rows_cons (d a0 : Nat) (u : State) (r : Pell501.Row) (rs : List Pell501.Row) (h : rs ≠ []) :
    checkedRows d a0 u (r :: rs) ↔ rowOK d a0 u r ∧ 1 < r.2.1 ∧ checkedRows d a0 (next d a0 u) rs := by
  cases rs with
  | nil => exact absurd rfl h
  | cons => exact .rfl

/-- From turn i on, "least" is returned exactly if the rows from i on are right and the numbers asked about are the answer. -/
theorem loop_least (d a0 x y : Nat) (rs : List Pell501.Row) (h : floorBound d a0) (i : Nat) (hi : i < rs.length) :
    Is (· = least) (shelf.value 5 (env d a0 x y rs i)) ↔
      checkedRows d a0 (state d a0 i) (rs.drop i) ∧ answer d a0 rs.length = (x, y) := by
  obtain ⟨hr, hs⟩ := lag d a0 i
  have hu : (state d a0 i).a * (before d a0 i).2.1 + (before d a0 i).1 = (state d a0 i).p ∧
    (state d a0 i).a * (before d a0 i).2.2.2 + (before d a0 i).2.2.1 = (state d a0 i).q := convergentUpdate d a0 i
  have hw : (getEvent (periodV rs) (.nat i)).2 = pv rs[i] := by simp [periodV, get_nat, hi]
  have hm := rowMatches d a0 i rs[i] h
  have ih := loop_least d a0 x y rs h (i + 1)
  rw [List.drop_eq_getElem_cons hi]
  generalize rs[i] = r at hw hm
  obtain ⟨M, Z, A⟩ := r
  simp only [env]
  rw [loop_iff (h0 := by simp [least, no]), hw, hu.1, hu.2, ← hr, ← hs]
  have hp (M' Z' A') : pv (M, Z, A) = .tuple [.nat M', .nat Z', .nat A'] ↔ M = M' ∧ Z = Z' ∧ A = A' := by simp [pv]
  simp only [hp, and_assoc, exists_and_left, exists_eq_left', finish_least]
  change rowOK d a0 (state d a0 i) (M, Z, A) ∧ _ ↔ _
  by_cases hn : i + 1 = rs.length
  · have ho : (1 - i % 2 = 0) = ((i + 1) % 2 = 0) := propext (by omega)
    simp only [List.drop_eq_nil_of_le (Nat.le_of_eq hn.symm), checkedRows, answer, ← hn, Nat.add_sub_cancel, ho, Prod.mk.injEq,
      ne_eq, not_true, false_and, false_or, true_and, Nat.two_mul, and_assoc]
  · rw [rows_cons _ _ _ _ _ (by simp; omega)]
    simp only [hn, ne_eq, not_false_eq_true, true_and, false_and, or_false, and_assoc]
    refine and_congr_right fun hok => and_congr_right fun _ => ?_
    have hd := hm hok
    simp only [data, Prod.mk.injEq] at hd
    obtain ⟨rfl, rfl, rfl⟩ := hd
    have ho : 1 - i % 2 = (i + 1) % 2 := by omega
    rw [ho]
    exact ih (by omega)
termination_by rs.length - i

/-- When the program returns "least" for rows of naturals: exactly if a0 is the root, the rows are the period, and x, y the answer. -/
theorem least_iff (d a0 x y : Nat) (rs : List Pell501.Row) : shelf.value 6 [inputV d a0 x y rs] = some least ↔
    floorBound d a0 ∧ checkedRows d a0 (Pell.start a0) rs ∧ answer d a0 rs.length = (x, y) := by
  rw [← show Is (· = least) _ ↔ _ from ⟨fun ⟨_, h, e⟩ => e ▸ h, fun h => ⟨_, h, rfl⟩⟩, inputV, periodV, main_value]
  have hn : ¬ Is (· = least) (some no) := by simp [is_some, least, no]
  have key (h : floorBound d a0) (hl : 0 < rs.length) := loop_least d a0 x y rs h 0 hl
  simp only [env, periodV, before, state, Pell.start, List.drop_zero, Nat.zero_mod] at key
  simp only [List.length_map]
  split
  · rename_i hc
    exact (key ⟨hc.2.2.1, hc.2.2.2.1⟩ hc.2.2.2.2).trans (by simp [floorBound, hc, Pell.start])
  · rename_i hc
    refine ⟨fun h => absurd h hn, fun ⟨h, hr, _⟩ => absurd ?_ hc⟩
    have h0 : 0 < a0 := Nat.pos_of_ne_zero fun e => by subst e; have := h.1; have := h.2; omega
    exact ⟨by omega, h0, h.1, h.2, (checkedFinal d a0 0 rs h hr).1⟩

/-- As `PellWhole511.smallest`, for any run instead of one with the exact price. -/
theorem smallest {σ k o} (d a0 x y : Nat) (rs : List Pell501.Row) (h : Runs shelf σ (inputV d a0 x y rs) k o)
    (hv : o.result = .returned least) :
    0 < x ∧ 0 < y ∧ x * x = d * y * y + 1 ∧ ∀ X Y : Nat, 0 < Y → X * X = d * Y * Y + 1 → y ≤ Y ∧ x ≤ X := by
  obtain ⟨hf, hr, ha⟩ := (least_iff d a0 x y rs).1 (value_of_run h hv)
  exact checkedAnswerSmallest d a0 x y rs hf hr ha

/-- As `PellWhole516.acceptsLeast`. -/
theorem acceptsLeast (d a0 x y : Nat) (rs : List Pell501.Row) (h : floorBound d a0) (hc : checkedRows d a0 (Pell.start a0) rs)
    (hy : 0 < y) (hs : x * x = d * y * y + 1) (hl : ∀ X Y : Nat, 0 < Y → X * X = d * Y * Y + 1 → y ≤ Y ∧ x ≤ X) :
    ∃ p, Returns shelf (inputV d a0 x y rs) least p := by
  rcases ha : answer d a0 rs.length with ⟨X, Y⟩
  obtain ⟨_, hY, hsol, hmin⟩ := checkedAnswerSmallest d a0 X Y rs h hc ha
  have h1 := hmin x y hy hs
  have h2 := hl X Y hY hsol
  obtain ⟨rfl, rfl⟩ : X = x ∧ Y = y := by omega
  exact returns_of_value ((least_iff d a0 X Y rs).2 ⟨h, hc, ha⟩)

end LoomE3.Trial
#print axioms LoomE3.Trial.smallest
#print axioms LoomE3.Trial.acceptsLeast
