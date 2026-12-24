import Init
namespace Sieve604

/-- Definition as in the bound ShelfPrime arithmetic (clean/04-prime.patch). -/
def PrimeNat (n : Nat) : Prop := 2 ≤ n ∧ ∀ d : Nat, d ∣ n → d = 1 ∨ d = n

def Alive (n p k : Nat) : Prop :=
  k < n ∧ 2 ≤ k ∧ ∀ d, 2 ≤ d → d < p → d < k → ¬ d ∣ k

theorem prime_no_proper {k : Nat} (h : PrimeNat k) :
    ∀ d, 2 ≤ d → d < k → ¬ d ∣ k := by
  intro d hd hk hdk
  rcases h.2 d hdk with he | he <;> omega

theorem proper_factor_pair {k : Nat} (hk : 2 ≤ k) (h : ¬ PrimeNat k) :
    ∃ a b : Nat, 2 ≤ a ∧ 2 ≤ b ∧ k = a*b := by
  classical
  have hex : ∃ d : Nat, d ∣ k ∧ d ≠ 1 ∧ d ≠ k := by
    apply Classical.byContradiction
    intro hn
    apply h
    refine ⟨hk, fun d hd => ?_⟩
    by_cases h1 : d = 1
    · exact Or.inl h1
    · by_cases h2 : d = k
      · exact Or.inr h2
      · exact False.elim (hn ⟨d,hd,h1,h2⟩)
  obtain ⟨a,ha,h1,h2⟩ := hex
  obtain ⟨b,hb⟩ := ha
  have ha0 : a ≠ 0 := by
    intro e
    simp [e] at hb
    omega
  have hb0 : b ≠ 0 := by
    intro e
    simp [e] at hb
    omega
  have hb1 : b ≠ 1 := by
    intro e
    simp [e] at hb
    omega
  exact ⟨a,b,by omega,by omega,hb⟩

/-- Composite with k>=2 has a proper divisor at most sqrt(k); prove by
    taking the smaller of a nontrivial factor pair. -/
theorem small_divisor {k : Nat} (hk : 2 ≤ k) (h : ¬ PrimeNat k) :
    ∃ d : Nat, 2 ≤ d ∧ d < k ∧ d*d ≤ k ∧ d ∣ k := by
  obtain ⟨a,b,ha,hb,hk'⟩ := proper_factor_pair hk h
  by_cases hab : a ≤ b
  · refine ⟨a,ha,?_,?_,⟨b,hk'⟩⟩
    · have hmul := Nat.mul_le_mul_left a hb
      rw [← hk'] at hmul
      omega
    · rw [hk']
      exact Nat.mul_le_mul_left a hab
  · have hba : b ≤ a := by omega
    refine ⟨b,hb,?_,?_,⟨a, by rw [hk',Nat.mul_comm]⟩⟩
    · have hmul := Nat.mul_le_mul_right b ha
      rw [← hk'] at hmul
      omega
    · rw [hk']
      exact Nat.mul_le_mul_right b hba

theorem advance {n p k : Nat} (hp : 2 ≤ p) :
    Alive n (p+1) k ↔ Alive n p k ∧ ¬ (p < k ∧ p ∣ k) := by
  constructor
  · intro h
    refine ⟨⟨h.1,h.2.1,?_⟩,?_⟩
    · exact fun d hd hdp hdk => h.2.2 d hd (by omega) hdk
    · intro h'
      exact h.2.2 p hp (by omega) h'.1 h'.2
  · rintro ⟨h,hn⟩
    refine ⟨h.1,h.2.1,fun d hd hdp hdk hdiv => ?_⟩
    by_cases hlt : d < p
    · exact h.2.2 d hd hlt hdk hdiv
    · have e : d=p := by omega
      subst d
      exact hn ⟨hdk,hdiv⟩

theorem stop_correct {n p k : Nat} (hs : n ≤ p*p) :
    Alive n p k ↔ k < n ∧ PrimeNat k := by
  classical
  constructor
  · intro h
    refine ⟨h.1, ?_⟩
    apply Classical.byContradiction
    intro hnp
    obtain ⟨d,hd,hdk,hsq,hdiv⟩ := small_divisor h.2.1 hnp
    have hdp : d < p := by
      apply Classical.byContradiction
      intro hnd
      have hpd : p ≤ d := by omega
      have hm := Nat.mul_le_mul hpd hpd
      have hkn := h.1
      omega
    exact h.2.2 d hd hdp hdk hdiv
  · rintro ⟨hkn,h⟩
    exact ⟨hkn,h.1,fun d hd _ hdk => prime_no_proper h d hd hdk⟩

def all (n : Nat) : Nat := 2^n - 1
def initial (n : Nat) : Nat := all n ^^^ 3
def MaskSpec (n p m : Nat) : Prop := ∀ k, k<n → (m.testBit k=true ↔ p<k ∧ p∣k)
def BitsAlive (n p z : Nat) : Prop := ∀ k, z.testBit k=true ↔ Alive n p k
def strike (n z m : Nat) : Nat := z &&& (all n ^^^ m)

theorem initial_correct {n : Nat} (hn : 2 ≤ n) : BitsAlive n 2 (initial n) := by
  intro k
  unfold initial all
  rw [Nat.testBit_xor,Nat.testBit_two_pow_sub_one]
  have h3 : (3 : Nat).testBit k = decide (k<2) := Nat.testBit_two_pow_sub_one 2 k
  rw [h3]
  unfold Alive
  by_cases hkn : k<n <;> by_cases hk2 : k<2 <;>
    simp_all <;> omega

theorem strike_correct {n p z m : Nat} (hp : 2≤p)
    (hz : BitsAlive n p z) (hm : MaskSpec n p m) :
    BitsAlive n (p+1) (strike n z m) := by
  intro k
  rw [advance hp]
  unfold strike all
  rw [Nat.testBit_and,Nat.testBit_xor,Nat.testBit_two_pow_sub_one]
  by_cases hkn : k<n
  · have hmask := hm k hkn
    simp only [hkn,decide_true, Bool.true_xor, Bool.and_eq_true]
    constructor
    · rintro ⟨hl,hr⟩
      exact ⟨(hz k).mp hl, fun h => by have := hmask.mpr h; simp_all⟩
    · rintro ⟨hl,hr⟩
      refine ⟨(hz k).mpr hl, ?_⟩
      cases e : m.testBit k
      · rfl
      · exact False.elim (hr (hmask.mp e))
  · have hnz : z.testBit k=false := by
      cases e : z.testBit k
      · rfl
      · exact False.elim (hkn ((hz k).mp e).1)
    simp only [hnz,Bool.false_and,Bool.false_eq_true,false_iff]
    exact fun h => hkn h.1.1

def loop (n : Nat) (mask : Nat → Nat) : Nat → Nat → Nat → Nat
  | 0,_,z => z
  | fuel+1,p,z =>
      if p*p<n then loop n mask fuel (p+1) (strike n z (mask p)) else z

theorem loop_correct (n : Nat) (mask : Nat → Nat) (fuel p z : Nat)
    (hp : 2≤p) (hcover : n≤p+fuel) (hz : BitsAlive n p z)
    (hm : ∀ p, 2≤p → p*p<n → MaskSpec n p (mask p)) :
    ∀ k, (loop n mask fuel p z).testBit k=true ↔ k<n ∧ PrimeNat k := by
  induction fuel generalizing p z with
  | zero =>
      have hmul := Nat.mul_le_mul_left p (show 1≤p by omega)
      simp only [Nat.mul_one] at hmul
      intro k
      exact (hz k).trans (stop_correct (by omega))
  | succ fuel ih =>
      by_cases h : p*p<n
      · simp only [loop,h,ite_true]
        exact ih (p+1) (strike n z (mask p)) (by omega) (by omega)
          (strike_correct hp hz (hm p hp h))
      · simp only [loop,h,ite_false]
        intro k
        exact (hz k).trans (stop_correct (by omega))

def sieve (n : Nat) (mask : Nat → Nat) : Nat :=
  if n<2 then 0 else loop n mask n 2 (initial n)

theorem sieve_correct (n : Nat) (mask : Nat → Nat)
    (hm : ∀ p, 2≤p → p*p<n → MaskSpec n p (mask p)) :
    ∀ k, (sieve n mask).testBit k=true ↔ k<n ∧ PrimeNat k := by
  intro k
  by_cases h:n<2
  · simp only [sieve,h,ite_true,Nat.zero_testBit,Bool.false_eq_true,false_iff]
    intro hk
    have := hk.2.1
    omega
  · simp only [sieve,h,ite_false]
    exact loop_correct n mask n 2 (initial n) (by omega) (by omega)
      (initial_correct (by omega)) hm k

def bitCount : Nat → Nat → Nat
  | 0,_ => 0
  | n+1,z => bitCount n z + if z.testBit n then 1 else 0

noncomputable def countWhere (P : Nat → Prop) : Nat → Nat
  | 0 => 0
  | n+1 => countWhere P n + @ite Nat (P n) (Classical.propDecidable _) 1 0

noncomputable def primeCount (n : Nat) : Nat := countWhere PrimeNat n

theorem count_correct (P : Nat → Prop) (n z : Nat)
    (h : ∀ k, k<n → (z.testBit k=true ↔ P k)) :
    bitCount n z = countWhere P n := by
  classical
  induction n with
  | zero => rfl
  | succ n ih =>
      have he := ih (fun k hk => h k (by omega))
      have hn := h n (by omega)
      rw [bitCount,countWhere,he]
      split <;> split <;> simp_all

theorem answer_correct (n : Nat) (mask : Nat → Nat)
    (hm : ∀ p, 2≤p → p*p<n → MaskSpec n p (mask p)) :
    bitCount n (sieve n mask) = primeCount n := by
  apply count_correct
  intro k hk
  have h := sieve_correct n mask hm k
  exact ⟨fun hz => (h.mp hz).2, fun hp => h.mpr ⟨hk,hp⟩⟩

end Sieve604
#print axioms Sieve604.answer_correct
