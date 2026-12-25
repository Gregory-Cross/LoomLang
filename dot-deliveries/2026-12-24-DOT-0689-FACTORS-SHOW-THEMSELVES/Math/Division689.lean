import Disjoint689
namespace Poly689
open Poly685

def monomial (k:Nat)(c:Int):Poly:=fun i=>if i=k then c else 0

theorem monomial_tail (k:Nat)(c:Int):TailZero (k+1) (monomial k c):=by
 intro i hi;simp [monomial,show i≠k by omega]
theorem prod_monomial_low (g:Poly)(k:Nat)(c:Int)(i:Nat)(hi:i<k):
 prodCoeff (monomial k c) g i=0:=by
 apply sum_zero_of_all
 intro j hj
 have h:=List.mem_range.mp hj
 simp [monomial,show j≠k by omega]
theorem prod_monomial_high (g:Poly)(k:Nat)(c:Int)(i:Nat)(hi:k≤i):
 prodCoeff (monomial k c) g i=c*g (i-k):=by
 unfold prodCoeff
 rw [sum_single _ _ k List.nodup_range (List.mem_range.mpr (by omega))]
 · simp [monomial]
 · intro j hj hn;simp [monomial,hn]

/-- Integer polynomial division by an exactly monic divisor. No field or
inverse is required, coefficients of quotient and remainder stay integral. -/
theorem monic_division (g f:Poly)(d N:Nat)(hg:MonicDegree d g)(hf:TailZero N f):
 ∃ q r, TailZero N q ∧ TailZero d r ∧ f=padd (prodCoeff g q) r:=by
 induction N generalizing f with
 | zero=>
   refine ⟨zeroPoly,zeroPoly,zero_finite,(fun _ _=>rfl),?_⟩
   rw [prod_zero_right,add_zero]
   exact funext fun i=>hf i (by omega)
 | succ N ih=>
   by_cases hn:N<d
   · refine ⟨zeroPoly,f,(fun _ _=>rfl),fun i hi=>hf i (by omega),?_⟩
     rw [prod_zero_right,add_comm,add_zero]
   · let k:=N-d
     let c:=f N
     let Q:=monomial k c
     let t:=psub f (prodCoeff g Q)
     have ht:TailZero N t:=by
       intro i hi
       have hki:k≤i:=by dsimp [k];omega
       have hv:=prod_monomial_high g k c i hki
       by_cases he:i=N
       · subst i
         have hnd:N-k=d:=by dsimp [k];omega
         have hx:prodCoeff g Q N=c:=by
           rw [prod_comm,show Q=monomial k c from rfl,hv]
           rw [hnd,hg.1,Int.mul_one]
         simp [t,psub,hx,c]
       · have hf0:=hf i (by omega)
         have hg0:=hg.2 (i-k) (by dsimp [k];omega)
         have hx:prodCoeff g Q i=0:=by
           rw [prod_comm,show Q=monomial k c from rfl,hv,hg0,Int.mul_zero]
         simp [t,psub,hf0,hx]
     obtain ⟨q,r,hq,hr,he⟩:=ih t ht
     refine ⟨padd Q q,r,?_,hr,?_⟩
     · intro i hi
       have hQ:=monomial_tail k c i (by dsimp [k];omega)
       simp [padd,show Q i=0 from hQ,hq i (by omega)]
     · rw [prod_add_right]
       funext i
       have h:=congrFun he i
       dsimp [t,psub,padd] at h ⊢
       omega

#print axioms monic_division
end Poly689
