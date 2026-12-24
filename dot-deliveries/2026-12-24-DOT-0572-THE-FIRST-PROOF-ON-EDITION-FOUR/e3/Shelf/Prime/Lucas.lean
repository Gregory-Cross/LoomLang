/-
Why the certificate of program 08 shows that n is prime. Nothing here speaks of programs.

If g^(n−1) = 1 modulo n, and g^((n−1)/q) ≠ 1 for every prime factor q of n − 1, then the powers g^0, …, g^(n−2) leave n − 1
different rests, none of them 0. A divisor d of n with 1 < d < n would have to be missing among them too: too many are missing.
The criterion goes back to É. Lucas; the form that looks at the prime factors alone is usually credited to D. H. Lehmer (1927);
the tree with a certificate for each q is V. R. Pratt's (1975). The proof below uses Lean's core library only.
-/
namespace LoomE3.ShelfPrime

/-- n is prime: at least 2, and divided only by 1 and itself. -/
def PrimeNat (n : Nat) : Prop := 2 ≤ n ∧ ∀ d : Nat, d ∣ n → d = 1 ∨ d = n

theorem twoPrime : PrimeNat 2 := by
  refine ⟨by omega, fun d hd => ?_⟩
  have h := Nat.le_of_dvd (by omega) hd
  have : d ≠ 0 := fun h0 => by subst h0; simp at hd
  omega

/-! ## Prime factors -/

/-- If some number has the property P, there is a least one. -/
theorem least (P : Nat → Prop) (m : Nat) (hm : P m) : ∃ d, P d ∧ ∀ i, i < d → ¬ P i := by
  induction m using Nat.strongRecOn with
  | ind m ih =>
    by_cases h : ∃ i, i < m ∧ P i
    · obtain ⟨i, hi, hp⟩ := h; exact ih i hi hp
    · exact ⟨m, hm, fun i hi hp => h ⟨i, hi, hp⟩⟩

theorem primeDivisor (m : Nat) (hm : 1 < m) : ∃ p, PrimeNat p ∧ p ∣ m := by
  obtain ⟨p, ⟨hp, hpm⟩, hmin⟩ := least (fun p => 1 < p ∧ p ∣ m) m ⟨hm, Nat.dvd_refl m⟩
  refine ⟨p, ⟨hp, fun d hd => ?_⟩, hpm⟩
  have := Nat.le_of_dvd (by omega) hd
  have := Nat.pos_of_dvd_of_pos hd (by omega)
  have := hmin d
  by_cases h : 1 < d ∧ d < p
  · exact absurd ⟨h.1, Nat.dvd_trans hd hpm⟩ (hmin d h.2)
  · omega

theorem prime_dvd_mul {p a b : Nat} (hp : PrimeNat p) (h : p ∣ a * b) : p ∣ a ∨ p ∣ b := by
  rcases hp.2 _ (Nat.gcd_dvd_left p a) with h1 | h1
  · exact .inr (Nat.Coprime.dvd_of_dvd_mul_left h1 h)
  · exact .inl (h1 ▸ Nat.gcd_dvd_right p a)

theorem not_dvd_one {p : Nat} (hp : PrimeNat p) : ¬ p ∣ 1 := fun h => by
  have := Nat.le_of_dvd (by omega) h; have := hp.1; omega

theorem prime_dvd_pow {p q k : Nat} (hp : PrimeNat p) (h : p ∣ q ^ k) : p ∣ q := by
  induction k with
  | zero => exact absurd h (not_dvd_one hp)
  | succ k ih => rw [Nat.pow_succ] at h; exact (prime_dvd_mul hp h).elim ih id

/-- What the certificate says about one prime factor q of n − 1. -/
structure Factor where
  q : Nat
  k : Nat
  t : Nat

/-- The product of all q^k. -/
def product : List Factor → Nat
  | [] => 1
  | r :: rs => r.q ^ r.k * product rs

/-- t is (n − 1)/q, and g^t isn't 1 modulo n. -/
def FactorOK (n g : Nat) (r : Factor) : Prop := PrimeNat r.q ∧ r.q * r.t = n - 1 ∧ g ^ r.t % n ≠ 1

theorem prime_dvd_product {p n g : Nat} (hp : PrimeNat p) (rs : List Factor) (hr : ∀ r ∈ rs, FactorOK n g r)
    (h : p ∣ product rs) : ∃ r ∈ rs, p = r.q := by
  induction rs with
  | nil => exact absurd h (not_dvd_one hp)
  | cons r rs ih =>
    rcases prime_dvd_mul hp h with h | h
    · rcases (hr r (by simp)).1.2 p (prime_dvd_pow hp h) with he | he
      · have := hp.1; omega
      · exact ⟨r, by simp, he⟩
    · obtain ⟨s, hs, he⟩ := ih (fun r h => hr r (by simp [h])) h
      exact ⟨s, by simp [hs], he⟩

/-! ## The powers of g -/

theorem power_multiple {n g d : Nat} (hn : 1 < n) (hd : g ^ d % n = 1) (k : Nat) : g ^ (d * k) % n = 1 := by
  rw [Nat.pow_mul, Nat.pow_mod, hd, Nat.one_pow, Nat.mod_eq_of_lt hn]

/-- The least exponent that gives 1 divides every exponent that gives 1. -/
theorem least_dvd {n g d k : Nat} (hn : 1 < n) (hd : 0 < d) (h1 : g ^ d % n = 1)
    (hmin : ∀ i, i < d → ¬ (0 < i ∧ g ^ i % n = 1)) (hk : g ^ k % n = 1) : d ∣ k := by
  have h : g ^ (k % d) % n = 1 := by
    rw [← Nat.div_add_mod k d, Nat.pow_add, Nat.mul_mod, power_multiple hn h1, Nat.one_mul, Nat.mod_mod] at hk
    exact hk
  have := hmin _ (Nat.mod_lt k hd)
  exact Nat.dvd_of_mod_eq_zero (by omega)

/-- With the certificate, no exponent below n − 1 gives 1, but for 0. -/
theorem order_full {n g : Nat} (hn : 1 < n) (rs : List Factor) (hr : ∀ r ∈ rs, FactorOK n g r) (hp : product rs = n - 1)
    (h1 : g ^ (n - 1) % n = 1) (i : Nat) (hi : 0 < i) (hin : i < n - 1) : g ^ i % n ≠ 1 := by
  obtain ⟨d, ⟨hd, hd1⟩, hmin⟩ := least (fun d => 0 < d ∧ g ^ d % n = 1) (n - 1) ⟨by omega, h1⟩
  obtain ⟨k, hk⟩ := least_dvd hn hd hd1 hmin h1
  have hk0 : k ≠ 0 := fun h => by subst h; omega
  have hk1 : k = 1 := by
    apply Classical.byContradiction; intro h
    obtain ⟨p, hpp, j, hj⟩ := primeDivisor k (by omega)
    have e : n - 1 = p * (d * j) := by rw [hk, hj, Nat.mul_left_comm]
    obtain ⟨r, hrs, rfl⟩ := prime_dvd_product hpp rs hr (hp ▸ e ▸ Nat.dvd_mul_right p _)
    obtain ⟨_, ht, hne⟩ := hr r hrs
    have : r.t = d * j := Nat.eq_of_mul_eq_mul_left (by have := hpp.1; omega) (ht.trans e)
    exact hne (this ▸ power_multiple hn hd1 j)
  subst hk1
  exact fun h => hmin i (by omega) ⟨hi, h⟩

theorem nodup_map {f : Nat → Nat} {xs : List Nat} (h : xs.Nodup) (inj : ∀ a ∈ xs, ∀ b ∈ xs, f a = f b → a = b) :
    (xs.map f).Nodup := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    rw [List.nodup_cons] at h
    rw [List.map_cons, List.nodup_cons]
    refine ⟨fun hm => ?_, ih h.2 fun a ha b hb => inj a (by simp [ha]) b (by simp [hb])⟩
    obtain ⟨a, ha, he⟩ := List.mem_map.1 hm
    exact h.1 (inj a (by simp [ha]) x (by simp) he ▸ ha)

/-- A g whose first power 1 comes at n − 1 exists only if n is prime. -/
theorem prime_of_order {n g : Nat} (hn : 1 < n) (h1 : g ^ (n - 1) % n = 1) (ho : ∀ i, 0 < i → i < n - 1 → g ^ i % n ≠ 1) :
    PrimeNat n := by
  refine ⟨hn, fun d hd => ?_⟩
  have hdn := Nat.le_of_dvd (by omega) hd
  have hd0 := Nat.pos_of_dvd_of_pos hd (by omega)
  apply Classical.byContradiction; intro hne
  -- a common divisor of n and a power below divides 1
  have away {a e} (ha : a < n - 1) (he : e ∣ n) (h : e ∣ g ^ a % n) : e ∣ 1 := by
    have h2 : e ∣ g ^ (n - 1) := by
      rw [← Nat.add_sub_cancel' (Nat.le_of_lt ha), Nat.pow_add]
      exact Nat.dvd_mul_right_of_dvd ((Nat.dvd_mod_iff he).1 h) _
    exact h1 ▸ (Nat.dvd_mod_iff he).2 h2
  have differ : ∀ a b, a < b → b < n - 1 → g ^ a % n ≠ g ^ b % n := by
    intro a b hab hb h
    have h3 : g ^ (b + (n - 1 - b)) % n = g ^ (a + (n - 1 - b)) % n := by rw [Nat.pow_add, Nat.pow_add, Nat.mul_mod, ← h, ← Nat.mul_mod]
    rw [Nat.add_sub_cancel' (Nat.le_of_lt hb), h1] at h3
    exact ho _ (by omega) (by omega) h3.symm
  let rests := (List.range (n - 1)).map fun a => g ^ a % n
  let others := ((List.range n).erase 0).erase d
  have hs : rests ⊆ others := by
    intro x hx
    obtain ⟨a, ha, rfl⟩ := List.mem_map.1 hx
    have ha := List.mem_range.1 ha
    refine (List.mem_erase_of_ne fun h => ?_).2 ((List.mem_erase_of_ne fun h => ?_).2 (List.mem_range.2 (Nat.mod_lt _ (by omega))))
    · have := Nat.le_of_dvd (by omega) (away ha hd (h ▸ Nat.dvd_refl d)); omega
    · have := Nat.le_of_dvd (by omega) (away ha (Nat.dvd_refl n) (h ▸ Nat.dvd_zero n)); omega
  have hu : rests.Nodup := nodup_map List.nodup_range fun a ha b hb h => by
    have ha := List.mem_range.1 ha
    have hb := List.mem_range.1 hb
    rcases Nat.lt_trichotomy a b with h' | h' | h'
    · exact absurd h (differ a b h' hb)
    · exact h'
    · exact absurd h.symm (differ b a h' ha)
  have hl := hu.length_le_of_subset hs
  have m0 : 0 ∈ List.range n := List.mem_range.2 (by omega)
  have md : d ∈ (List.range n).erase 0 := (List.mem_erase_of_ne (by omega)).2 (List.mem_range.2 (by omega))
  simp only [rests, others, List.length_map, List.length_range, List.length_erase_of_mem m0, List.length_erase_of_mem md] at hl
  omega

/-- The criterion. -/
theorem lucas {n g : Nat} (hn : 1 < n) (rs : List Factor) (hr : ∀ r ∈ rs, FactorOK n g r) (hp : product rs = n - 1)
    (h1 : g ^ (n - 1) % n = 1) : PrimeNat n :=
  prime_of_order hn h1 (order_full hn rs hr hp h1)

end LoomE3.ShelfPrime
