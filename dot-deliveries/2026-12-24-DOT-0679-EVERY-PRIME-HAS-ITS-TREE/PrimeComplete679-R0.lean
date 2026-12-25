import Shelf.Prime.Proved
namespace LoomE3.ShelfPrime
set_option maxRecDepth 100000
set_option maxHeartbeats 8000000

/-- Ordered grouped factorization; the parameter lo is a strict lower bound
on the next prime. The second index is the exact product. -/
inductive Powers679 : Nat → Nat → List (Nat × Nat) → Prop where
  | nil {lo} : Powers679 lo 1 []
  | cons {lo q k r xs} (hq:PrimeNat q) (hl:lo<q) (hk:0<k)
      (tail:Powers679 q r xs) : Powers679 lo (q^k*r) ((q,k)::xs)

theorem peel679 (q m : Nat) (hq:1<q) (hm:0<m) :
    ∃ k r, m=q^k*r ∧ 0<r ∧ ¬ q∣r := by
  induction m using Nat.strongRecOn with
  | ind m ih =>
    by_cases hd:q∣m
    · obtain ⟨r,hr⟩:=hd
      have hrpos:0<r:=by
        by_cases h:r=0
        · rw [h,Nat.mul_zero] at hr;omega
        · omega
      have hless:r<m:=by
        rw [hr]
        have hh := Nat.mul_lt_mul_of_pos_right hq hrpos
        simpa using hh
      obtain ⟨k,s,hs,hsp,hd⟩:=ih r hless hrpos
      refine ⟨k+1,s,?_,hsp,hd⟩
      rw [hr,hs,Nat.pow_succ]
      ac_rfl
    · exact ⟨0,m,by simp,hm,hd⟩

theorem powers679_pos {lo m xs} (h:Powers679 lo m xs) : 0<m := by
  induction h with
  | nil=>omega
  | cons hq _ _ _ ih=>exact Nat.mul_pos (Nat.pow_pos (by have:=hq.1;omega)) ih

theorem powers679_exists (m lo : Nat) (hm:0<m)
    (hlo:∀ q,PrimeNat q→q∣m→lo<q) : ∃ xs,Powers679 lo m xs := by
  induction m using Nat.strongRecOn generalizing lo with
  | ind m ih =>
    by_cases he:m=1
    · subst m; exact ⟨[],.nil⟩
    · obtain ⟨q,hq0,hmin⟩ := least (fun q => PrimeNat q ∧ q∣m) (Classical.choose (primeDivisor m (by omega)))
        (Classical.choose_spec (primeDivisor m (by omega)))
      obtain ⟨hq,hd⟩:=hq0
      obtain ⟨k,r,hr,hpr,hnq⟩:=peel679 q m (by have:=hq.1;omega) hm
      have hkp:0<k:=by
        by_cases hk:k=0
        · subst k; simp at hr; subst m; exact False.elim (hnq hd)
        · omega
      have hqp:1<q^k:=by
        have hq0:1<q:=by have:=hq.1;omega
        have he:q≤q^k:=by
          rw [← Nat.pow_one q]
          exact Nat.pow_le_pow_right (by omega) (by omega)
        omega
      have hlt:r<m:=by
        rw [hr]
        simpa using Nat.mul_lt_mul_of_pos_right hqp hpr
      have hlo' : ∀ s,PrimeNat s→s∣r→q<s := by
        intro s hs hsd
        have hsm:s∣m:=by rw [hr]; exact Nat.dvd_mul_left_of_dvd hsd _
        have hneq:s≠q:=fun e=>hnq (e ▸ hsd)
        by_cases hlt:s<q
        · exact False.elim (hmin s hlt ⟨hs,hsm⟩)
        · omega
      obtain ⟨xs,hxs⟩:=ih r hlt q hpr hlo'
      refine ⟨(q,k)::xs,?_⟩
      rw [hr]
      exact Powers679.cons hq (hlo q hq hd) hkp hxs

/-- Exact classical input not assumed to be proved by the core library. -/
def Primitive679 (n : Nat) : Prop :=
  ∃ g, 1<g ∧ g<n ∧ g^(n-1)%n=1 ∧ ∀ t,0<t→t<n-1→g^t%n≠1

def rows679 (n : Nat) (xs : List (Nat×Nat)) (child : Nat→Value) : List Value :=
  xs.map (fun r => row r.1 r.2 ((n-1)/r.1) (child r.1))

theorem powers_rows679 {n g lo m xs} (h : Powers679 lo m xs)
    (hn:2<n) (hord:∀ t,0<t→t<n-1→g^t%n≠1)
    (child:Nat→Value) (hc:∀ q,PrimeNat q→q<n→Good q (child q))
    (pre:List Value) (acc:Nat) (ha:0<acc) (hp:acc*m=n-1) :
    GoodRows n g (pre++rows679 n xs child) pre.length lo acc := by
  induction h generalizing pre acc with
  | nil =>
    simp [rows679] at hp ⊢
    rw [hp]
    exact .done
  | @cons lo q k r xs hq hl hk ht ih =>
    have hq1 : 1<q:=by have:=hq.1;omega
    have hr := powers679_pos ht
    have hpow : 0<q^k:=Nat.pow_pos (by omega)
    have hmul : acc*q^k≤n-1:=by rw [←hp,← Nat.mul_assoc]; exact Nat.le_mul_of_pos_right _ hr
    have hqle : q≤q^k:=by rw [← Nat.pow_one q];exact Nat.pow_le_pow_right (by omega) (by omega)
    have hqle2 : q≤acc*q^k:=Nat.le_trans hqle (Nat.le_mul_of_pos_left _ ha)
    have hqn:q<n:=by omega
    have hd:q∣n-1:=by
      rw [←hp]
      have hqpow:q∣q^k:=by
        obtain ⟨j,rfl⟩ := Nat.exists_eq_succ_of_ne_zero (by omega : k≠0)
        rw [Nat.pow_succ]
        exact Nat.dvd_mul_left _ _
      exact Nat.dvd_mul_left_of_dvd (Nat.dvd_mul_right_of_dvd hqpow _) _
    have hqt:q*((n-1)/q)=n-1:=Nat.mul_div_cancel' hd
    have htpos:0<(n-1)/q:=by
      by_cases hz:(n-1)/q=0
      · simp [hz] at hqt;omega
      · omega
    have htlt:(n-1)/q<n-1:=by
      have hh := Nat.mul_lt_mul_of_pos_right hq1 htpos
      rw [hqt] at hh
      simpa using hh
    let v:=row q k ((n-1)/q) (child q)
    have hget:(pre++rows679 n ((q,k)::xs) child)[pre.length]?=some v:=by
      simp [rows679,v,List.getElem?_append_right]
    have hh:=ih (pre++[v]) (acc*q^k) (Nat.mul_pos ha hpow) (by rwa [Nat.mul_assoc])
    have he : (pre++[v])++rows679 n xs child=pre++rows679 n ((q,k)::xs) child:=by simp [rows679,v,List.append_assoc]
    rw [he,show (pre++[v]).length=pre.length+1 by simp] at hh
    exact .next hget hl hk hqt (hord _ htpos htlt) (hc q hq hqn) hmul hh

theorem powers679_not_nil {lo m xs} (h:Powers679 lo m xs) (hm:1<m) : xs≠[] := by
  intro he
  subst xs
  cases h
  omega

theorem prime_good679 (root : ∀ n,PrimeNat n→2<n→Primitive679 n)
    (n:Nat) (hn:PrimeNat n) : ∃ c,Good n c := by
  induction n using Nat.strongRecOn with
  | ind n ih =>
    by_cases he:n=2
    · subst n;exact ⟨leaf,.leaf⟩
    · have hn2:2<n:=by have:=hn.1;omega
      obtain ⟨g,hg1,hgn,hpow,hord⟩:=root n hn hn2
      obtain ⟨xs,hxs⟩:=powers679_exists (n-1) 1 (by omega) (fun q hq _=>hq.1)
      classical
      let child : Nat→Value := fun q =>
        if h:PrimeNat q ∧ q<n then Classical.choose (ih q h.2 h.1) else leaf
      have hc : ∀ q,PrimeNat q→q<n→Good q (child q) := by
        intro q hq hqn
        simp only [child,dif_pos (show PrimeNat q∧q<n from ⟨hq,hqn⟩)]
        exact Classical.choose_spec (ih q hqn hq)
      have hr:=powers_rows679 hxs hn2 hord child hc [] 1 (by omega) (by simp)
      have hl:0<(rows679 n xs child).length:=by
        simp [rows679,List.length_pos_iff]
        exact powers679_not_nil hxs (by omega)
      exact ⟨node g (rows679 n xs child),.node hn2 hg1 hgn hl (by simpa using hr) hpow⟩

theorem prime_complete679 (root : ∀ n,PrimeNat n→2<n→Primitive679 n)
    (n:Nat) (hn:PrimeNat n) :
    ∃ c p,Good n c ∧ Returns program (question n c) yes p := by
  obtain ⟨c,hc⟩:=prime_good679 root n hn
  obtain ⟨p,hp⟩:=accepts hc
  exact ⟨c,p,hc,hp⟩

#print axioms peel679
#print axioms powers679_exists
#print axioms prime_good679
#print axioms prime_complete679
end LoomE3.ShelfPrime
