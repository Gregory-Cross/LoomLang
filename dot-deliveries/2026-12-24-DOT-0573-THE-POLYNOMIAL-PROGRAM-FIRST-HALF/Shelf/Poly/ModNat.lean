import Shelf.Poly.Program
import Shelf.Reading
namespace LoomE3.Poly12
open Generated
set_option maxHeartbeats 2000000

theorem modAdd (a b p : Nat) (ha : a < p) (hb : b < p) :
    program.value 32 [.nat a,.nat b,.nat p] = some (.nat ((a+b)%p)) := by
  rw [f_addmod_value,body_f_addmod]
  read
  simp only [add_nat, sub_nat, cmp_nat]
  by_cases h : a+b < p
  · simp [h,Nat.mod_eq_of_lt h]
  · have hh : a+b-p < p := by omega
    have hp : p ≤ a+b := by omega
    rw [Nat.mod_eq_sub_mod hp,Nat.mod_eq_of_lt hh]
    simp [h]

theorem modSub (a b p : Nat) (ha : a < p) (hb : b < p) :
    program.value 33 [.nat a,.nat b,.nat p] = some (.nat ((a+p-b)%p)) := by
  rw [f_submod_value,body_f_submod]
  read
  simp only [add_nat, sub_nat, cmp_nat]
  by_cases h : a < b
  · have hh : a+p-b < p := by omega
    simp [h,Nat.mod_eq_of_lt hh]
  · have hp : p ≤ a+p-b := by omega
    have hh : a+p-b-p < p := by omega
    rw [Nat.mod_eq_sub_mod hp,Nat.mod_eq_of_lt hh]
    simp [h]
    omega

theorem modMul (a b p : Nat) (ha : a < p) :
    program.value 34 [.nat a,.nat b,.nat p] = some (.nat ((a*b)%p)) := by
  induction b with
  | zero =>
    rw [f_mmul_value,body_f_mmul]
    read
    simp [cmp]
  | succ b ih =>
    rw [f_mmul_value,body_f_mmul]
    read
    simp only [cmp_nat, Nat.not_lt_zero, Nat.succ_ne_zero, ite_false, sub_nat, Nat.succ_sub_one, ih, Option.bind_some]
    rw [modAdd a ((a*b)%p) p ha (Nat.mod_lt _ (by omega))]
    rw [Nat.mul_succ, Nat.add_comm (a*b) a, Nat.add_mod]
    simp [Nat.mod_eq_of_lt ha]

theorem modAdd_wrong (a b p : Value) (h : ¬ ∃ n m, a = .nat n ∧ b = .nat m) :
    program.value 32 [a,b,p] = some .none := by
  rw [f_addmod_value,body_f_addmod]
  read
  cases a <;> cases b <;> simp_all [primEvent,cmp,Value.none]

theorem modSub_wrong (a b p : Value) (h : ¬ ∃ n m, a = .nat n ∧ b = .nat m) :
    program.value 33 [a,b,p] = some .none := by
  rw [f_submod_value,body_f_submod]
  read
  cases a <;> cases b <;> simp_all [cmp,Value.none]
end LoomE3.Poly12
