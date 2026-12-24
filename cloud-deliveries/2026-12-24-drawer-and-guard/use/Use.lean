import UsePrograms
import Shelf4.Reading
/-
The same whole proved three times: from the theorems of the drawer alone, with the operations written out, and with a plain `larger`.
-/
namespace LoomE4.Drawer613

/-- What each of the three programs returns, on any input at all. -/
def round (x : Value) : Value :=
  match (getEvent x (.nat 0)).2, (getEvent x (.nat 1)).2, (getEvent x (.nat 2)).2 with
  | .nat a, .nat b, .nat c => if b = 0 then .none else .nat (max ((a + (b - 1)) / b * b) c)
  | _, _, _ => .none

/-- And that is: the least multiple of b that isn't below a. -/
theorem least_multiple (a b : Nat) (hb : 0 < b) : b ∣ (a + (b - 1)) / b * b ∧ a ≤ (a + (b - 1)) / b * b ∧
    ∀ m, b ∣ m → a ≤ m → (a + (b - 1)) / b * b ≤ m := by
  have h := Nat.div_add_mod (a + (b - 1)) b
  have hr := Nat.mod_lt (a + (b - 1)) hb
  rw [Nat.mul_comm] at h
  refine ⟨Nat.dvd_mul_left .., by omega, ?_⟩
  rintro _ ⟨k, rfl⟩ hk
  rw [Nat.mul_comm b k]
  exact Nat.mul_le_mul_right b (Nat.le_of_lt_succ (Nat.div_lt_of_lt_mul (by rw [Nat.mul_succ]; omega)))

-- with
theorem with_value (x : Value) : with_.value 0 [x] = some (round x) := by
  have q := fun a b => contextual_quotient with_ 1 "quotient" a b rfl
  have m := fun a b => contextual_mul with_ 2 "mul" a b rfl
  have z := fun a b => contextual_max with_ 3 "max" a b rfl
  rw [value_plain (d := with_.defs[0]) rfl rfl]
  simp only [ev, evs, evArms, evElse, List.getElem?_cons_zero, List.getElem?_cons_succ, Option.bind_some, q, m, z, round]
  generalize (getEvent x (.nat 0)).2 = a
  generalize (getEvent x (.nat 1)).2 = b
  generalize (getEvent x (.nat 2)).2 = c
  cases a <;> cases b <;> try rfl
  rename_i a b
  by_cases hb : b = 0
  · subst hb; cases c <;> rfl
  · cases c <;> simp only [primEvent, binary, yes, hb, ite_true, ite_false] <;> rfl

-- without
theorem without_value (x : Value) : without_.value 0 [x] = some (round x) := by
  rw [value_plain (d := without_.defs[0]) rfl rfl]
  simp only [ev_let, ev_get, ev_loc, ev_lit, ev_cmp, ev_prim, List.getElem?_cons_zero, List.getElem?_cons_succ, Option.bind_some, round]
  generalize (getEvent x (.nat 0)).2 = a
  generalize (getEvent x (.nat 1)).2 = b
  generalize (getEvent x (.nat 2)).2 = c
  cases b <;> try (cases a <;> rfl)
  rename_i b
  by_cases hb : b = 0
  · subst hb; cases a <;> cases c <;> rfl
  · simp only [cmp, Nat.pos_of_ne_zero hb, ite_true]
    cases a <;> cases c <;> try rfl
    simp only [primEvent, divmodOf, getEvent, List.getElem?_cons_zero]
    grind

-- plain
theorem larger_value (P : Program) (f : Nat) (s : String) (a b : Value) (hd : P.defs[f]? = some ⟨s, 2, plain_.defs[1].body⟩) :
    P.value f [a, b] = some (binary (fun x y => .nat (max x y)) a b) := by
  rw [value_plain hd rfl, ev_cmp]
  cases a <;> cases b <;> try rfl
  simp only [ev_loc, List.getElem?_cons_zero, List.getElem?_cons_succ, Option.bind_some, cmp, binary]
  grind
theorem plain_value (x : Value) : plain_.value 0 [x] = some (round x) := by
  have z := fun a b => larger_value plain_ 1 "larger" a b rfl
  rw [value_plain (d := plain_.defs[0]) rfl rfl]
  simp only [ev_let, ev_get, ev_loc, ev_lit, ev_cmp, ev_prim, ev_call, evs, List.getElem?_cons_zero, List.getElem?_cons_succ, Option.bind_some, z, round]
  generalize (getEvent x (.nat 0)).2 = a
  generalize (getEvent x (.nat 1)).2 = b
  generalize (getEvent x (.nat 2)).2 = c
  cases b <;> try (cases a <;> rfl)
  rename_i b
  by_cases hb : b = 0
  · subst hb; cases a <;> cases c <;> rfl
  · simp only [cmp, Nat.pos_of_ne_zero hb, ite_true]
    cases a <;> cases c <;> try rfl
    simp [binary, primEvent, divmodOf, getEvent, hb]

-- end
/-- What a run returns, whatever its allowance and its schedule. -/
theorem every_run {P : Program} (hP : P = with_ ∨ P = without_ ∨ P = plain_) {σ x k o v} (h : Runs P σ x k o) (hv : o.result = .returned v) : v = round x := by
  rcases hP with rfl | rfl | rfl
  · exact Option.some.inj ((value_of_run h hv).symm.trans (with_value x))
  · exact Option.some.inj ((value_of_run h hv).symm.trans (without_value x))
  · exact Option.some.inj ((value_of_run h hv).symm.trans (plain_value x))
example : round (.tuple [.nat 10, .nat 4, .nat 3]) = .nat 12 ∧ round (.tuple [.nat 10, .nat 0, .nat 3]) = .none :=
  ⟨rfl, rfl⟩
#print axioms every_run
end LoomE4.Drawer613
