import Canon692
import Division689
namespace LoomE4.Poly682.Canon692
open LoomE4.Poly682.Packed LoomE4.Poly682.Missing LoomE4.Poly682.Final LoomE4.Poly682.Appearance689 LoomE4.Poly682.Arithmetic
open Poly685 Poly689
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

theorem signed_coeff (P Q T k:Nat):coeffs (fcoeff P Q T k)=psub (poly P T k) (poly Q T k):=by
 funext i
 induction k generalizing P Q i with
 | zero=>simp [fcoeff,coeffs,psub,poly,lowDigits]
 | succ k ih=>
   cases i with
   | zero=>simp [fcoeff,coeffs,psub,poly,lowDigits]
   | succ i=>exact ih _ _ _

theorem canonical_sub (P Q T p k:Nat)(hp:0<p)(hT:p≤T):
    Canon (subCode P Q T p k) T p k:=by
 rw [subMeaning]
 let xs:=subDigits p (lower P T k) (lower Q T k)
 have hl:xs.length=k:=by
   dsimp [xs];simp [subDigits,lower_length]
 have hsmall:∀ c∈xs,c<p:=lower_mod_norm _ _ _ hp
 have he:lower (pack T xs) T k=xs:=by
   rw [←hl];exact lowerPack _ (by omega) _ (fun c hc=>Nat.lt_of_lt_of_le (hsmall c hc) hT)
 change Canon (pack T xs) T p k
 unfold Canon;rw [he];exact ⟨rfl,hsmall⟩

theorem sub_mod_poly (P Q T p k:Nat)(hp:0<p)(hT:p≤T):
    Cong p (poly (subCode P Q T p k) T k) (psub (poly P T k) (poly Q T k)):=by
 have h:=sub_encoding_cong P Q T p k hp hT
 rw [signed_coeff] at h
 exact cong_symm h

theorem pack_append (T:Nat)(xs ys:List Nat):pack T (xs++ys)=pack T xs+T^xs.length*pack T ys:=by
 induction xs with
 | nil=>simp [pack]
 | cons x xs ih=>simp [pack,ih,Nat.pow_succ,Nat.mul_add,Nat.mul_assoc,Nat.mul_comm,Nat.mul_left_comm];omega

theorem shift_pack (T:Nat)(s:Nat)(xs:List Nat):
    pack T (List.replicate s 0++xs)=T^s*pack T xs:=by
 induction s with
 | zero=>simp [pack]
 | succ s ih=>simp [List.replicate_succ,pack,ih,Nat.pow_succ,Nat.mul_assoc,Nat.mul_comm,Nat.mul_left_comm]

theorem coeff_shift (s:Nat)(xs:List Nat)(i:Nat):
    coeffs (castL (List.replicate s 0++xs)) i =
      (if i<s then 0 else coeffs (castL xs) (i-s)):=by
 induction s generalizing i with
 | zero=>simp
 | succ s ih=>
   cases i with
   | zero=>simp [coeffs,castL,List.replicate_succ]
   | succ i=>simpa [coeffs,castL,List.replicate_succ,Nat.succ_lt_succ_iff,Nat.succ_sub_succ_eq_sub] using ih i

/-- Exact packed interpretation of one shifted scaled divisor, no carry. -/
theorem shifted_divisor (G T p d s c:Nat)(hT:0<T)(hc:c<p)(hbig:p*p<T)
    (hG:Canon G T p (d+1)):
    poly (c*G*T^s) T (s+d+1)=prodCoeff (monomial s c) (poly G T (d+1)):=by
 let xs:=lower G T (d+1)
 let ys:=List.replicate s 0++scale c xs
 have hlen:ys.length=s+d+1:=by simp [ys,xs,scale,lower_length];omega
 have hpack:pack T ys=c*G*T^s:=by
   rw [show ys=List.replicate s 0++scale c xs from rfl,shift_pack,pack_scale,hG.1];rw [Nat.mul_comm]
 have hsmall:∀ x∈ys,x<T:=by
   intro x hx
   simp only [ys,List.mem_append] at hx
   rcases hx with hh|hh
   · have hzero:x=0:=(List.mem_replicate.mp hh).2
     omega
   · have hb:=scale_bound c p p xs (by omega) (fun x hx=>Nat.le_of_lt (hG.2 x hx)) x hh
     omega
 rw [←hpack,←hlen,poly_of_pack T p ys hT hsmall]
 funext i
 rw [show ys=List.replicate s 0++scale c xs from rfl,coeff_shift]
 by_cases hi:i<s
 · rw [if_pos hi,prod_monomial_low _ _ _ _ hi]
 · rw [if_neg hi,prod_monomial_high _ _ _ _ (by omega),cast_scale]
   change coeff (scaleI c (castL xs)) (i-s) = (c:Int)*poly G T (d+1) (i-s)
   rw [coeff_scale]
   have he:coeffs (castL xs)=poly G T (d+1):=by unfold poly;rw [low_cast]
   exact congrArg (fun z:Int=>(c:Int)*z) (congrFun he (i-s))

#print axioms signed_coeff
#print axioms canonical_sub
#print axioms sub_mod_poly
#print axioms shifted_divisor
end LoomE4.Poly682.Canon692
