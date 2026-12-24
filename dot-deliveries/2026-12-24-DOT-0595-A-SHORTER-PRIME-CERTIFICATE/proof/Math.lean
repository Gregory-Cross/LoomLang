import Shelf.Prime.Lucas
/- Pure mathematics, reusing the exact existing Lucas order and finite-list
   injection lemmas. No Loom values, programs, metering or evaluator imports. -/
namespace LoomE3.ShelfPrime
set_option maxHeartbeats 4000000

/-- A least positive period is at most the number of nonzero residues,
    with no primality assumption on the modulus. -/
theorem period_le_nonzero {p g d : Nat} (hp:1<p) (hd:0<d)
    (h1:g^d%p=1) (hmin:∀ i,i<d→¬(0<i ∧ g^i%p=1)) : d≤p-1 := by
  have hnonzero : ∀ i,i<d→g^i%p≠0 := by
    intro i hi hz
    -- use the complementary exponent, whose product must have residue 1
    have h0:g^(i+(d-i))%p=0 := by
      rw [Nat.pow_add,Nat.mul_mod,hz,Nat.zero_mul,Nat.zero_mod]
    rw [Nat.add_sub_cancel' (Nat.le_of_lt hi),h1] at h0
    omega
  have differ : ∀ a b,a<b→b<d→g^a%p≠g^b%p := by
    intro a b hab hb heq
    have hh:g^(b+(d-b))%p=g^(a+(d-b))%p := by
      rw [Nat.pow_add,Nat.pow_add,Nat.mul_mod,←heq,←Nat.mul_mod]
    rw [Nat.add_sub_cancel' (Nat.le_of_lt hb),h1] at hh
    exact hmin _ (by omega) ⟨by omega,hh.symm⟩
  let powers := (List.range d).map fun a=>g^a%p
  let residues := (List.range p).erase 0
  have hu:powers.Nodup := nodup_map List.nodup_range fun a ha b hb heq=>by
    have ha:=List.mem_range.1 ha
    have hb:=List.mem_range.1 hb
    rcases Nat.lt_trichotomy a b with hl|he|hr
    · exact absurd heq (differ a b hl hb)
    · exact he
    · exact absurd heq.symm (differ b a hr ha)
  have hs:powers⊆residues := by
    intro x hx
    obtain ⟨a,ha,rfl⟩:=List.mem_map.1 hx
    exact (List.mem_erase_of_ne (hnonzero a (List.mem_range.1 ha))).2
      (List.mem_range.2 (Nat.mod_lt _ (by omega)))
  have h:=hu.length_le_of_subset hs
  have h0:0∈List.range p:=List.mem_range.2 (by omega)
  simpa [powers,residues,List.length_erase_of_mem h0] using h

theorem square_minus_one_mod (p:Nat) (hp:1<p) : (p-1)^2%p=1 := by
  have hform:(p-1)^2=p*(p-2)+1 := by
    have h:p=(p-2)+2:=by omega
    generalize p-2=z at h ⊢
    subst p
    rw [show z+2-1=z+1 by omega]
    simp [Nat.pow_two,Nat.add_mul,Nat.mul_add] <;> omega
  rw [hform,Nat.add_mod]
  simp [Nat.mod_eq_of_lt hp]

/-- If the half-period gives −1 in a modulus >2, the order is the full
    power of two, hence that modulus is strictly bigger than it. -/
theorem power_two_order_bound {p g t:Nat} (hp:2<p)
    (hh:g^(2^t)%p=p-1) : 2^(t+1)<p := by
  have h1:g^(2^(t+1))%p=1 := by
    rw [Nat.pow_succ,Nat.pow_mul,Nat.pow_mod,hh,square_minus_one_mod p (by omega)]
  have hhalf:g^(2^t)%p≠1 := by rw [hh];omega
  obtain ⟨d,⟨hd,hd1⟩,hmin⟩:=least (fun d=>0<d ∧ g^d%p=1) (2^(t+1))
    ⟨Nat.pow_pos (by decide),h1⟩
  obtain ⟨q,hq⟩:=least_dvd (by omega) hd hd1 hmin h1
  have hqpos:q>0 := by
    have hpos:0<2^(t+1):=Nat.pow_pos (by decide)
    by_cases h:q=0
    · subst q;simp at hq
    · omega
  have hq1:q=1 := by
    by_cases h:q=1
    · exact h
    · obtain ⟨r,hr,j,hj⟩:=primeDivisor q (by omega)
      have hdiv:r∣2^(t+1) := by rw [hq,hj,Nat.mul_left_comm];exact Nat.dvd_mul_right r _
      have hr2:r=2 := by
        rcases twoPrime.2 r (prime_dvd_pow hr hdiv) with h|h
        · have hp:=hr.1;omega
        · exact h
      subst r
      have hmul:2^t*2=(d*j)*2 := by
        calc 2^t*2=2^(t+1) := by rw [Nat.pow_succ]
          _=d*q := hq
          _=d*(2*j):=by rw [hj]
          _=(d*j)*2:=by ac_rfl
      have heq:2^t=d*j:=Nat.eq_of_mul_eq_mul_right (by decide) hmul
      exact absurd (heq ▸ power_multiple (by omega) hd1 j) hhalf
  have hbound:=period_le_nonzero (by omega) hd hd1 hmin
  rw [hq1,Nat.mul_one] at hq
  omega

/-- A multiple's last residue modulo a nontrivial divisor is its
    predecessor, so the certificate transports to every divisor. -/
theorem last_residue {n p:Nat} (hn:0<n) (hp:1<p) (hd:p∣n) : (n-1)%p=p-1 := by
  obtain ⟨q,hq⟩:=hd
  have hqpos:0<q:=by
    by_cases h:q=0
    · subst q;simp at hq;omega
    · omega
  have heq:p*q=p*(q-1)+p := by
    calc p*q = p*(q-1+1) := congrArg (fun z=>p*z) (by omega)
      _ = p*(q-1)+p := by rw [Nat.mul_add,Nat.mul_one]
  have hform:n-1=p*(q-1)+(p-1) := by omega
  rw [hform,Nat.add_mod]
  simp [Nat.mod_eq_of_lt (show p-1<p by omega)]

theorem proth (n k e a:Nat) (he:0<e) (hk:0<k) (hodd:k%2=1)
    (hsmall:k<2^e) (hn:n=k*2^e+1) (ha:1≤a) (han:a<n)
    (hw:a^((n-1)/2)%n=n-1) : PrimeNat n := by
  cases e with
  | zero=>omega
  | succ t=>
    have hpow:0<2^(t+1):=Nat.pow_pos (by decide)
    have h2:2≤2^(t+1) := by
      rw [Nat.pow_succ]
      have hh:0<2^t:=Nat.pow_pos (by decide)
      omega
    have hpos:1<n := by
      have hh:2≤k*2^(t+1):=Nat.le_trans h2 (by simpa using Nat.mul_le_mul_right (2^(t+1)) hk)
      omega
    have hhalf:(n-1)/2=k*2^t := by
      rw [hn,Nat.pow_succ,←Nat.mul_assoc]
      simp
    have hoddn:n%2=1 := by
      rw [hn,Nat.pow_succ,←Nat.mul_assoc,Nat.add_mod]
      simp
    have hb:∀ p,1<p→p∣n→2^(t+1)<p := by
      intro p hp hd
      have hp3:2<p := by
        by_cases h:p=2
        · subst p;have h0:=Nat.mod_eq_zero_of_dvd hd;omega
        · omega
      have ht:(a^k)^(2^t)%p=p-1 := by
        rw [←Nat.pow_mul,←hhalf,←Nat.mod_mod_of_dvd _ hd,hw,last_residue (by omega) hp hd]
      exact power_two_order_bound hp3 ht
    refine ⟨by omega,fun p hp=>?_⟩
    have hp0:0<p:=Nat.pos_of_dvd_of_pos hp (by omega)
    have hpn:p≤n:=Nat.le_of_dvd (by omega) hp
    by_cases h1:p=1
    · exact .inl h1
    · by_cases hEq:p=n
      · exact .inr hEq
      · obtain ⟨q,hq⟩:=hp
        have hqpos:1<q := by
          by_cases h:q=0
          · subst q;simp at hq;omega
          · by_cases h':q=1
            · subst q;simp at hq;omega
            · omega
        have hqd:q∣n := by rw [hq,Nat.mul_comm];exact Nat.dvd_mul_right q _
        have hpl:=hb p (by omega) ⟨q,hq⟩
        have hql:=hb q hqpos hqd
        have hl:(2^(t+1)+1)*(2^(t+1)+1)≤p*q :=
          Nat.mul_le_mul (by omega) (by omega)
        have hsm:k*2^(t+1) < 2^(t+1)*2^(t+1):=
          Nat.mul_lt_mul_of_pos_right hsmall hpow
        have hre:2^(t+1)*2^(t+1)+1≤(2^(t+1)+1)*(2^(t+1)+1) := by
          rw [Nat.add_mul,Nat.mul_add,Nat.mul_add]
          simp;omega
        omega

theorem proth_prime (n k e a:Nat) (he:0<e) (hk:0<k) (hodd:k%2=1)
    (hsmall:k<2^e) (hn:n=k*2^e+1) (ha:1≤a) (han:a<n)
    (hw:a^((n-1)/2)%n=n-1) : PrimeNat n :=
  proth n k e a he hk hodd hsmall hn ha han hw
#print axioms proth_prime
#print axioms period_le_nonzero
#print axioms power_two_order_bound
#print axioms proth
end LoomE3.ShelfPrime
