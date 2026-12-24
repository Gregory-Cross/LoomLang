import SearchStep667
import Budget20
namespace LoomE4.Ramsey668
open ExactBody668 Tariff668 Tree667
set_option maxRecDepth 40000
set_option maxHeartbeats 40000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false

theorem lt_pow_self (x:Nat):x<2^x:=by
 induction x with
 | zero=>decide
 | succ x ih=>rw [Nat.pow_succ];have:=Nat.two_pow_pos x;omega

theorem width_of_nat_le {B x:Nat}(hB:1≤B)(hx:x≤B):bits x≤B:=
 (lt_two_pow_iff_bits_le hB).1 (Nat.lt_of_le_of_lt hx (lt_pow_self B))

theorem width_of_witness {n B v:Nat}(hn:n+1≤B)(hv:v≤2^n):bits v≤B:=by
 apply (lt_two_pow_iff_bits_le (by omega : 1≤B)).1
 have hp:2^n<2^(n+1):=by rw [Nat.pow_succ];have:=Nat.two_pow_pos n;omega
 exact Nat.lt_of_lt_of_le (Nat.lt_of_le_of_lt hv hp) (Nat.pow_le_pow_right (by decide) hn)

theorem step_nodes {n i k:Nat}(hi:i<n)(hk:0<k)(hki:k≤n-i):
 nodes (n-i) k=1+nodes (n-(i+1)) (k-1)+nodes (n-(i+1)) k:=by
 obtain ⟨r,hr⟩:∃r,n-i=r+1:=⟨n-(i+1),by omega⟩
 cases k with
 | zero=>omega
 | succ k=>
   rw [hr]; have hh:k+1≤r+1:=by omega
   simp [nodes,hh,show n-(i+1)=r by omega]

theorem pairTree {B n i k:Nat}{p pT pS:Pair}
 (hi:i<n)(hk:0<k)(hk2:k≤n-i)
 (hp:p≤searchUnit B n+pT+pS)
 (ht:pT≤smul (nodes (n-(i+1)) (k-1)) (searchUnit B n))
 (hs:pS≤smul (nodes (n-(i+1)) k) (searchUnit B n)):
 p≤smul (nodes (n-i) k) (searchUnit B n):=by
 rw [step_nodes hi hk hk2]
 simp [smul,Pair.le_def,Nat.add_mul] at *
 omega

theorem search_full (rs:List Nat)(n k i mask w mode B:Nat)
 (hlen:rs.length=n)(hrows:∀r∈rs,r<2^n)(hi:i≤n)
 (hm:mask<2^n)(hw:w<2^n)(hmode:mode≤1)(hk:bits k≤B)(hn:n+1≤B)(hB:3≤B):
 ∃ v p,Call program 6 (argv rs n k i mask w mode) (.nat v) p ∧
   v≤2^n ∧ p≤smul (nodes (n-i) k) (searchUnit B n):=by
 have hnw:bits n≤B:=width_of_nat_le (by omega) (by omega)
 have hmask:=widthSmall hm hn
 have hww:=widthSmall hw hn
 have hmw:bits mode≤B:=width_of_nat_le (by omega) (by omega)
 by_cases hz:k=0
 · subst k
   obtain ⟨p,hp,hb⟩:=search_zero rs n i mask w mode B hB hww
   exact ⟨w+1,p,hp,by omega,one_unit hb⟩
 have hk0:0<k:=by omega
 by_cases hEnd:i=n
 · subst i
   obtain ⟨p,hp,hb⟩:=search_end rs n k mask w mode B hB hk0 hk hnw
   exact ⟨0,p,hp,Nat.zero_le _,one_unit hb⟩
 have hlt:i<n:=by omega
 by_cases hImp:n-i<k
 · obtain ⟨p,hp,hb⟩:=search_impossible rs n k i mask w mode B hB hk0 hlt hImp hk hnw
   exact ⟨0,p,hp,Nat.zero_le _,one_unit hb⟩
 have hki:k≤n-i:=by omega
 by_cases hEmpty:mask>>>i=0
 · obtain ⟨p,hp,hb⟩:=search_empty_remaining rs n k i mask w mode B hB hk0 hlt hki hEmpty hk hnw hmask
   exact ⟨0,p,hp,Nat.zero_le _,one_unit hb⟩
 have hrow:rowAt rs i<2^n:=by
   have hidx:i<rs.length:=by omega
   simpa [rowAt,List.getElem?_eq_getElem hidx] using hrows rs[i] (List.getElem_mem hidx)
 have hnew:=neighbor_width (mode:=mode) hrow
 have hn0:1≤n:=by omega
 have hmW:bits mask≤n:=(lt_two_pow_iff_bits_le hn0).1 hm
 have hnW:bits (neighborValue n (rowAt rs i) mode)≤n:=(lt_two_pow_iff_bits_le hn0).1 hnew
 have hmaskT:mask&&&neighborValue n (rowAt rs i) mode<2^n:=(lt_two_pow_iff_bits_le hn0).2 (by have hh:bits (mask&&&neighborValue n (rowAt rs i) mode)≤min (bits mask) (bits (neighborValue n (rowAt rs i) mode)):=(and_range _ _).2;omega)
 have hshiftN:bits (1<<<i)≤n:=by rw [shl_width];simp [show bits 1=1 by decide];omega
 have hwtN:bits w≤n:=(lt_two_pow_iff_bits_le hn0).1 hw
 have hwT:w||| (1<<<i)<2^n:=(lt_two_pow_iff_bits_le hn0).2 (by rw [or_width];omega)
 have hkT:bits (k-1)≤B:=Nat.le_trans (bits_mono (Nat.sub_le _ _)) hk
 obtain ⟨vT,pT,ht,hvt,hpt⟩:=search_full rs n (k-1) (i+1) (mask&&&neighborValue n (rowAt rs i) mode) (w||| (1<<<i)) mode B hlen hrows (by omega) hmaskT hwT hmode hkT hn hB
 obtain ⟨vS,pS,hs,hvs,hps⟩:=search_full rs n k (i+1) mask w mode B hlen hrows (by omega) hm hw hmode hk hn hB
 have hinc:bits (i+1)≤B:=width_of_nat_le (by omega) (by omega)
 have hshift:bits (1<<<i)≤B:=by omega
 obtain ⟨p,hp,hbp⟩:=search_step rs n k i mask w mode B hB hk0 hlt hki hEmpty hk hnw hinc hmask hww hmw hshift hn hlen hrow vT vS pT pS (width_of_witness hn hvt) ht hs
 refine ⟨if bitAt mask i=1 ∧ vT≠0 then vT else vS,p,hp,?_,pairTree hlt hk0 hki hbp hpt hps⟩
 split <;> assumption
termination_by n-i
decreasing_by all_goals omega

theorem search_unit_eq (B n:Nat):searchUnit B n=searchBill B n:=by
 apply Pair.ext' <;> simp [searchUnit,searchBill,smul,scale668] <;> omega

theorem search_budget (rs:List Nat)(n k i mask w mode B:Nat)
 (hlen:rs.length=n)(hrows:∀r∈rs,r<2^n)(hi:i≤n)
 (hm:mask<2^n)(hw:w<2^n)(hmode:mode≤1)(hk:bits k≤B)(hn:n+1≤B)(hB:3≤B):
 ∃ v p,Call program 6 [rowV rs,.nat n,.nat k,.nat i,.nat mask,.nat w,.nat mode] (.nat v) p ∧
 v≤2^n ∧ p≤searchTotal B n k i:=by
 obtain ⟨v,p,hc,hv,hp⟩:=search_full rs n k i mask w mode B hlen hrows hi hm hw hmode hk hn hB
 refine ⟨v,p,hc,hv,?_⟩
 simpa [search_unit_eq,smul,searchTotal,scale668] using hp

#print axioms step_nodes
#print axioms pairTree
#print axioms search_full
#print axioms search_budget
end LoomE4.Ramsey668
