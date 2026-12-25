import Init
/-
The first columns: digit j of column i is digit i of j. Each is made from a short pattern by doubling.
-/
namespace LoomE4.Network

/-- v holds digit i of each j < a, at place j. -/
def Column (i a v : Nat) : Prop := ∀ j, v.testBit j = (decide (j < a) && j.testBit i)

theorem seed (i : Nat) : Column i (2^i+2^i) (((2^(2^i))-1) <<< (2^i)) := by
  intro j
  let h := 2^i
  have hp : 0 < h := Nat.two_pow_pos i
  change (((2^h)-1) <<< h).testBit j = (decide (j < h+h)&&j.testBit i)
  rw [Nat.testBit_shiftLeft, Nat.testBit_two_pow_sub_one]
  by_cases hj : j < h
  · have hh: j.testBit i = false := Nat.testBit_lt_two_pow hj
    simp [Nat.not_le_of_gt hj, hh]
  · have hge : h ≤ j := by omega
    by_cases hj2 : j < h+h
    · have hsub : j-h < h := by omega
      have hEq : h+(j-h) = j := by omega
      have hb : (j-h).testBit i = false := Nat.testBit_lt_two_pow hsub
      have hc : j.testBit i = true := by
        rw [← hEq]
        exact (by simpa [h, hb] using Nat.testBit_two_pow_add_eq (j-h) i)
      simp [hge, hsub, hj2, hc]
    · have hsub : ¬j-h < h := by omega
      simp [hj2, hsub]

theorem period (i a j : Nat) (hd : i < a) : (2^a+j).testBit i = j.testBit i :=
  Nat.testBit_two_pow_add_gt hd j

theorem expand {i a v : Nat} (hi : i < a) (h : Column i (2^a) v) :
    Column i (2^(a+1)) (v ||| (v <<< (2^a))) := by
  intro j
  rw [Nat.testBit_or, Nat.testBit_shiftLeft, h j, h (j-2^a), Nat.pow_succ]
  by_cases hj : j < 2^a
  · have h2 : j < 2^a*2 := by omega
    simp [hj, h2, show ¬2^a ≤ j by omega]
  · have hjge : 2^a ≤ j := by omega
    by_cases hj2 : j < 2^a*2
    · have hsub : j-2^a < 2^a := by omega
      have he : 2^a+(j-2^a) = j := by omega
      have hb : (j-2^a).testBit i = j.testBit i := by
        have h0 := period i a (j-2^a) hi
        rw [he] at h0
        exact h0.symm
      simp [hj, hjge, hsub, hj2, hb]
    · have hsub : ¬j-2^a < 2^a := by omega
      simp [hj, hjge, hsub, hj2]

theorem column_bounded {i a v : Nat} (h : Column i a v) : v < 2^a := by
  apply Nat.lt_pow_two_of_testBit
  intro j hj
  rw [h j]
  simp [Nat.not_lt_of_ge hj]

/-- The pattern of the first `span` places, repeated up to place n. For powers of two. -/
def repeatMask (n span v : Nat) : Nat :=
  if 0 < span ∧ span < n then repeatMask n (span+span) (v ||| (v <<< span)) else v
termination_by n-span
decreasing_by omega

theorem repeat_correct (n i a v : Nat) (hi : i < a) (ha : a ≤ n) (h : Column i (2^a) v) :
    Column i (2^n) (repeatMask (2^n) (2^a) v) := by
  rw [repeatMask]
  by_cases he : a = n
  · subst a
    simpa using h
  · have hh : a < n := by omega
    have hp : 2^a < 2^n := Nat.pow_lt_pow_right (by decide) hh
    rw [ite_eq_left ⟨Nat.two_pow_pos _, hp⟩]
    have hpow : 2^a+2^a = 2^(a+1) := by rw [Nat.pow_succ]; omega
    rw [hpow]
    exact repeat_correct n i (a+1) _ (by omega) (by omega) (expand hi h)
termination_by n-a
decreasing_by omega

/-- Column i of n: 2^i zeros, 2^i ones, and so on. -/
def makeColumn (n i : Nat) : Nat := repeatMask (2^n) (2^i+2^i) (((2^(2^i))-1) <<< (2^i))
theorem makeColumn_correct (n i : Nat) (hi : i < n) : Column i (2^n) (makeColumn n i) := by
  have hp : 2^i+2^i = 2^(i+1) := by rw [Nat.pow_succ]; omega
  unfold makeColumn
  rw [hp]
  apply repeat_correct n i (i+1) _ (by omega) (by omega)
  rw [← hp]
  exact seed i

end LoomE4.Network
