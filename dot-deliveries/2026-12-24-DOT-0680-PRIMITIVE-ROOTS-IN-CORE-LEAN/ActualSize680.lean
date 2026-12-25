import Primitive680

namespace LoomE3.ShelfPrime
set_option maxRecDepth 100000
set_option maxHeartbeats 8000000

/- Count actual occurrences in the typed certificate Value, not a set of
distinct primes: l leaves, i internal nodes, r child-row entries. -/
mutual
inductive CertSize680 : Value → Nat → Nat → Nat → Prop where
  | leaf : CertSize680 leaf 1 0 0
  | node {g fs l i r} (rows : RowsSize680 fs 0 l i r) :
      CertSize680 (node g fs) l (i+1) r
inductive RowsSize680 : List Value → Nat → Nat → Nat → Nat → Prop where
  | done {fs} : RowsSize680 fs fs.length 0 0 0
  | next {fs idx q k t c l i r l' i' r'}
      (hget:fs[idx]?=some (row q k t c))
      (hchild:CertSize680 c l i r)
      (hrest:RowsSize680 fs (idx+1) l' i' r') :
      RowsSize680 fs idx (l+l') (i+i') (r+r'+1)
end

theorem evenPred680 {n:Nat} (hn:PrimeNat n)(h2:2<n) : 2∣n-1 := by
  have hnot : ¬2∣n := by
    intro hd
    rcases hn.2 2 hd with hh|hh <;> omega
  have hmod : n%2≠0 := fun h=>hnot (Nat.dvd_of_mod_eq_zero h)
  apply Nat.dvd_of_mod_eq_zero
  omega

theorem good_size680 {n c} (h:Good n c) :
    ∃ l i r, CertSize680 c l i r ∧ 2^l≤n ∧ i≤l ∧ l+i=r+1 ∧
      (n=2→l=1∧i=0) := by
  refine Good.rec
    (motive_1:=fun n c _=>∃ l i r,CertSize680 c l i r ∧ 2^l≤n ∧ i≤l ∧ l+i=r+1 ∧ (n=2→l=1∧i=0))
    (motive_2:=fun n _ fs idx _ acc _=>∃ l i r prod,RowsSize680 fs idx l i r ∧ acc*prod=n-1 ∧
       2^l≤prod ∧ i≤l ∧ l+i=r ∧ (2∣prod→i<l))
    ?_ ?_ ?_ ?_ h
  · exact ⟨1,0,0,.leaf,by decide,by omega,by omega,by simp⟩
  · intro n g fs hn hg1 hgn hlen hrows hpow ih
    obtain ⟨l,i,r,prod,hs,hprod,h2l,hil,hcount,hstrict⟩:=ih
    have hprime := good_prime (Good.node hn hg1 hgn hlen hrows hpow)
    have he : prod=n-1 := by simpa using hprod
    have hd : 2∣prod := he ▸ evenPred680 hprime hn
    refine ⟨l,i+1,r,.node hs,?_,?_,?_,?_⟩
    · omega
    · have:=hstrict hd;omega
    · omega
    · omega
  · intro n g fs prev
    exact ⟨0,0,0,1,.done,by simp,by decide,by omega,by omega,
      fun hd=>False.elim (not_dvd_one twoPrime hd)⟩
  · intro n g fs idx prev acc q k t c hget hprev hk hqt hneq hgood hcap hrest ihc ihr
    obtain ⟨l,i,r,hs,h2l,hil,hcount,h2⟩:=ihc
    obtain ⟨l',i',r',prod,hs',hprod,h2l',hil',hcount',hstrict⟩:=ihr
    have hq:=good_prime hgood
    have hq1:1<q:=hq.1
    have hqk:q≤q^k:=by
      simpa using (@Nat.pow_le_pow_right q (by omega) 1 k (by omega))
    refine ⟨l+l',i+i',r+r'+1,q^k*prod,.next hget hs hs',?_,?_,?_,?_,?_⟩
    · rwa [←Nat.mul_assoc]
    · rw [Nat.pow_add]
      exact Nat.mul_le_mul (Nat.le_trans h2l hqk) h2l'
    · omega
    · omega
    · intro hd
      rcases prime_dvd_mul twoPrime hd with hd|hd
      · have hq2:q=2:=by
          rcases hq.2 2 (prime_dvd_pow twoPrime hd) with hh|hh <;> omega
        obtain ⟨hl0,hi0⟩:=h2 hq2
        omega
      · have:=hstrict hd;omega

theorem good_entry_bound680 {n c b}(h:Good n c)(hb:n<2^b) :
    ∃ l i r,CertSize680 c l i r ∧ l+i≤2*(b-1) ∧ r+1=l+i := by
  obtain ⟨l,i,r,hs,hpow,hi,hr,_⟩:=good_size680 h
  have hl:l<b:=by
    by_cases hh:l<b
    · exact hh
    · have hle:2^b≤2^l:=Nat.pow_le_pow_right (by decide) (by omega)
      omega
  exact ⟨l,i,r,hs,by omega,hr.symm⟩

theorem complete_size680 (n b:Nat)(hn:PrimeNat n)(hb:n<2^b) :
    ∃ c p l i r,Good n c ∧ Returns program (question n c) yes p ∧
      CertSize680 c l i r ∧ l+i≤2*(b-1) ∧ r+1=l+i := by
  obtain ⟨c,p,hc,hp⟩:=unconditional_complete680 n hn
  obtain ⟨l,i,r,hs,hb0,hr⟩:=good_entry_bound680 hc hb
  exact ⟨c,p,l,i,r,hc,hp,hs,hb0,hr⟩

#print axioms good_size680
#print axioms good_entry_bound680
#print axioms complete_size680
end LoomE3.ShelfPrime
