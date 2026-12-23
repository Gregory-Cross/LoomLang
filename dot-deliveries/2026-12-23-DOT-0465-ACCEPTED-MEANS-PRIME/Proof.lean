import Checker
namespace Card465

-- Elementary prime predicate: all natural divisors are trivial, n>1.
def Prime (n : Nat) : Prop := 1<n ∧ ∀ d : Nat, d ∣ n → d=1 ∨ d=n

theorem primeTwo : Prime 2 := by
  refine ⟨by decide, ?_⟩
  intro d hd
  have h := Nat.le_of_dvd (by decide : 0<2) hd
  have nz : d ≠ 0 := by intro h0; subst d; exact (by decide : ¬ (0 ∣ 2)) hd
  omega

theorem powmod_correct (a e n : Nat) (hn : 1<n) :
    powmod a e n = a^e % n := by
  induction e using Nat.strongRecOn with
  | ind e ih =>
    rw [powmod]
    split
    · rename_i he
      subst e
      simp [Nat.mod_eq_of_lt hn]
    · rename_i he
      have hh : e/2 < e := by omega
      simp only [Nat.shiftRight_eq_div_pow, Nat.pow_one, Nat.and_one_is_mod]
      rw [ih (e/2) hh]
      have hs : (a^(e/2)%n * (a^(e/2)%n))%n = a^(e/2+e/2)%n := by
        rw [Nat.pow_add, ← Nat.mul_mod]
      rw [hs]
      split
      · rename_i h0
        have hsum : e/2+e/2=e := by omega
        rw [hsum]
      · rename_i h0
        have hsum : e/2+e/2+1=e := by omega
        calc
          (a^(e/2+e/2)%n*a)%n = (a^(e/2+e/2)*a)%n := by
            rw [Nat.mul_mod, Nat.mod_mod]
            exact (Nat.mul_mod _ _ _).symm
          _ = a^e % n := by
            rw [← Nat.pow_succ]
            change a^(e/2+e/2+1)%n = a^e%n
            rw [hsum]

theorem gcdLoop_correct (x y : Nat) : gcdLoop x y = Nat.gcd x y := by
  induction y using Nat.strongRecOn generalizing x with
  | ind y ih =>
    rw [gcdLoop]
    split
    · rename_i h; subst y; simp
    · rename_i h
      rw [ih (x%y) (Nat.mod_lt _ (Nat.pos_of_ne_zero h)) y]
      calc
        y.gcd (x%y) = (x%y).gcd y := Nat.gcd_comm _ _
        _ = y.gcd x := (Nat.gcd_rec _ _).symm
        _ = x.gcd y := Nat.gcd_comm _ _

-- Product of congruences is a congruence.
theorem mul_congr {a b c d m : Nat} (h1 : a%m = b%m) (h2 : c%m = d%m) :
    (a*c)%m = (b*d)%m := by
  calc
    (a*c)%m = (a%m*(c%m))%m := Nat.mul_mod _ _ _
    _ = (b%m*(d%m))%m := by rw [h1,h2]
    _ = (b*d)%m := (Nat.mul_mod _ _ _).symm

-- Reduction of an exponent by a known period (no cancellation assumption).
theorem pow_period (b m t s : Nat) (hm : 1<m) (ht : b^t%m=1) :
    b^(t+s)%m = b^s%m := by
  rw [Nat.pow_add]
  calc
    (b^t*b^s)%m = (1*b^s)%m := mul_congr (ht.trans (Nat.mod_eq_of_lt hm).symm) rfl
    _ = b^s%m := by simp

theorem pow_period_multiple (b m t j : Nat) (hm : 1<m) (ht : b^t%m=1) :
    b^(t*j)%m=1 := by
  induction j with
  | zero => simp [Nat.mod_eq_of_lt hm]
  | succ j ih =>
    rw [Nat.mul_succ, Nat.add_comm, pow_period b m t (t*j) hm ht, ih]

-- Least positive witness exists below any positive supplied witness.
theorem leastPositive (P : Nat → Prop) (v : Nat) (hv : 0<v) (hp : P v) :
    ∃ t, 0<t ∧ t≤v ∧ P t ∧ ∀ s, 0<s → s<t → ¬P s := by
  classical
  induction v using Nat.strongRecOn with
  | ind v ih =>
    by_cases h : ∃ s, 0<s ∧ s<v ∧ P s
    · obtain ⟨s, hs, hs', hps⟩ := h
      obtain ⟨t, ht, hle, hpt, hmin⟩ := ih s hs' hs hps
      exact ⟨t, ht, by omega, hpt, hmin⟩
    · exact ⟨v, hv, Nat.le_refl _, hp, fun s hs hs' hp' => h ⟨s,hs,hs',hp'⟩⟩

-- A least positive period divides any period (Euclidean remainder).
theorem order_divides (b m t s : Nat) (hm : 1<m) (ht : 0<t)
    (hper : b^t%m=1)
    (hmin : ∀ j, 0<j → j<t → b^j%m≠1)
    (hs : b^s%m=1) : t∣s := by
  have hsum : t*(s/t)+s%t=s := Nat.div_add_mod _ _
  have h := pow_period b m (t*(s/t)) (s%t) hm (pow_period_multiple b m t (s/t) hm hper)
  rw [hsum,hs] at h
  have hlt := Nat.mod_lt s ht
  have hz : s%t=0 := by
    by_cases hz : s%t=0
    · exact hz
    · exact False.elim (hmin _ (Nat.pos_of_ne_zero hz) hlt h.symm)
  exact Nat.dvd_of_mod_eq_zero hz

-- A prime exponent q yielding 1, but nontrivial base, has order exactly q.
theorem primeOrder (b m q : Nat) (hm : 1<m) (hq : Prime q)
    (hb : b%m≠1) (hper : b^q%m=1) :
    ∀ j, 0<j → j<q → b^j%m≠1 := by
  obtain ⟨t, ht, hle, hpt, hmin⟩ :=
    leastPositive (fun j => b^j%m=1) q (Nat.lt_trans (by decide : 0<1) hq.1) hper
  have hd := order_divides b m t q hm ht hpt hmin hper
  have hcases := hq.2 t hd
  have htq : t=q := by
    rcases hcases with h|h
    · subst t; simp at hpt; exact False.elim (hb hpt)
    · exact h
  simpa [htq] using hmin

-- Distinct residues for indices below the first return to unity.
theorem residue_distinct (b m q i j : Nat) (hm : 1<m) (hper : b^q%m=1)
    (hmin : ∀ d, 0<d → d<q → b^d%m≠1)
    (hij : i<j) (hj : j<q) : b^i%m≠b^j%m := by
  intro h
  have hc := mul_congr (m:=m) h (rfl : b^(q-i)%m=b^(q-i)%m)
  rw [← Nat.pow_add, ← Nat.pow_add] at hc
  have h1 : i+(q-i)=q := by omega
  have h2 : j+(q-i)=q+(j-i) := by omega
  rw [h1,h2,hper,pow_period b m q (j-i) hm hper] at hc
  exact hmin _ (by omega) (by omega) hc.symm

-- Enumerate all q distinct residues in the m-element interval.
-- Nonzero residues can sharpen the bound, but q≤m suffices for q²>n.
theorem order_bound (b m q : Nat) (hm : 1<m) (hper : b^q%m=1)
    (hmin : ∀ j, 0<j → j<q → b^j%m≠1) : q≤m := by
  let L := (List.range q).map (fun j => b^j%m)
  have hn : L.Nodup := by
    unfold L List.Nodup
    rw [List.pairwise_iff_getElem]
    intro i j hi hj hij
    simp only [List.length_map,List.length_range] at hi hj
    simp only [List.getElem_map,List.getElem_range]
    exact residue_distinct b m q i j hm hper hmin hij hj
  have hs : L ⊆ List.range m := by
    intro x hx
    obtain ⟨i, hi, he⟩ := List.mem_map.mp hx
    rw [←he, List.mem_range]
    exact Nat.mod_lt _ (by omega)
  have h := List.Nodup.length_le_of_subset hn hs
  simpa [L] using h

-- Transfer the two checked residue facts to *any* nontrivial divisor m.
theorem pocklington_bound (n q k a m : Nat)
    (hn : 1<n) (hm : 1<m) (hd : m∣n) (hq : Prime q)
    (he : n=k*q+1) (hf : a^(n-1)%n=1)
    (hg : Nat.gcd (a^k%n-1) n = 1) : q≤m := by
  have hmn : a^(n-1)%m=1 := by
    have h := Nat.mod_mod_of_dvd (a^(n-1)) hd
    rw [hf, Nat.mod_eq_of_lt hm] at h
    exact h.symm
  have he' : n-1=k*q := by omega
  rw [he',Nat.pow_mul] at hmn
  have hb : (a^k)%m≠1 := by
    intro h
    have hr : ((a^k)%n)%m=1 := (Nat.mod_mod_of_dvd _ hd).trans h
    have hdif : m∣(a^k%n-1) := by
      have hdiv := Nat.div_add_mod (a^k%n) m
      rw [hr] at hdiv
      refine ⟨(a^k%n)/m, ?_⟩
      omega
    have hone : m∣1 := hg ▸ Nat.dvd_gcd hdif hd
    have hz := Nat.dvd_one.mp hone
    omega
  exact order_bound (a^k) m q hm hmn (primeOrder (a^k) m q hm hq hb hmn)

theorem pocklington (n q k a : Nat) (hq : Prime q)
    (hk : 0<k) (he : n=k*q+1) (hbig : n<q*q)
    (hf : a^(n-1)%n=1) (hg : Nat.gcd (a^k%n-1) n=1) : Prime n := by
  have hq1 := hq.1
  have hp : 0<k*q := Nat.mul_pos hk (by omega)
  have hn : 1<n := by omega
  refine ⟨hn, ?_⟩
  intro d hd
  by_cases h1 : d=1
  · exact Or.inl h1
  by_cases h2 : d=n
  · exact Or.inr h2
  have hd0 : d≠0 := by
    intro h0
    subst d
    obtain ⟨c,hc⟩ := hd
    simp at hc
    omega
  have hd1 : 1<d := by omega
  obtain ⟨c,hc⟩ := hd
  have hc0 : c≠0 := by intro h; subst c; simp at hc; omega
  have hc1' : c≠1 := by intro h; subst c; simp at hc; exact h2 hc.symm
  have hc1 : 1<c := by omega
  have hcd : c∣n := ⟨d, by rw [hc,Nat.mul_comm]⟩
  have hqd := pocklington_bound n q k a d hn hd1 ⟨c,hc⟩ hq he hf hg
  have hqc := pocklington_bound n q k a c hn hc1 hcd hq he hf hg
  have hmul := Nat.mul_le_mul hqd hqc
  rw [←hc] at hmul
  omega

theorem primeStep_sound (q : Nat) (r : Row) (hq : Prime q) (hs : primeStep q r=true) :
    Prime r.n := by
  unfold primeStep at hs
  split at hs <;> try contradiction
  split at hs <;> try contradiction
  split at hs <;> try contradiction
  split at hs <;> try contradiction
  split at hs <;> try contradiction
  split at hs <;> try contradiction
  split at hs <;> try contradiction
  rename_i hq' hk he hbig ha han hf
  have hn : 1<r.n := by omega
  rw [powmod_correct _ _ _ hn] at hf
  rw [gcdLoop_correct,powmod_correct _ _ _ hn] at hs
  exact pocklington r.n q r.k r.a hq hk he hbig hf (by simpa using hs)

theorem primeLoop_sound (rows : List Row) (q target : Nat) (hq : Prime q)
    (h : primeLoop rows q target=true) : Prime target := by
  induction rows generalizing q with
  | nil =>
    simp [primeLoop] at h
    subst target
    exact hq
  | cons r tail ih =>
    rw [primeLoop] at h
    split at h
    · rename_i hs
      exact ih r.n (primeStep_sound q r hq hs) h
    · contradiction

theorem prime_sound (rows : List Row) (target : Nat) (h : checkPrime rows target=true) :
    Prime target := primeLoop_sound rows 2 target primeTwo h

theorem factor_sound (target p q : Nat) (xs ys : List Row)
    (h : checkFactor target p q xs ys=true) :
    target=p*q ∧ Prime p ∧ Prime q := by
  unfold checkFactor at h
  split at h
  · rename_i hpq
    split at h
    · rename_i hx
      exact ⟨hpq.symm,prime_sound xs p hx,prime_sound ys q h⟩
    · contradiction
  · contradiction

#print axioms prime_sound
#print axioms factor_sound

theorem primeFive : Prime 5 := by
  refine ⟨by decide, ?_⟩
  intro d hd
  have hle := Nat.le_of_dvd (by decide : 0<5) hd
  have hne : d≠0 := by intro h; subst d; exact (by decide : ¬ (0 ∣ 5)) hd
  have hcases : d=1 ∨ d=2 ∨ d=3 ∨ d=4 ∨ d=5 := by omega
  rcases hcases with h|h|h|h|h
  · exact Or.inl h
  · subst d; exact False.elim ((by decide : ¬ (2∣5)) hd)
  · subst d; exact False.elim ((by decide : ¬ (3∣5)) hd)
  · subst d; exact False.elim ((by decide : ¬ (4∣5)) hd)
  · exact Or.inr h

theorem step_not_five (q : Nat) (r : Row) (hq : Prime q)
    (hs : primeStep q r=true) : r.n≠5 := by
  unfold primeStep at hs
  split at hs <;> try contradiction
  split at hs <;> try contradiction
  split at hs <;> try contradiction
  split at hs <;> try contradiction
  rename_i hq' hk he hbig
  intro h5
  have hd : q∣4 := ⟨r.k, by rw [Nat.mul_comm]; omega⟩
  have hle := Nat.le_of_dvd (by decide : 0<4) hd
  have hcases : q=2 ∨ q=3 ∨ q=4 := by omega
  rcases hcases with h|h|h
  · subst q; omega
  · subst q; exact (by decide : ¬ (3∣4)) hd
  · subst q
    have hh := hq.2 2 (by decide : 2∣4)
    omega

theorem loop_not_five (rows : List Row) (q : Nat) (hq : Prime q) (hne : q≠5) :
    primeLoop rows q 5 ≠ true := by
  induction rows generalizing q with
  | nil => simp [primeLoop,hne]
  | cons r tail ih =>
    intro h
    rw [primeLoop] at h
    split at h
    · rename_i hs
      exact ih r.n (primeStep_sound q r hq hs) (step_not_five q r hq hs) h
    · contradiction

theorem no_five (rows : List Row) : checkPrime rows 5 ≠ true :=
  loop_not_five rows 2 primeTwo (by decide)

#print axioms no_five

-- Explicit source cursor invariant: exactly one next row and source increment.
theorem cursor_step (rows : List Row) (i q target : Nat) (h : i<rows.length) :
    primeLoop (rows.drop i) q target =
      if primeStep q rows[i] then primeLoop (rows.drop (i+1)) rows[i].n target
      else false := by
  rw [List.drop_eq_getElem_cons h, primeLoop]

theorem cursor_final (rows : List Row) (q target : Nat) :
    primeLoop (rows.drop rows.length) q target = (q == target) := by
  simp [primeLoop]

end Card465
