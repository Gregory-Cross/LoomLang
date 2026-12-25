import Final689
namespace Poly692
open LoomE4 LoomE4.Poly682 LoomE4.Poly682.Main LoomE4.Poly682.Guards
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

def PrimeTrial (p:Nat) : Prop := 2≤p ∧ ∀ d:Nat,2≤d→d*d≤p→p%d≠0

theorem prime_factors (p d e:Nat)(hp:PrimeTrial p)(h:p=d*e):d=1∨e=1:=by
 apply Classical.byContradiction
 intro hn
 have hpos:=hp.1
 have hd0:d≠0:=by intro hz; rw [hz,Nat.zero_mul] at h; omega
 have he0:e≠0:=by intro hz; rw [hz,Nat.mul_zero] at h; omega
 have hd:2≤d:=by omega
 have he:2≤e:=by omega
 by_cases hde:d≤e
 · have hdd:d*d≤p:=by rw [h];exact Nat.mul_le_mul_left d hde
   have hdiv:d∣p:=⟨e,h⟩
   exact hp.2 d hd hdd (Nat.mod_eq_zero_of_dvd hdiv)
 · have hee:e*e≤p:=by rw [h,Nat.mul_comm d e];exact Nat.mul_le_mul_left e (by omega)
   have hdiv:e∣p:=⟨d,by rw [h,Nat.mul_comm]⟩
   exact hp.2 e he hee (Nat.mod_eq_zero_of_dvd hdiv)

theorem least_nat (P:Nat→Prop)(h:∃ x,P x):∃ x,P x ∧ ∀ y,P y→x≤y:=by
 obtain ⟨x,hx⟩:=h
 induction x using Nat.strongRecOn with
 | ind x ih =>
   by_cases hsmall:∃ y,y<x∧P y
   · obtain ⟨y,hy,hPy⟩:=hsmall
     exact ih y hy hPy
   · exact ⟨x,hx,fun y hy=>by apply Classical.byContradiction;intro hn;exact hsmall ⟨y,by omega,hy⟩⟩

/-- Elementary Euclidean scalar proof. The prime trial only needs small factors. -/
theorem scalar_unit (p:Nat)(hp:PrimeTrial p)(x:Int)(hx:¬(p:Int)∣x):
    ∃ y:Int,(p:Int)∣x*y-1:=by
 let P:Nat→Prop:=fun d=>0<d∧∃ u v:Int,(d:Int)=(p:Int)*u+x*v
 have hP:P p:=⟨by have:=hp.1;omega,1,0,by simp⟩
 obtain ⟨d,hd,hmin⟩:=least_nat P ⟨p,hP⟩
 obtain ⟨hd0,u,v,he⟩:=hd
 have hD:0<(d:Int):=by omega
 have rem_zero (t:Int)(c e:Int)(ht:t=(p:Int)*c+x*e):t%(d:Int)=0:=by
   let r:=t%(d:Int)
   have hr0:0≤r:=Int.emod_nonneg _ (by omega)
   have hr1:r<d:=Int.emod_lt_of_pos _ hD
   apply Classical.byContradiction
   intro hn
   change r≠0 at hn
   let k:=t/(d:Int)
   have hrem:r+(d:Int)*k=t:=Int.emod_add_mul_ediv t d
   have hlin:r=(p:Int)*(c-u*k)+x*(e-v*k):=by
     rw [Int.mul_sub,Int.mul_sub]
     have hh:(p:Int)*(u*k)+x*(v*k)=d*k:=by rw [←Int.mul_assoc,←Int.mul_assoc,←Int.add_mul,←he]
     omega
   have hcast:(r.toNat:Int)=r:=Int.toNat_of_nonneg hr0
   have hpr:P r.toNat:=⟨by omega,c-u*k,e-v*k,hcast.trans hlin⟩
   have hcontra:=hmin r.toNat hpr
   omega
 have hdP:(d:Int)∣(p:Int):=Int.dvd_of_emod_eq_zero (rem_zero p 1 0 (by simp))
 have hdx:(d:Int)∣x:=Int.dvd_of_emod_eq_zero (rem_zero x 0 1 (by simp))
 have hdn:d∣p:=by simpa using Int.natAbs_dvd_natAbs.mpr hdP
 obtain ⟨j,hj⟩:=hdn
 have hd1:d=1:=by
   rcases prime_factors p d j hp hj with h|h
   · exact h
   · rw [h,Nat.mul_one] at hj
     exact False.elim (hx (hj ▸ hdx))
 refine ⟨v,-u,?_⟩
 rw [hd1] at he
 simp at he
 rw [Int.mul_neg]
 omega

theorem actual_prime_units (n p a Fp Fm:Nat)(fs:List Value)
    (hm:mainFacts n p a Fp Fm fs):
    ∀ x:Int,¬(p:Int)∣x→∃ y:Int,(p:Int)∣x*y-1:=by
 have hp:2≤p:=hm.2.1
 have hprime:program.value 6 [.nat p,.nat 2]=some (.nat 1):=hm.2.2.2.1
 exact scalar_unit p ⟨hp,primeTrial p 2 (by decide) hprime⟩
#print axioms prime_factors
#print axioms least_nat
#print axioms scalar_unit
#print axioms actual_prime_units
end Poly692
