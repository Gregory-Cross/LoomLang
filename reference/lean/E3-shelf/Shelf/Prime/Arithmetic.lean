import Shelf.Reading
import Shelf.Prime.Program
/-
What the arithmetic helpers of program 08 return on naturals: products, products and powers modulo n, a product with a limit.
The loops take y apart by doubling p until 2p > y: they return the rest of y by p, and x times (or g to the power of) the whole part.
That needs 0 < p ≤ y at the start. Every call in the program sees to it by treating small numbers apart.
-/
namespace LoomE3.ShelfPrime

theorem addmod_def (vs) : program.value 0 vs = ev program.value vs addmodBody := value_plain rfl rfl
theorem mulstep_def (vs) : program.value 1 vs = ev program.value vs mulstepBody := value_plain rfl rfl
theorem mul_def (vs) : program.value 2 vs = ev program.value vs mulBody := value_plain rfl rfl
theorem mmstep_def (vs) : program.value 3 vs = ev program.value vs mmstepBody := value_plain rfl rfl
theorem mmul_def (vs) : program.value 4 vs = ev program.value vs mmulBody := value_plain rfl rfl
theorem powstep_def (vs) : program.value 5 vs = ev program.value vs powstepBody := value_plain rfl rfl
theorem pow_def (vs) : program.value 6 vs = ev program.value vs powBody := value_plain rfl rfl
theorem prod_def (vs) : program.value 7 vs = ev program.value vs prodBody := value_plain rfl rfl

/-- The whole part of y/p and the rest, from those for 2p. -/
theorem halve (y p : Nat) (hp : 0 < p) :
    y % (p + p) < p ∧ y % p = y % (p + p) ∧ y / p = 2 * (y / (p + p)) ∨
    p ≤ y % (p + p) ∧ y % p = y % (p + p) - p ∧ y / p = 2 * (y / (p + p)) + 1 := by
  have h2 : p + p = p * 2 := by omega
  have hr : y % (p * 2) = y % p + p * (y / p % 2) := Nat.mod_mul
  have hq : y / (p * 2) = y / p / 2 := (Nat.div_div_eq_div_mul ..).symm
  have hl := Nat.mod_lt y hp
  rw [h2, hr, hq]
  rcases Nat.mod_two_eq_zero_or_one (y / p) with h | h <;> rw [h] <;> omega

theorem once {y p : Nat} (hp : p ≤ y) (h : y < p + p) : y / p = 1 ∧ y % p = y - p := by
  have hq : y / p = 1 := Nat.div_eq_of_lt_le (by omega) (by omega)
  have := Nat.div_add_mod y p
  rw [hq] at this
  omega

theorem addmod_value {a b n : Nat} (ha : a < n) (hb : b < n) :
    program.value 0 [.nat a, .nat b, .nat n] = some (.nat ((a + b) % n)) := by
  rw [addmod_def, addmodBody]
  read
  simp only [add_nat, sub_nat, cmp_nat]
  split
  · rw [Nat.mod_eq_of_lt (by assumption)]
  · split
    · rename_i h; rw [h, Nat.mod_self]
    · rw [Nat.mod_eq_sub_mod (by omega), Nat.mod_eq_of_lt (by omega)]

theorem mulstep_value (x y p : Nat) (hp : 0 < p) (h : p ≤ y) :
    program.value 1 [.nat x, .nat y, .nat p] = some (.tuple [.nat (y % p), .nat (x * (y / p))]) := by
  rw [mulstep_def, mulstepBody]
  read
  simp only [add_nat, sub_nat, test_nat, tag_gt]
  split
  · obtain ⟨hq, hr⟩ := once h (by omega)
    rw [hq, hr, Nat.mul_one]
  · rw [mulstep_value (x + x) y (p + p) (by omega) (by omega)]
    simp only [Option.bind_some, get_first, get_second, test_nat, tag_lt, add_nat, sub_nat]
    rcases halve y p hp with ⟨h, hr, hq⟩ | ⟨h, hr, hq⟩
    · rw [ite_eq_left h, hr, hq]; congr 4; rw [← Nat.two_mul]; ac_rfl
    · rw [ite_eq_right (by omega), hr, hq]; congr 5; rw [Nat.mul_add, ← Nat.two_mul]; rw [Nat.mul_one, Nat.mul_left_comm, Nat.mul_assoc]
termination_by y - p

theorem mul_value (a b : Nat) : program.value 2 [.nat a, .nat b] = some (.nat (a * b)) := by
  rw [mul_def, mulBody]
  read
  simp only [test_nat, cmp_nat, tag_eq]
  repeat' split
  all_goals try subst_vars
  all_goals try simp
  all_goals
    rw [mulstep_value _ _ 1 (by omega) (by omega)]
    simp [get_second, Nat.mul_comm]

theorem mmstep_value (x y p n : Nat) (hp : 0 < p) (h : p ≤ y) (hx : x < n) :
    program.value 3 [.nat x, .nat y, .nat p, .nat n] = some (.tuple [.nat (y % p), .nat (x * (y / p) % n)]) := by
  rw [mmstep_def, mmstepBody]
  read
  simp only [add_nat, sub_nat, test_nat, tag_gt]
  split
  · obtain ⟨hq, hr⟩ := once h (by omega)
    rw [hq, hr, Nat.mul_one, Nat.mod_eq_of_lt hx]
  · have hn : 0 < n := by omega
    rw [addmod_value hx hx, Option.bind_some, Option.bind_some, mmstep_value _ y (p + p) n (by omega) (by omega) (Nat.mod_lt _ hn)]
    simp only [Option.bind_some, get_first, get_second, test_nat, tag_lt, sub_nat]
    have e : (x + x) % n * (y / (p + p)) % n = x * (2 * (y / (p + p))) % n := by
      rw [Nat.mod_mul_mod, ← Nat.two_mul]; congr 1; ac_rfl
    rcases halve y p hp with ⟨h, hr, hq⟩ | ⟨h, hr, hq⟩
    · rw [ite_eq_left h, hr, hq, e]
    · rw [ite_eq_right (by omega), addmod_value (Nat.mod_lt _ hn) hx, e, hr, hq, Nat.mul_add, Nat.mul_one, Nat.mod_add_mod]; rfl
termination_by y - p

theorem mmul_value {a b n : Nat} (ha : a < n) (hb : b < n) :
    program.value 4 [.nat a, .nat b, .nat n] = some (.nat (a * b % n)) := by
  rw [mmul_def, mmulBody]
  read
  simp only [test_nat, cmp_nat, tag_eq]
  repeat' split
  all_goals try subst_vars
  all_goals try simp [Nat.mod_eq_of_lt, *]
  all_goals
    rw [mmstep_value _ _ 1 n (by omega) (by omega) (by omega)]
    simp [get_second, Nat.mul_comm]

theorem powstep_value (g e p n : Nat) (hp : 0 < p) (h : p ≤ e) (hg : g < n) :
    program.value 5 [.nat g, .nat e, .nat p, .nat n] = some (.tuple [.nat (e % p), .nat (g ^ (e / p) % n)]) := by
  rw [powstep_def, powstepBody]
  read
  simp only [add_nat, sub_nat, test_nat, tag_gt]
  split
  · obtain ⟨hq, hr⟩ := once h (by omega)
    rw [hq, hr, Nat.pow_one, Nat.mod_eq_of_lt hg]
  · have hn : 0 < n := by omega
    rw [mmul_value hg hg, Option.bind_some, Option.bind_some, powstep_value _ e (p + p) n (by omega) (by omega) (Nat.mod_lt _ hn)]
    simp only [Option.bind_some, get_first, get_second, test_nat, tag_lt, sub_nat]
    have e' : (g * g % n) ^ (e / (p + p)) % n = g ^ (2 * (e / (p + p))) % n := by
      rw [← Nat.pow_mod, ← Nat.pow_two, ← Nat.pow_mul]
    rcases halve e p hp with ⟨h, hr, hq⟩ | ⟨h, hr, hq⟩
    · rw [ite_eq_left h, hr, hq, e']
    · rw [ite_eq_right (by omega), mmul_value (Nat.mod_lt _ hn) hg, e', hr, hq, Nat.pow_succ, Nat.mod_mul_mod]; rfl
termination_by e - p

theorem pow_value {g e n : Nat} (hg : g < n) (hn : 1 < n) :
    program.value 6 [.nat g, .nat e, .nat n] = some (.nat (g ^ e % n)) := by
  rw [pow_def, powBody]
  read
  simp only [test_nat, tag_eq]
  repeat' split
  all_goals try subst_vars
  · simp [Nat.mod_eq_of_lt hn]
  · simp [Nat.mod_eq_of_lt hg]
  · rw [mmul_value hg hg, Nat.pow_two]
  · rw [powstep_value _ _ 1 n (by omega) (by omega) hg]
    simp [get_second]

/-- acc·q^k if that is at most lim, and 0 if it is more. -/
def capped (lim acc q k : Nat) : Nat := if acc * q ^ k ≤ lim then acc * q ^ k else 0

theorem prod_value (lim acc q k : Nat) (ha : acc ≤ lim) (hq : 0 < q) :
    program.value 7 [.nat lim, .nat acc, .nat q, .nat k] = some (.nat (capped lim acc q k)) := by
  rw [prod_def, prodBody]
  read
  simp only [test_nat, tag_eq, tag_gt, sub_nat, mul_value, Option.bind_some]
  split
  · subst_vars; simp [capped, ha]
  · obtain ⟨k, rfl⟩ : ∃ j, k = j + 1 := ⟨k - 1, by omega⟩
    have e : acc * q ^ (k + 1) = acc * q * q ^ k := by rw [Nat.pow_succ]; ac_rfl
    split
    · have := Nat.le_mul_of_pos_right (acc * q) (Nat.pow_pos (n := k) hq)
      simp only [capped, e]; rw [ite_eq_right (by omega)]
    · rw [Nat.add_sub_cancel, prod_value lim (acc * q) q k (by omega) hq]
      simp only [capped, e]
termination_by k

end LoomE3.ShelfPrime
