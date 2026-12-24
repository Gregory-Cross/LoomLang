import Shelf.Prime.Arithmetic
import Shelf.Pell.Shelf10
/-
What the definitions of program 10 return: the helpers on naturals as closed equations, and one turn of the loop.
-/
namespace LoomE3.Trial
open Shelf10
set_option maxRecDepth 10000

/-! ## Additions to the tool -/

theorem ev_cas {call env s c j e} : ev call env (.cas s c j e) = (ev call env e).bind fun v => some (.case c j v) := by rw [ev]

section
variable {x y : Value} {a b c : Option Value}
/-- Branches that are equal once the sites are gone need no case distinction. -/
theorem cmp_le : cmp x y a a c = test 1 1 0 x y c a := by
  cases x <;> cases y <;> simp only [cmp, test, tag_le]; grind
theorem cmp_eq : cmp x y a b a = test 0 1 0 x y a b := by
  cases x <;> cases y <;> simp only [cmp, test, tag_eq]; grind
theorem cmp_lt : cmp x y a b b = test 1 0 0 x y b a := by
  cases x <;> cases y <;> simp only [cmp, test, tag_lt, ite_self]
end

/-- `read`, with cases in it and equal branches joined. -/
macro "read10" : tactic => `(tactic| (simp (maxSteps := 1000000) (disch := decide) only [ev_cas, ev_loc, ev_lit, ev_let, ev_call, ev_tup, ev_prim, ev_len,
  ev_get, ev_onLoc, ev_onCall, ev_cmp, ev_test, evs, evArms, Option.bind_some, List.getElem?_cons_zero, List.getElem?_cons_succ,
  cmp_le, cmp_eq, cmp_lt]))

def no : Value := .case ⟨"truth", 2⟩ 0 .empty

/-! ## The helpers -/

/-- 1 for a natural, 0 for anything else. -/
theorem isnat_value (w : Value) : shelf.value 0 [w] = some (.nat (match w with | .nat _ => 1 | _ => 0)) := by
  rw [value_plain (d := isnatDef) rfl rfl]
  read10
  rw [value_ruled (d := orderNatDef) rfl rfl]
  cases w <;> try rfl
  rename_i x
  cases x <;> rfl

/-- 1 for "equal", when x is compared with the number n; 0 for any other answer, also if x is no natural. -/
theorem eqtag_value (x : Value) (n : Nat) : shelf.value 8 [(primEvent .compare x (.nat n)).2] =
    some (.nat (match x with | .nat m => if m = n then 1 else 0 | _ => 0)) := by
  rw [value_ruled (d := eqtagDef) rfl rfl]
  cases x <;> try rfl
  rename_i m
  simp only [primEvent, orderOf, order]
  rcases Nat.lt_trichotomy m n with h | h | h
  · rw [ite_eq_left h, ite_eq_right (Nat.ne_of_lt h)]; rfl
  · rw [ite_eq_right (by omega), ite_eq_left h, ite_eq_left h]; rfl
  · rw [ite_eq_right (by omega), ite_eq_right (by omega), ite_eq_right (by omega)]; rfl

theorem ladder_value (n s w : Nat) (hs : 0 < s) :
    shelf.value 1 [.nat n, .nat s, .nat w] = some (.tuple [.nat (w * (n / s)), .nat (n % s)]) := by
  rw [value_plain (d := ladderDef) rfl rfl]
  read10
  simp only [test_nat, tag_le, add_nat]
  split
  · rw [ladder_value n (s + s) (w + w) (by omega)]
    simp only [Option.bind_some, get_first, get_second, test_nat, tag_le, add_nat, sub_nat]
    have e : (w + w) * (n / (s + s)) = w * (2 * (n / (s + s))) := by rw [← Nat.two_mul]; ac_rfl
    rcases ShelfPrime.halve n s hs with ⟨h, hr, hq⟩ | ⟨h, hr, hq⟩
    · rw [ite_eq_right (by omega), hr, hq, e]
    · rw [ite_eq_left h, hr, hq, e, Nat.mul_add, Nat.mul_one]
  · rw [Nat.div_eq_of_lt (by omega), Nat.mod_eq_of_lt (by omega)]; rfl
termination_by n + 1 - s

theorem mul_value (a b : Nat) : shelf.value 2 [.nat a, .nat b] = some (.nat (a * b)) := by
  rw [value_plain (d := mulDef) rfl rfl]
  read10
  simp only [test_nat, tag_eq, tag_lt, ladder_value _ 1 _ Nat.one_pos, Option.bind_some, get_first, Nat.div_one]
  grind

theorem pair_value (x y p q mode : Nat) : shelf.value 3 [.nat x, .nat y, .nat p, .nat q, .nat mode] =
    some (if x = p ∧ y = q then .case ⟨"pell", 3⟩ (if mode = 0 then 0 else 1) .empty else no) := by
  rw [value_plain (d := pairDef) rfl rfl]
  read10
  simp only [test_nat, tag_eq]
  grind [no]

/-! ## One turn of the loop -/

/-- What the turn asks of its row ⟨M, Z, A⟩, whether it is the last or not. -/
def RowOk (d a0 mp dp ap M Z A : Nat) : Prop :=
  M ≤ a0 ∧ 0 < Z ∧ 0 < A ∧ M + mp = ap * dp ∧ d = M * M + dp * Z ∧ A * Z ≤ a0 + M ∧ a0 + M < (A + 1) * Z

section
variable (d a0 : Nat) (per : Value) (n i mp dp ap p2 p1 q2 q1 odd : Nat) (mode x y : Value)

open Classical in
/-- The turn on a row of three naturals. -/
theorem loop_row {M Z A : Nat} (h : (getEvent per (.nat i)).2 = .tuple [.nat M, .nat Z, .nat A]) :
    shelf.value 5 [.nat d, .nat a0, per, .nat n, .nat i, .nat mp, .nat dp, .nat ap, .nat p2, .nat p1, .nat q2, .nat q1, .nat odd,
      mode, x, y] =
    if RowOk d a0 mp dp ap M Z A then
      if i + 1 = n then
        if M = a0 ∧ Z = 1 ∧ A = a0 + a0 then
          shelf.value 4 [x, y, .nat (ap * p1 + p2), .nat (ap * q1 + q2), .nat (1 - odd), mode]
        else some no
      else if 1 < Z then
        shelf.value 5 [.nat d, .nat a0, per, .nat n, .nat (i + 1), .nat M, .nat Z, .nat A, .nat p1, .nat (ap * p1 + p2), .nat q1,
          .nat (ap * q1 + q2), .nat (1 - odd), mode, x, y]
      else some no
    else some no := by
  rw [value_plain (d := loopDef) rfl rfl]
  read10
  simp only [h, lengthEvent, eqtag_value, isnat_value, get_nat, List.getElem?_cons_zero, List.getElem?_cons_succ, Option.getD_some,
    Option.bind_some, mul_value, add_nat, sub_nat, test_nat, tag_eq, tag_lt, tag_le]
  grind [no, RowOk]

/-- The turn on anything else. -/
theorem loop_bad (h : ∀ M Z A, (getEvent per (.nat i)).2 ≠ .tuple [.nat M, .nat Z, .nat A]) :
    shelf.value 5 [.nat d, .nat a0, per, .nat n, .nat i, .nat mp, .nat dp, .nat ap, .nat p2, .nat p1, .nat q2, .nat q1, .nat odd,
      mode, x, y] = some no := by
  rw [value_plain (d := loopDef) rfl rfl]
  read10
  simp only [eqtag_value, isnat_value, Option.bind_some, test_nat, tag_eq]
  generalize (getEvent per (.nat i)).2 = w at h
  iterate 4 refine ite_eq_right_iff.2 fun _ => ?_
  rename_i h3 hM hZ hA
  cases w with
  | tuple vs =>
    obtain ⟨M, Z, A, rfl⟩ : ∃ M Z A, vs = [M, Z, A] := by
      rcases vs with _ | ⟨a, _ | ⟨b, _ | ⟨c, _ | ⟨d, vs⟩⟩⟩⟩ <;> simp [lengthEvent] at h3 ⊢
    cases M <;> cases Z <;> cases A <;> simp [getEvent] at hM hZ hA h
  | _ => simp [lengthEvent, Value.none] at h3

/-- When a turn goes on, and with what: S is any property of answers that neither "false" nor `none` has. -/
theorem loop_iff {S : Value → Prop} (h0 : ¬ S no) :
    Is S (shelf.value 5 [.nat d, .nat a0, per, .nat n, .nat i, .nat mp, .nat dp, .nat ap, .nat p2, .nat p1, .nat q2, .nat q1, .nat odd,
      mode, x, y]) ↔
    ∃ M Z A, (getEvent per (.nat i)).2 = .tuple [.nat M, .nat Z, .nat A] ∧ RowOk d a0 mp dp ap M Z A ∧
      (i + 1 ≠ n ∧ 1 < Z ∧ Is S (shelf.value 5 [.nat d, .nat a0, per, .nat n, .nat (i + 1), .nat M, .nat Z, .nat A, .nat p1,
          .nat (ap * p1 + p2), .nat q1, .nat (ap * q1 + q2), .nat (1 - odd), mode, x, y]) ∨
        i + 1 = n ∧ M = a0 ∧ Z = 1 ∧ A = a0 + a0 ∧
          Is S (shelf.value 4 [x, y, .nat (ap * p1 + p2), .nat (ap * q1 + q2), .nat (1 - odd), mode])) := by
  have hn : ¬ Is S (some no) := mt is_some.1 h0
  constructor
  · intro h
    by_cases hw : ∃ M Z A, (getEvent per (.nat i)).2 = .tuple [.nat M, .nat Z, .nat A]
    · obtain ⟨M, Z, A, hw⟩ := hw
      rw [loop_row _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ hw] at h
      exact ⟨M, Z, A, hw, by grind⟩
    · rw [loop_bad (h := fun M Z A e => hw ⟨M, Z, A, e⟩)] at h; exact absurd h hn
  · rintro ⟨M, Z, A, hw, h⟩
    rw [loop_row _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ hw]
    grind
end

/-! ## The end of the loop, and the entry -/

theorem finish_value (x y p q odd mode : Nat) : shelf.value 4 [.nat x, .nat y, .nat p, .nat q, .nat odd, .nat mode] =
    if mode = 0 then
      if odd = 0 then shelf.value 3 [.nat x, .nat y, .nat p, .nat q, .nat 0]
      else shelf.value 3 [.nat x, .nat y, .nat (p * p + p * p + 1), .nat (p * q + p * q), .nat 0]
    else if mode = 1 ∧ odd = 1 then shelf.value 3 [.nat x, .nat y, .nat p, .nat q, .nat 1]
    else some (if mode = 2 ∧ odd = 0 ∧ x = 0 ∧ y = 0 then .case ⟨"pell", 3⟩ 2 .empty else no) := by
  rw [value_plain (d := finishDef) rfl rfl]
  read10
  simp only [mul_value, Option.bind_some, add_nat, test_nat, tag_eq]
  grind [no]

/-- The entry on five naturals and a list of any values. -/
theorem main_value (d x y mode a0 : Nat) (rs : List Value) :
    shelf.value 6 [.tuple [.nat d, .nat x, .nat y, .nat mode, .nat a0, .tuple rs]] =
    if mode ≤ 2 ∧ 0 < a0 ∧ a0 * a0 < d ∧ d < (a0 + 1) * (a0 + 1) ∧ 0 < rs.length then
      shelf.value 5 [.nat d, .nat a0, .tuple rs, .nat rs.length, .nat 0, .nat 0, .nat 1, .nat a0, .nat 0, .nat 1, .nat 1, .nat 0,
        .nat 0, .nat mode, .nat x, .nat y]
    else some no := by
  rw [value_plain (d := mainDef) rfl rfl]
  read10
  simp only [lengthEvent, eqtag_value, isnat_value, get_nat, List.getElem?_cons_zero, List.getElem?_cons_succ, Option.getD_some,
    Option.bind_some, mul_value, add_nat, test_nat, tag_eq, tag_lt, tag_le]
  grind [no]

/-- The entry on anything else. -/
theorem main_bad (v : Value) (h : ∀ d x y mode a0 rs, v ≠ .tuple [.nat d, .nat x, .nat y, .nat mode, .nat a0, .tuple rs]) :
    shelf.value 6 [v] = some no := by
  rw [value_plain (d := mainDef) rfl rfl]
  read10
  simp only [eqtag_value, isnat_value, Option.bind_some, test_nat, tag_eq]
  iterate 6 refine ite_eq_right_iff.2 fun _ => ?_
  rename_i h6 hd hx hy hm ha
  cases v with
  | tuple vs =>
    obtain ⟨d, x, y, m, a, w, rfl⟩ : ∃ d x y m a w, vs = [d, x, y, m, a, w] := by
      rcases vs with _ | ⟨_, _ | ⟨_, _ | ⟨_, _ | ⟨_, _ | ⟨_, _ | ⟨_, _ | ⟨_, vs⟩⟩⟩⟩⟩⟩⟩ <;> simp [lengthEvent] at h6 ⊢
    cases d <;> first | (simp [getEvent] at hd; done) | skip
    cases x <;> first | (simp [getEvent] at hx; done) | skip
    cases y <;> first | (simp [getEvent] at hy; done) | skip
    cases m <;> first | (simp [getEvent] at hm; done) | skip
    cases a <;> first | (simp [getEvent] at ha; done) | skip
    cases w with
    | tuple rs => exact absurd rfl (h _ _ _ _ _ rs)
    | _ => simp [getEvent, lengthEvent, Value.none, mul_value, add_nat, test_nat]
  | _ => simp [lengthEvent, Value.none] at h6

end LoomE3.Trial
#print axioms LoomE3.Trial.loop_iff
#print axioms LoomE3.Trial.main_value
#print axioms LoomE3.Trial.main_bad
#print axioms LoomE3.Trial.mul_value
#print axioms LoomE3.Trial.finish_value
#print axioms LoomE3.Trial.pair_value
