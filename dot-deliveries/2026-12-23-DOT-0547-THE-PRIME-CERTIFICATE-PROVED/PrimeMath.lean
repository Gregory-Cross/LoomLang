import Lean
namespace ShelfPrime

def PrimeNat (n : Nat) : Prop :=
  2 ≤ n ∧ ∀ d : Nat, d ∣ n → d = 1 ∨ d = n

theorem twoPrime : PrimeNat 2 := by
  refine ⟨by decide, ?_⟩
  intro d hd
  have h := Nat.le_of_dvd (by decide : 0 < 2) hd
  obtain ⟨k,hk⟩ := hd
  by_cases h0 : d = 0
  · simp [h0] at hk
  · omega

theorem leastWitness (P : Nat → Prop) (m : Nat) (hm : P m) :
    ∃ d, P d ∧ ∀ i, i < d → ¬ P i := by
  induction m using Nat.strongRecOn with
  | ind m ih =>
    classical
    by_cases h : ∃ i, i < m ∧ P i
    · obtain ⟨i,hi,hpi⟩ := h
      exact ih i hi hpi
    · exact ⟨m,hm,fun i hi hpi => h ⟨i,hi,hpi⟩⟩

theorem primeDivisor (m : Nat) (hm : 1 < m) :
    ∃ p, PrimeNat p ∧ p ∣ m := by
  obtain ⟨p,⟨hp,hpd⟩,hmin⟩ := leastWitness (fun p => 1 < p ∧ p ∣ m) m ⟨hm,Nat.dvd_refl m⟩
  refine ⟨p,⟨by omega,?_⟩,hpd⟩
  intro d hd
  have hdle := Nat.le_of_dvd (by omega : 0 < p) hd
  by_cases h1 : d = 1
  · exact Or.inl h1
  · right
    apply Classical.byContradiction; intro hne
    have hlt : d < p := by omega
    have hpos : d > 0 := by
      obtain ⟨k,hk⟩ := hd
      apply Classical.byContradiction; intro hz
      have : d = 0 := by omega
      simp [this] at hk
      omega
    exact hmin d hlt ⟨by omega,Nat.dvd_trans hd hpd⟩

theorem primeDvdMul {p a b : Nat} (hp : PrimeNat p) (h : p ∣ a*b) :
    p ∣ a ∨ p ∣ b := by
  by_cases ha : p ∣ a
  · exact Or.inl ha
  · right
    have hg : Nat.gcd p a = 1 := by
      rcases hp.2 _ (Nat.gcd_dvd_left p a) with h1 | h2
      · exact h1
      · exact False.elim (ha (h2 ▸ Nat.gcd_dvd_right p a))
    exact Nat.Coprime.dvd_of_dvd_mul_left hg h

theorem primeDvdPow {p q k : Nat} (hp : PrimeNat p) (h : p ∣ q^k) : p ∣ q := by
  induction k with
  | zero =>
    have hh : p ∣ 1 := by simpa using h
    have := Nat.le_of_dvd (by decide : 0 < 1) hh
    have := hp.1
    omega
  | succ k ih =>
    rw [Nat.pow_succ] at h
    exact (primeDvdMul hp h).elim ih id

structure Row where
  q : Nat
  k : Nat
  t : Nat

def product : List Row → Nat
  | [] => 1
  | r :: rs => r.q ^ r.k * product rs

def RowOK (n g : Nat) (r : Row) : Prop :=
  PrimeNat r.q ∧ 0 < r.k ∧ 0 < r.t ∧ r.q*r.t=n-1 ∧ g^r.t % n ≠ 1

theorem primeDvdProduct {p n g : Nat} (hp : PrimeNat p) (rs : List Row)
    (hr : ∀ r ∈ rs, RowOK n g r) (h : p ∣ product rs) :
    ∃ r ∈ rs, p = r.q := by
  induction rs with
  | nil =>
    have hh : p ∣ 1 := by simpa [product] using h
    have := Nat.le_of_dvd (by decide : 0 < 1) hh
    have := hp.1
    omega
  | cons r rs ih =>
    rw [product] at h
    rcases primeDvdMul hp h with h1 | h2
    · have hq := primeDvdPow hp h1
      have hp1 := hp.1
      rcases (hr r (by simp)).1.2 p hq with he | he
      · omega
      · exact ⟨r,by simp,he⟩
    · obtain ⟨s,hs,he⟩ := ih (fun r h => hr r (by simp [h])) h2
      exact ⟨s,by simp [hs],he⟩

theorem powerMultiple {n g d : Nat} (hn : 1 < n) (hd : g^d % n = 1) (k : Nat) :
    g^(d*k) % n = 1 := by
  rw [Nat.pow_mul, Nat.pow_mod, hd]
  simp [Nat.mod_eq_of_lt hn]

theorem exponentReduction {n g d k : Nat} (hn : 1 < n) (_hpos : 0 < d)
    (hd : g^d % n = 1) : g^k % n = g^(k%d) % n := by
  calc
    g^k % n = g^(d*(k/d) + k%d) % n := by rw [Nat.div_add_mod]
    _ = (g^(d*(k/d)) * g^(k%d)) % n := by rw [Nat.pow_add]
    _ = g^(k%d) % n := by rw [Nat.mul_mod, powerMultiple hn hd]; simp

theorem leastExponentDvd {n g d k : Nat} (hn : 1 < n) (hd : 0 < d)
    (hret : g^d % n = 1) (hmin : ∀ i, i < d → ¬ (0 < i ∧ g^i % n = 1))
    (hk : g^k % n = 1) : d ∣ k := by
  have hred := exponentReduction (k:=k) hn hd hret
  have hm := Nat.mod_lt k hd
  by_cases hz : k % d = 0
  · exact Nat.dvd_of_mod_eq_zero hz
  · exact False.elim (hmin (k%d) hm ⟨by omega,hred.symm.trans hk⟩)

theorem orderFull {n g : Nat} (hn : 1 < n) (rs : List Row)
    (hrs : ∀ r ∈ rs, RowOK n g r) (hprod : product rs = n-1) (hf : g^(n-1)%n = 1) :
    ∀ i, 0 < i → i < n-1 → g^i%n ≠ 1 := by
  obtain ⟨d,⟨hd,hret⟩,hmin⟩ := leastWitness (fun d => 0 < d ∧ g^d%n = 1) (n-1) ⟨by omega,hf⟩
  obtain ⟨k,hk⟩ := leastExponentDvd hn hd hret hmin hf
  have hkpos : 0 < k := by
    apply Classical.byContradiction; intro h
    have : k = 0 := by omega
    simp [this] at hk
    omega
  have hkone : k = 1 := by
    apply Classical.byContradiction; intro h
    obtain ⟨p,hp,⟨j,hj⟩⟩ := primeDivisor k (by omega)
    have hpd : p ∣ product rs := by
      rw [hprod,hk,hj,Nat.mul_left_comm]
      exact Nat.dvd_mul_right p _
    obtain ⟨r,hr,he⟩ := primeDvdProduct hp rs hrs hpd
    obtain ⟨_,_,_,ht,hneq⟩ := hrs r hr
    have hp0 := hp.1
    have heq : p*r.t = p*(d*j) := by
      rw [he.symm] at ht
      rw [ht,hk,hj,Nat.mul_left_comm]
    have ht' : r.t = d*j := Nat.eq_of_mul_eq_mul_left (by omega) heq
    exact hneq (ht' ▸ powerMultiple hn hret j)
  have hd' : d = n-1 := by simpa [hkone] using hk.symm
  intro i hip hi h
  exact hmin i (by omega) ⟨hip,h⟩

theorem residueDistinct {n g : Nat} (hn : 1 < n) (hf : g^(n-1)%n=1)
    (ho : ∀ i, 0 < i → i < n-1 → g^i%n ≠ 1)
    {a b : Nat} (ha : a < n-1) (hb : b < n-1) (he : g^a%n = g^b%n) : a = b := by
  have contra : ∀ x y, x < y → y < n-1 → g^x%n = g^y%n → False := by
    intro x y hxy hy heq
    have e1 : g^(x+(n-1-x))%n = 1 := by
      have : x+(n-1-x) = n-1 := by omega
      simpa [this] using hf
    have e2 : g^(y+(n-1-x))%n = 1 := by
      rw [Nat.pow_add,Nat.mul_mod,←heq,←Nat.mul_mod,←Nat.pow_add]
      exact e1
    have e3 : y+(n-1-x) = (n-1)+(y-x) := by omega
    rw [e3,Nat.pow_add,Nat.mul_mod,hf,Nat.one_mul,Nat.mod_mod] at e2
    exact ho (y-x) (by omega) (by omega) e2
  by_cases h : a = b
  · exact h
  · rcases Nat.lt_or_gt_of_ne h with hh | hh
    · exact False.elim (contra a b hh hb he)
    · exact False.elim (contra b a hh ha he.symm)

theorem residueNotDivisor {n g a d : Nat} (hn : 1 < n) (hf : g^(n-1)%n=1)
    (ha : a < n-1) (hd : d ∣ n) (hd1 : 1 < d) :
    g^a%n ≠ d := by
  intro h
  have hda : d ∣ g^a := (Nat.dvd_mod_iff hd).1 (h ▸ Nat.dvd_refl d)
  have e : a+(n-1-a) = n-1 := by omega
  have hdp : d ∣ g^(n-1) := by
    rw [←e,Nat.pow_add]
    exact Nat.dvd_mul_right_of_dvd hda _
  have hd1' := (Nat.dvd_mod_iff hd).2 hdp
  rw [hf] at hd1'
  have := Nat.le_of_dvd (by decide : 0 < 1) hd1'
  omega

theorem residueNonzero {n g a : Nat} (hn : 1 < n) (hf : g^(n-1)%n=1)
    (ha : a < n-1) : g^a%n ≠ 0 := by
  intro h
  have e : a+(n-1-a) = n-1 := by omega
  have h' : g^(n-1)%n=0 := by
    rw [←e,Nat.pow_add,Nat.mul_mod,h]
    simp
  omega

theorem nodupImage {f : Nat → Nat} {xs : List Nat} (h : xs.Nodup)
    (hinj : ∀ a ∈ xs, ∀ b ∈ xs, f a = f b → a = b) : (xs.map f).Nodup := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    rw [List.nodup_cons] at h
    rw [List.map_cons,List.nodup_cons]
    refine ⟨?_,ih h.2 (fun a ha b hb => hinj a (by simp [ha]) b (by simp [hb]))⟩
    intro hm
    obtain ⟨a,ha,he⟩ := List.mem_map.mp hm
    have heq := hinj a (by simp [ha]) x (by simp) he
    exact h.1 (heq ▸ ha)

theorem fullOrderPrime {n g : Nat} (hn : 1 < n) (hf : g^(n-1)%n=1)
    (ho : ∀ i, 0 < i → i < n-1 → g^i%n ≠ 1) : PrimeNat n := by
  refine ⟨by omega,?_⟩
  intro d hd
  have hdle := Nat.le_of_dvd (by omega : 0 < n) hd
  by_cases hd1 : d=1
  · exact Or.inl hd1
  · right
    apply Classical.byContradiction; intro hdne
    have hdpos : 0<d := by
      obtain ⟨k,hk⟩ := hd
      apply Classical.byContradiction
      intro h
      have hz : d=0 := by omega
      simp [hz] at hk
      omega
    have hdl : d<n := by omega
    let xs := (List.range (n-1)).map (fun a => g^a%n)
    let ys := ((List.range n).erase 0).erase d
    have hx : xs.Nodup := nodupImage List.nodup_range (fun a ha b hb he => residueDistinct hn hf ho (List.mem_range.mp ha) (List.mem_range.mp hb) he)
    have hsub : xs ⊆ ys := by
      intro x hx
      obtain ⟨a,ha,he⟩ := List.mem_map.mp hx
      subst x
      have hal := List.mem_range.mp ha
      have hz := residueNonzero hn hf hal
      have hnd := residueNotDivisor hn hf hal hd (by omega)
      unfold ys
      apply (List.mem_erase_of_ne hnd).2
      apply (List.mem_erase_of_ne hz).2
      exact List.mem_range.mpr (Nat.mod_lt _ (by omega))
    have h0 : 0 ∈ List.range n := List.mem_range.mpr (by omega)
    have hm : d ∈ (List.range n).erase 0 := (List.mem_erase_of_ne (by omega)).2 (List.mem_range.mpr hdl)
    have hlen := hx.length_le_of_subset hsub
    simp [xs,ys,h0,hm] at hlen
    omega

theorem lucas {n g : Nat} (hn : 1 < n) (rs : List Row)
    (hrs : ∀ r ∈ rs, RowOK n g r) (hprod : product rs = n-1) (hf : g^(n-1)%n=1) : PrimeNat n :=
  fullOrderPrime hn hf (orderFull hn rs hrs hprod hf)

/-- Finite mathematical proof tree. The premises contain arithmetic checks,
not an assumption that either the parent or children are already prime. -/
inductive Accepted : Nat → Prop where
  | leaf : Accepted 2
  | node {n g : Nat} {rs : List Row} (hn : 1 < n)
      (rows : ∀ r ∈ rs, 0 < r.k ∧ 0 < r.t ∧ r.q*r.t=n-1 ∧ g^r.t%n≠1)
      (children : ∀ r ∈ rs, Accepted r.q)
      (prod : product rs=n-1) (last : g^(n-1)%n=1) : Accepted n

theorem acceptedPrime {n : Nat} (h : Accepted n) : PrimeNat n := by
  induction h with
  | leaf => exact twoPrime
  | node hn rows children prod last ih =>
    exact lucas hn _ (fun r hr => ⟨ih r hr, rows r hr⟩) prod last

#print axioms acceptedPrime
#print axioms lucas
end ShelfPrime
