import Sieve604
import Periodic604
namespace Sieve604

/-- The source uses subtract 3, not mask XOR 3, with n>=2. -/
theorem initial_eq_sub {n : Nat} (hn : 2≤n) : initial n = all n - 3 := by
  obtain ⟨m,rfl⟩ := Nat.exists_eq_add_of_le hn
  have he : all (2+m)-3 = 2^2*(2^m-1) := by
    unfold all
    rw [Nat.pow_add, Nat.mul_sub_one]
    change 4*2^m-1-3 = 4*2^m-4
    omega
  rw [he]
  apply Nat.eq_of_testBit_eq
  intro k
  unfold initial all
  rw [Nat.testBit_xor,Nat.testBit_two_pow_sub_one,Nat.testBit_two_pow_mul,Nat.testBit_two_pow_sub_one]
  have h3 : (3 : Nat).testBit k = decide (k<2) := Nat.testBit_two_pow_sub_one 2 k
  rw [h3]
  by_cases hk : k<2
  · have hkm : k<2+m := by omega
    simp [hk,hkm,show ¬2≤k by omega]
  · have hge : 2≤k := by omega
    by_cases hkm : k<2+m
    · have hx : k-2<m := by omega
      simp [hk,hge,hkm,hx]
    · have hx : ¬k-2<m := by omega
      simp [hk,hge,hkm,hx]

theorem multiple_strict {p k : Nat} (hp : 0<p) (hd : p∣k) :
    p<k ↔ p+p≤k := by
  constructor
  · intro h
    obtain ⟨q,hq⟩ := hd
    have hq2 : 2≤q := by
      by_cases h0:q=0
      · simp [h0] at hq
        omega
      · by_cases h1:q=1
        · simp [h1] at hq
          omega
        · omega
    have hm := Nat.mul_le_mul_left p hq2
    rw [← hq] at hm
    simp [Nat.mul_two] at hm
    exact hm
  · omega

theorem maskSpec_exact (n p : Nat) (hp : 2≤p) :
    MaskSpec n p (Periodic604.strike p n) := by
  intro k hk
  rw [Periodic604.strike_bit p n k (by omega)]
  simp only [hk,decide_true,Bool.true_and,Bool.and_eq_true,decide_eq_true_eq]
  rw [←Nat.dvd_iff_mod_eq_zero]
  constructor
  · rintro ⟨ha,hd⟩
    exact ⟨(multiple_strict (by omega) hd).mpr ha, hd⟩
  · rintro ⟨ha,hd⟩
    exact ⟨(multiple_strict (by omega) hd).mp ha, hd⟩

/-- Source loop using the square guard and increasing p, no fuel argument.
    The p>=2 hypothesis is carried in the correctness theorem; guard
    p*p<n itself proves p<n except p=0,1, where p<n still holds. -/
def sourceLoop (n p z : Nat) : Nat :=
  if p*p<n then sourceLoop n (p+1) (strike n z (Periodic604.strike p n)) else z
termination_by n-p
decreasing_by
  have hz : p < n := by
    by_cases h:p=0
    · simp_all
    · have hm := Nat.mul_le_mul_left p (show 1≤p by omega)
      simp only [Nat.mul_one] at hm
      omega
  omega

theorem sourceLoop_eq (n p z fuel : Nat) (hp : 2≤p) (hc : n≤p+fuel) :
    sourceLoop n p z = loop n (fun p => Periodic604.strike p n) fuel p z := by
  induction fuel generalizing p z with
  | zero =>
      have hm := Nat.mul_le_mul_left p (show 1≤p by omega)
      simp only [Nat.mul_one] at hm
      have hnot : ¬p*p<n := by omega
      rw [sourceLoop,ite_eq_right (by intro h; exact False.elim (hnot h))]
      rfl
  | succ fuel ih =>
      rw [sourceLoop]
      by_cases h:p*p<n
      · simp only [loop,h,ite_true]
        exact ih (p+1) _ (by omega) (by omega)
      · simp [loop,h]

def sourceSieve (n : Nat) : Nat :=
  if n<2 then 0 else sourceLoop n 2 (all n - 3)

theorem sourceSieve_eq (n : Nat) :
    sourceSieve n = sieve n (fun p => Periodic604.strike p n) := by
  unfold sourceSieve sieve
  by_cases h:n<2
  · simp [h]
  · simp only [h,ite_false]
    rw [← initial_eq_sub (show 2≤n by omega)]
    exact sourceLoop_eq n 2 (initial n) n (by omega) (by omega)

theorem sourceSieve_prime_bits (n k : Nat) :
    (sourceSieve n).testBit k=true ↔ k<n ∧ PrimeNat k := by
  rw [sourceSieve_eq]
  exact sieve_correct n _ (fun p hp _ => maskSpec_exact n p hp) k

theorem sourceAnswer_correct (n : Nat) :
    bitCount n (sourceSieve n) = primeCount n := by
  rw [sourceSieve_eq]
  exact answer_correct n _ (fun p hp _ => maskSpec_exact n p hp)

end Sieve604
#print axioms Sieve604.sourceAnswer_correct
