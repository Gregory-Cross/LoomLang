import Shelf4.Prim
import Shelf4.Prime.Program
/-
What the helpers of program 08 return: products, powers modulo n, and the capped product.
-/
namespace LoomE4.ShelfPrime
set_option maxRecDepth 30000
set_option maxHeartbeats 2000000
abbrev program := Generated.program
abbrev prodBody := Generated.body_prod
abbrev rowsBody := Generated.body_rows
abbrev primeBody := Generated.body_prime
abbrev checkBody := Generated.body_check
theorem mul_value (a b:Nat) : program.value 0 [.nat a,.nat b]=some (.nat (a*b)) := by
  rw [Generated.mul_value,Generated.body_mul]; rfl
theorem mmul_value (a b n:Nat) : program.value 1 [.nat a,.nat b,.nat n]=some (.nat (a*b%n)) := by
  rw [Generated.mmul_value,Generated.body_mmul]; rfl
theorem powbin_even (g e n acc:Nat) (h:e%2=0) :
    (acc*(g*g%n)^(e/2))%n=acc*g^e%n := by
  have he:e=2*(e/2):=by omega
  conv => rhs; rw [he,Nat.pow_mul,Nat.pow_two]
  rw [← Nat.mul_mod_mod acc,← Nat.pow_mod,Nat.mul_mod_mod]
theorem powbin_odd (g e n acc:Nat) (h:e%2=1) :
    ((acc*g%n)*(g*g%n)^(e/2))%n=acc*g^e%n := by
  have he:e=2*(e/2)+1:=by omega
  conv => rhs; rw [he,Nat.pow_succ,Nat.pow_mul,Nat.pow_two]
  rw [← Nat.mul_mod_mod (acc*g%n),← Nat.pow_mod,Nat.mul_mod_mod,Nat.mod_mul_mod]
  congr 1
  ac_rfl
theorem powbin_value (g e n acc:Nat) (hn:1<n) (ha:acc<n) :
    program.value 8 [.nat g,.nat e,.nat n,.nat acc] = some (.nat (acc*g^e%n)) := by
  rw [Generated.powbin_value,Generated.body_powbin]
  read
  simp only [cmp_nat,shr_nat,and_nat,Nat.shiftRight_eq_div_pow,Nat.pow_one,Nat.and_one_is_mod,mmul_value,Option.bind_some]
  by_cases he:e=0
  · subst e; simp [Nat.mod_eq_of_lt ha]
  · by_cases he1:e=1
    · subst e; simp [Nat.pow_one]
    · have he2:1<e:=by omega
      have h0:¬e<0:=by omega
      have h1:¬e<1:=by omega
      have hpar:¬e%2<0:=by omega
      simp only [h0,he,he1,h1,hpar,ite_false]
      rcases Nat.mod_two_eq_zero_or_one e with H | H
      · rw [H]; simp only [ite_true]
        rw [powbin_value _ (e/2) n acc hn ha,powbin_even _ _ _ _ H]
      · rw [H]; simp only [Nat.reduceEqDiff,ite_false]
        rw [powbin_value _ (e/2) n (acc*g%n) hn (Nat.mod_lt _ (by omega)),powbin_odd _ _ _ _ H]
termination_by e
theorem pow_value {g e n:Nat} (_hg:g<n) (hn:1<n) :
    program.value 2 [.nat g,.nat e,.nat n]=some (.nat (g^e%n)) := by
  rw [Generated.pow_value,Generated.body_pow]
  read
  rw [powbin_value g e n 1 hn hn]
  simp
theorem prod_def (vs) : program.value 3 vs=ev program.value vs prodBody := Generated.prod_value vs
def capped (lim acc q k : Nat) : Nat := if acc * q ^ k ≤ lim then acc * q ^ k else 0

theorem prod_value (lim acc q k : Nat) (ha : acc ≤ lim) (hq : 0 < q) :
    program.value 3 [.nat lim, .nat acc, .nat q, .nat k] = some (.nat (capped lim acc q k)) := by
  rw [prod_def,prodBody,Generated.body_prod]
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

end LoomE4.ShelfPrime
