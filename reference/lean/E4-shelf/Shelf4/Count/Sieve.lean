import Shelf4.Count.Fields
import Shelf.Prime.Lucas
namespace LoomE4.Count
open LoomE3.ShelfPrime (PrimeNat)
/-! The sieve of Eratosthenes on the bits of one number. No Loom here. `PrimeNat` is the word of program 08. -/

/-- What stands before p has its turn: the k below n, at least 2, without a divisor below p other than 1 and k itself. -/
def Alive (n p k : Nat) : Prop := k < n ∧ 2 ≤ k ∧ ∀ d, 2 ≤ d → d < p → d < k → ¬ d ∣ k

theorem small_divisor {k : Nat} (hk : 2 ≤ k) (h : ¬ PrimeNat k) : ∃ d, 2 ≤ d ∧ d < k ∧ d * d ≤ k ∧ d ∣ k := by
  obtain ⟨a, ⟨b, rfl⟩, h1, h2⟩ : ∃ d, d ∣ k ∧ d ≠ 1 ∧ d ≠ k := by
    apply Classical.byContradiction
    intro hn
    refine h ⟨hk, fun d hd => ?_⟩
    apply Classical.byContradiction
    intro hc
    exact hn ⟨d, hd, fun e => hc (.inl e), fun e => hc (.inr e)⟩
  have ha0 : a ≠ 0 := by rintro rfl; simp at hk
  have hb0 : b ≠ 0 := by rintro rfl; simp at hk
  have hb1 : b ≠ 1 := by rintro rfl; simp at h2
  have ha : a * 2 ≤ a * b := Nat.mul_le_mul_left a (by omega)
  have hb : 2 * b ≤ a * b := Nat.mul_le_mul_right b (by omega)
  by_cases hab : a ≤ b
  · exact ⟨a, by omega, by omega, Nat.mul_le_mul_left a hab, ⟨b, rfl⟩⟩
  · exact ⟨b, by omega, by omega, Nat.mul_le_mul_right b (by omega), ⟨a, Nat.mul_comm a b⟩⟩

/-- When p·p has reached n, exactly the primes below n are left. -/
theorem alive_end {n p k : Nat} (hs : n ≤ p * p) : Alive n p k ↔ k < n ∧ PrimeNat k := by
  constructor
  · intro h
    refine ⟨h.1, Classical.byContradiction fun hn => ?_⟩
    obtain ⟨d, hd, hdk, hsq, hdiv⟩ := small_divisor h.2.1 hn
    refine h.2.2 d hd (Classical.byContradiction fun hp => ?_) hdk hdiv
    have := Nat.mul_le_mul (show p ≤ d by omega) (show p ≤ d by omega)
    have := h.1
    omega
  · rintro ⟨hk, h⟩
    exact ⟨hk, h.1, fun d hd _ hdk hdiv => by rcases h.2 d hdiv with e | e <;> omega⟩

/-- Among what still stands, the multiples of p above p begin at p·p. -/
theorem alive_square {n p k : Nat} (hp : 2 ≤ p) (h : Alive n p k) (hd : p ∣ k) (hk : p < k) : p * p ≤ k := by
  obtain ⟨m, rfl⟩ := hd
  have hm : 2 ≤ m := by
    apply Classical.byContradiction
    intro hm
    have := Nat.mul_le_mul_left p (show m ≤ 1 by omega)
    omega
  refine Nat.mul_le_mul_left p (Classical.byContradiction fun hc => ?_)
  have : 2 * m ≤ p * m := Nat.mul_le_mul_right m hp
  exact h.2.2 m hm (by omega) (by omega) ⟨p, Nat.mul_comm p m⟩

theorem alive_next {n p k : Nat} (hp : 2 ≤ p) : Alive n (p + 1) k ↔ Alive n p k ∧ ¬ (p * p ≤ k ∧ p ∣ k) := by
  constructor
  · intro h
    refine ⟨⟨h.1, h.2.1, fun d hd hdp => h.2.2 d hd (by omega)⟩, fun ⟨hk, hd⟩ => ?_⟩
    have := Nat.mul_le_mul_left p hp
    exact h.2.2 p hp (by omega) (by omega) hd
  · rintro ⟨h, hn⟩
    refine ⟨h.1, h.2.1, fun d hd hdp hdk hdiv => ?_⟩
    by_cases e : d = p
    · subst e; exact hn ⟨alive_square hp h hdiv hdk, hdiv⟩
    · exact h.2.2 d hd (by omega) hdk hdiv

/-- A p that has been struck out has nothing left to strike. -/
theorem alive_skip {n p k : Nat} (hp : 2 ≤ p) (hpn : p < n) (h : ¬ Alive n p p) : Alive n (p + 1) k ↔ Alive n p k := by
  rw [alive_next hp]
  refine ⟨fun h => h.1, fun hk => ⟨hk, fun ⟨hs, hd⟩ => h ⟨hpn, hp, fun d hd2 hdp _ hdd => ?_⟩⟩⟩
  have := Nat.mul_le_mul_left p hp
  exact hk.2.2 d hd2 hdp (by omega) (Nat.dvd_trans hdd hd)

/-- The two steps of the program: strike out, and the loop. -/
def strike (p sq n a : Nat) : Nat := a ^^^ (a &&& (repeatMask 1 p (n - sq) <<< sq))

def sieve (n p a : Nat) : Nat :=
  if _h : p * p < n then sieve n (p + 1) (if a &&& (1 <<< p) = 0 then a else strike p (p * p) n a) else a
termination_by n - p
decreasing_by
  have : p < n := by
    by_cases h0 : p = 0
    · subst h0; omega
    · have := Nat.mul_le_mul_left p (show 1 ≤ p by omega); omega
  omega

/-- The bits of a are what stands before p has its turn. -/
def Bits (n p a : Nat) : Prop := ∀ k, a.testBit k = true ↔ Alive n p k

theorem strike_bits {n p a : Nat} (hp : 2 ≤ p) (h : Bits n p a) : Bits n (p + 1) (strike p (p * p) n a) := by
  intro k
  rw [alive_next hp, ← h k]
  unfold strike
  rw [Nat.testBit_xor, Nat.testBit_and, Nat.testBit_shiftLeft]
  cases ha : a.testBit k
  · simp
  · have hk := ((h k).mp ha).1
    by_cases hs : p * p ≤ k
    · rw [multiple_bits p (n - p * p) (k - p * p) (by omega) (by omega), period_sub (Nat.dvd_mul_right p p) hs]
      simp [hs, Nat.dvd_iff_mod_eq_zero]
    · simp [hs]

theorem and_bit {a p : Nat} : a &&& (1 <<< p) = 0 ↔ a.testBit p = false := by
  rw [Nat.shiftLeft_eq, Nat.one_mul]
  constructor
  · intro h
    have := congrArg (·.testBit p) h
    simpa [Nat.testBit_and, Nat.testBit_two_pow] using this
  · intro h
    apply Nat.eq_of_testBit_eq
    intro i
    by_cases e : p = i
    · subst e; simp [Nat.testBit_and, h]
    · simp [Nat.testBit_and, e]

theorem sieve_bits {n p a : Nat} (hp : 2 ≤ p) (h : Bits n p a) (k : Nat) : (sieve n p a).testBit k = true ↔ k < n ∧ PrimeNat k := by
  rw [sieve]
  split
  · next hs =>
    have hpn : p < n := by have := Nat.mul_le_mul_left p hp; omega
    refine sieve_bits (by omega) ?_ k
    split
    · next h0 =>
      intro j
      rw [h j, alive_skip hp hpn fun hq => ?_]
      rw [and_bit] at h0
      simp [(h p).mpr hq] at h0
    · exact strike_bits hp h
  · exact (h k).trans (alive_end (by omega))
termination_by n - p

/-- The row before the first turn: all bits below n but those of 0 and 1. -/
theorem first_bits {n : Nat} (hn : 2 ≤ n) : Bits n 2 (2 ^ n - 4) := by
  intro k
  obtain ⟨m, rfl⟩ := Nat.exists_eq_add_of_le hn
  have he : 2 ^ (2 + m) - 4 = 2 ^ 2 * (2 ^ m - 1) := by rw [Nat.pow_add, Nat.mul_sub_one]
  rw [he, Nat.testBit_two_pow_mul, Nat.testBit_two_pow_sub_one]
  simp only [Bool.and_eq_true, decide_eq_true_eq, Alive]
  exact ⟨fun h => ⟨by omega, h.1, by omega⟩, fun h => ⟨h.2.1, by omega⟩⟩

/-- All primes below n, each once, in order. -/
noncomputable def primesBelow (n : Nat) : List Nat := by
  classical exact (List.range n).filter fun k => decide (PrimeNat k)

theorem mem_primesBelow {n q : Nat} : q ∈ primesBelow n ↔ q < n ∧ PrimeNat q := by simp [primesBelow]
theorem primesBelow_nodup (n : Nat) : (primesBelow n).Nodup := List.Pairwise.filter _ List.nodup_range

theorem bitCount_filter (n z : Nat) : bitCount n z = ((List.range n).filter (z.testBit ·)).length := by
  induction n with
  | zero => rfl
  | succ n ih => rw [bitCount, ih, List.range_succ, List.filter_append]; cases h : z.testBit n <;> simp [h]

/-- The whole computation of the program on a number of at least 2. -/
theorem count_primes {n : Nat} (hn : 2 ≤ n) : fold (sieve n 2 (2 ^ n - 4)) 1 n = (primesBelow n).length := by
  have hb := sieve_bits (Nat.le_refl 2) (first_bits hn)
  rw [fold_correct, bitCount_filter, primesBelow]
  · congr 1
    apply List.filter_congr
    intro k hk
    rw [Bool.eq_iff_iff, hb k]
    simp [List.mem_range.mp hk]
  · exact Nat.lt_pow_two_of_testBit _ fun k hk => by
      cases h : (sieve n 2 (2 ^ n - 4)).testBit k
      · rfl
      · have := ((hb k).mp h).1; omega

theorem primesBelow_small {n : Nat} (hn : n ≤ 2) : (primesBelow n).length = 0 := by
  rw [List.length_eq_zero_iff, List.eq_nil_iff_forall_not_mem]
  intro q hq
  have h := mem_primesBelow.mp hq
  have := h.2.1
  omega
end LoomE4.Count
