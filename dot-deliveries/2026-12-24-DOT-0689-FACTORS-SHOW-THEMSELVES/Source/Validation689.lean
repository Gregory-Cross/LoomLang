import SubsetPacking689
namespace LoomE4.Poly682.Appearance689
open LoomE4.Poly682.Final LoomE4.Poly682.Main LoomE4.Poly682.Missing LoomE4.Poly682.Subsets LoomE4.Poly682.Packed LoomE4.Poly682.CenterJoin LoomE4.Poly682.Valid
open LoomE4.Poly682.Arithmetic LoomE4.Poly682
open Poly685
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

theorem monic_list (xs:List Int)(h:xs.getLast?=some 1):MonicDegree (xs.length-1) (coeffs xs):=by
 constructor
 · rw [List.getLast?_eq_getElem?] at h
   simp [coeffs,h]
 · intro j hj
   have he:xs[j]?=none:=List.getElem?_eq_none (by omega)
   simp [coeffs,he]


theorem digit_final (P T M z k:Nat)(hT:z<T)(h:digitsCode P T M z k=1):
    (lower P T (k+1)).getLast?=some z:=by
 induction k generalizing P with
 | zero=>
   have hp:P=z:=by by_cases he:P=z <;> simp_all [digitsCode]
   simp [lower,hp,Nat.mod_eq_of_lt hT]
 | succ k ih=>
   by_cases hb:P%T<M
   · have ht:digitsCode (P/T) T M z k=1:=by simpa [digitsCode,hb] using h
     have hlast:=ih _ ht
     have hne:lower (P/T) T (k+1)≠[]:=by simp [lower]
     change (P%T::lower (P/T) T (k+1)).getLast?=some z
     rw [List.getLast?_eq_getElem?] at hlast ⊢
     simp only [List.length_cons,lower_length,Nat.add_sub_cancel,List.getElem?_cons_succ]
     simpa [lower_length] using hlast
   · simp [digitsCode,hb] at h

theorem monic_lift (T M d P:Nat)(hT:1<T)(h:digitsCode P T M 1 d=1):
    MonicDegree d (liftPoly T (d,P)):=by
 have hlast:=digit_final P T M 1 d hT h
 have hl:(lowDigits P T (d+1)).length=d+1:=by rw [low_cast];simp [castL,lower_length]
 have hc:(lowDigits P T (d+1)).getLast?=some 1:=by
   rw [low_cast,castL,List.getLast?_map,hlast];rfl
 have hh:=monic_list _ hc
 rw [hl,Nat.add_sub_cancel] at hh
 exact hh

theorem cast_mod_witness (x M:Nat) :
    (x:Int)=(x%M:Nat)+(M:Int)*((x/M:Nat):Int):=by
 have h:=congrArg Int.ofNat (Nat.mod_add_div x M)
 change ((x%M:Nat):Int)+(M:Int)*((x/M:Nat):Int)=(x:Int) at h
 exact h.symm

theorem sub_digit_cong (x y M:Nat)(hM:0<M):
    (M:Int)∣(x:Int)-y-(((x%M+M-y%M)%M:Nat):Int):=by
 let t:=x%M+M-y%M
 have hty : y%M ≤ x%M+M:=by have := Nat.mod_lt y hM;omega
 have ht : (t:Int)=((x%M:Nat):Int)+M-((y%M:Nat):Int):=by dsimp [t];omega
 refine ⟨(x/M:Int)-(y/M:Int)+(t/M:Int)-1,?_⟩
 change (x:Int)-(y:Int)-((t%M:Nat):Int)=(M:Int)*((↑(x/M:Nat):Int)-(↑(y/M:Nat):Int)+(↑(t/M:Nat):Int)-1)
 have hx:=cast_mod_witness x M
 have hy:=cast_mod_witness y M
 have hz:=cast_mod_witness t M
 rw [Int.mul_sub,Int.mul_add,Int.mul_sub,Int.mul_one]
 omega

theorem sub_encoding_cong (P Q T M k:Nat)(hM:0<M)(hMT:M≤T):
    Cong M (coeffs (fcoeff P Q T k)) (coeffs (lowDigits (subCode P Q T M k) T k)) :=by
 induction k generalizing P Q with
 | zero=>exact Poly689.cong_refl _ _
 | succ k ih=>
   intro j
   let t:=((P%T)%M+M-(Q%T)%M)%M
   let R:=subCode (P/T) (Q/T) T M k
   have ht:t<T:=Nat.lt_of_lt_of_le (Nat.mod_lt _ hM) hMT
   have h0:(subCode P Q T M (k+1))%T=t:=(packHead _ _ _ (by omega) ht).1
   have h1:(subCode P Q T M (k+1))/T=R:=(packHead _ _ _ (by omega) ht).2
   cases j with
   | zero=>simpa [fcoeff,lowDigits,coeffs,h0,t] using sub_digit_cong (P%T) (Q%T) M hM
   | succ j=>simpa [fcoeff,lowDigits,coeffs,h1,R] using ih (P/T) (Q/T) j

theorem all_choice (gs:List (Nat×Nat)):Subsets.Choice gs gs:=by
 induction gs with
 | nil=>exact .nil
 | cons g gs ih=>exact .takeC ih

theorem valid_target (raw:List Value)(n p M T target:Nat)(gs:List (Nat×Nat))(i d P:Nat)
    (hv:validFacts raw n p M T target gs i d P):
    selected T M d P gs=(n,target):=by
 induction gs generalizing i d P with
 | nil=>obtain ⟨hd,hp⟩:=hv; simp [selected,hd,hp]
 | cons g gs ih=>exact ih _ _ _ hv.2.2.2.2.2

/-- Actual validation loop's product equality is a coefficientwise congruence. -/
theorem actual_mod_product (n p a Fp Fm:Nat)(gs:List (Nat×Nat))
    (hm:mainFacts n p a Fp Fm (gs.map fval))
    (hv:validFacts (gs.map fval) n p (sourceM p a) (sourceT n p a)
      (subCode Fp Fm (sourceT n p a) (sourceM p a) (n+1)) gs 0 0 1):
    Cong (sourceM p a) (coeffs (fcoeff Fp Fm (sourceT n p a) (n+1))) (productPoly (sourceT n p a) gs):=by
 let T:=sourceT n p a
 let M:=sourceM p a
 have hp:2≤p:=hm.2.1
 have ha:0<a:=hm.2.2.1
 have hM:1<M:=Nat.one_lt_pow (by omega) (by omega)
 have hMT:M≤T:=by
   have h1:M≤M*M:=by simpa using Nat.mul_le_mul_left M (show 1≤M by omega)
   have h2:M*M≤(n+1)*(M*M):=by simpa using Nat.mul_le_mul_right (M*M) (show 1≤n+1 by omega)
   have hT:T=(n+1)*(M*M)+1:=rfl
   omega
 obtain ⟨_,hc⟩:=packedFromValid n p a Fp Fm gs gs hm hv (all_choice gs)
 have hh:=valid_target _ n p M T _ _ 0 0 1 hv
 change Cong M (liftPoly T (selected T M 0 1 gs)) (productPoly T gs) at hc
 rw [hh] at hc
 exact Poly689.cong_trans (sub_encoding_cong Fp Fm T M (n+1) (by omega) hMT) hc

#print axioms monic_list
#print axioms digit_final
#print axioms monic_lift
#print axioms sub_digit_cong
#print axioms sub_encoding_cong
#print axioms valid_target
#print axioms actual_mod_product
end LoomE4.Poly682.Appearance689
