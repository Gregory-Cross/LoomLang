import Init
/-
Finding a digit 1 in a number with 2^k digits, by halving.
-/
namespace LoomE4.Network

/-- lo plus the place of a digit 1 of `mask`: in the lower half if there is one, else in the upper. -/
def findMask : Nat → Nat → Nat → Nat
  | 0, _, lo => lo
  | k+1, mask, lo =>
    let h := 2^k
    let low := mask &&& (2^h-1)
    if low = 0 then findMask k (mask >>> h) (lo+h)
    else findMask k low lo

theorem findMask_correct (k mask lo : Nat) (hn : 0 < mask) (hb : mask < 2^(2^k)) :
    ∃ j, j < 2^k ∧ findMask k mask lo = lo+j ∧ mask.testBit j = true := by
  induction k generalizing mask lo with
  | zero =>
    have hm : mask = 1 := by simp at hb; omega
    subst mask
    exact ⟨0, by decide, by simp [findMask], by decide⟩
  | succ k ih =>
    let h := 2^k
    let low := mask &&& (2^h-1)
    have hpos : 0 < h := Nat.two_pow_pos k
    have hpow : 2^(2^(k+1)) = 2^h * 2^h := by
      rw [←Nat.pow_add, Nat.pow_succ]
      simp [h, Nat.mul_two]
    have hb' : mask < 2^h*2^h := by simpa only [hpow] using hb
    have hlo : low = mask%2^h := Nat.and_two_pow_sub_one_eq_mod _ _
    have hlow : low < 2^h := hlo ▸ Nat.mod_lt _ (Nat.two_pow_pos h)
    change ∃ j, j < 2^(k+1) ∧ (if low = 0 then findMask k (mask >>> h) (lo+h) else findMask k low lo) = lo+j ∧ mask.testBit j = true
    by_cases hz : low = 0
    · have hhi : mask >>> h < 2^h := by
        rw [Nat.shiftRight_eq_div_pow]
        exact (Nat.div_lt_iff_lt_mul (Nat.two_pow_pos h)).2 (by simpa [Nat.mul_comm] using hb')
      have hhigh : 0 < mask >>> h := by
        rw [Nat.shiftRight_eq_div_pow]
        by_cases hp : 0 < mask/2^h
        · exact hp
        · have hq : mask/2^h = 0 := Nat.eq_zero_of_not_pos hp
          have hm : mask%2^h = 0 := hlo ▸ hz
          have he := Nat.mod_add_div mask (2^h)
          simp [hq, hm] at he
          omega
      obtain ⟨j, hj, hr, ht⟩ := ih (mask >>> h) (lo+h) hhigh hhi
      refine ⟨h+j, ?_, ?_, ?_⟩
      · rw [Nat.pow_succ]; change j < h at hj; dsimp [h] at *; omega
      · simp [hz, hr, Nat.add_assoc]
      · simpa [Nat.testBit_shiftRight] using ht
    · obtain ⟨j, hj, hr, ht⟩ := ih low lo (Nat.pos_of_ne_zero hz) hlow
      refine ⟨j, ?_, by simp [hz, hr], ?_⟩
      · rw [Nat.pow_succ]; change j < h at hj; dsimp [h] at *; omega
      · change j < h at hj
        change (mask &&& (2^h-1)).testBit j = true at ht
        simp [hj] at ht
        exact ht

end LoomE4.Network
