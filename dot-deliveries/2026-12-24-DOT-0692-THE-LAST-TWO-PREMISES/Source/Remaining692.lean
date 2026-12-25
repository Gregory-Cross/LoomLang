import ModStep692
namespace LoomE4.Poly682.Canon692
open LoomE4.Poly682.Packed LoomE4.Poly682.Missing LoomE4.Poly682.Final LoomE4.Poly682.Appearance689 LoomE4.Poly682.Arithmetic
open Poly685 Poly689
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

theorem digit_mem (P T k i:Nat)(hi:i<k):
    (P/T^i)%T∈lower P T k:=by
 induction k generalizing P i with
 | zero=>omega
 | succ k ih=>
   cases i with
   | zero=>simp [lower]
   | succ i=>
     rw [Nat.pow_succ,←Nat.mul_comm T,←Nat.div_div_eq_div_mul]
     exact List.mem_cons_of_mem _ (ih _ _ (by omega))

theorem canon_digit_bound (P T p k i:Nat)(hi:i<k)(h:Canon P T p k):
    (P/T^i)%T<p:=h.2 _ (digit_mem P T k i hi)

theorem lower_last (P T k:Nat):
    lower P T (k+1)=lower P T k++[(P/T^k)%T]:=by
 induction k generalizing P with
 | zero=>simp [lower]
 | succ k ih=>
   rw [Nat.pow_succ,←Nat.mul_comm T,←Nat.div_div_eq_div_mul]
   change P%T::lower (P/T) T (k+1)=P%T::(lower (P/T) T k++[(P/T/T^k)%T])
   rw [ih]

theorem trunc_zero (P T p k:Nat)(hc:Canon P T p (k+1))(hz:(P/T^k)%T=0):
    Canon P T p k ∧ poly P T k=poly P T (k+1):=by
 constructor
 · unfold Canon at hc ⊢
   rw [lower_last,hz] at hc
   constructor
   · simpa [pack_append,pack] using hc.1
   · intro c hmem;exact hc.2 c (List.mem_append_left _ hmem)
 · funext i
   by_cases hi:i<k
   · rw [poly_digit _ _ _ _ hi,poly_digit _ _ _ _ (by omega)]
   · rw [poly_tail P T k i (by omega)]
     by_cases he:i=k
     · subst i;rw [poly_digit _ _ _ _ (by omega),hz];rfl
     · rw [poly_tail P T (k+1) i (by omega)]

theorem zero_if_small (F G T p e d:Nat)(hp:0<p)(hT:0<T)(hsmall:e<d)
    (hF:Canon F T p (e+1))(hG:Poly689.MonicDegree d (poly G T (d+1)))
    (hdiv:∃ Q N,TailZero N Q ∧ Cong p (poly F T (e+1)) (prodCoeff (poly G T (d+1)) Q)):
    F=0:=by
 obtain ⟨Q,N,hQ,hc⟩:=hdiv
 have htail:TailZero d (poly F T (e+1)):=fun i hi=>poly_tail _ _ _ _ (by omega)
 exact canon_zero _ _ _ _ hF hp hT (low_multiple_zero p _ _ _ d N hG htail hQ hc)

theorem remainder_zero (F G T p d e:Nat)(hp:0<p)(hT:0<T)(hpd:p≤T)(hbig:p*p<T)
    (hd:0<d)(hF:Canon F T p (e+1))(hG:Canon G T p (d+1))
    (hm:Poly689.MonicDegree d (poly G T (d+1)))
    (hdiv:∃ Q N,TailZero N Q ∧ Cong p (poly F T (e+1)) (prodCoeff (poly G T (d+1)) Q)):
    remainderCode F G d T p e=0:=by
 induction e generalizing F with
 | zero=>simpa [remainderCode] using zero_if_small F G T p 0 d hp hT hd hF hm hdiv
 | succ e ih=>
   by_cases he:e+1<d
   · simp [remainderCode,he,zero_if_small F G T p (e+1) d hp hT he hF hm hdiv]
   · let c:=(F/T^(e+1))%T
     let s:=e+1-d
     let R:=subCode F (c*G*T^s) T p (e+2)
     have hc:c<p:=canon_digit_bound F T p (e+2) (e+1) (by omega) hF
     have hR:Canon R T p (e+2):=canonical_sub _ _ _ _ _ hp hpd
     have hshift:=shifted_divisor G T p d s c hT hc hbig hG
     have hseq:s+d+1=e+2:=by dsimp [s];omega
     rw [hseq] at hshift
     have hsub:=sub_mod_poly F (c*G*T^s) T p (e+2) hp hpd
     rw [hshift] at hsub
     have hlead:poly F T (e+2) (e+1)=(c:Int):=poly_digit _ _ _ _ (by omega)
     have hmon:prodCoeff (monomial s c) (poly G T (d+1)) (e+1)=(c:Int):=by
       rw [prod_monomial_high _ _ _ _ (by dsimp [s];omega)]
       rw [show e+1-s=d by dsimp [s];omega,hm.1,Int.mul_one]
     have hdvd:(p:Int)∣poly R T (e+2) (e+1):=by
       have hh:=hsub (e+1)
       simpa [psub,hlead,hmon,R] using hh
     have hcast:poly R T (e+2) (e+1)=((R/T^(e+1))%T:Nat):=poly_digit _ _ _ _ (by omega)
     rw [hcast] at hdvd
     have hnat:p∣(R/T^(e+1))%T:=Int.natCast_dvd_natCast.mp hdvd
     have hlt:=canon_digit_bound R T p (e+2) (e+1) (by omega) hR
     have hz:(R/T^(e+1))%T=0:=by
       by_cases hn:(R/T^(e+1))%T=0
       · exact hn
       · have :=Nat.le_of_dvd (by omega:0<(R/T^(e+1))%T) hnat;omega
     obtain ⟨hRt,hpoly⟩:=trunc_zero R T p (e+1) hR hz
     obtain ⟨Q,N,hQ,hfq⟩:=hdiv
     let Q':=psub Q (monomial s c)
     have hQ':TailZero (N+(s+1)) Q':=tailzero_sub hQ (monomial_tail s c)
     have hdiv' : Cong p (poly R T (e+1)) (prodCoeff (poly G T (d+1)) Q'):=by
       rw [hpoly,show Q'=psub Q (monomial s c) from rfl,prod_sub_right]
       rw [prod_comm (poly G T (d+1)) (monomial s c)]
       exact cong_trans hsub (cong_sub hfq (cong_refl _ _))
     have hres:=ih R hRt ⟨Q',_,hQ',hdiv'⟩
     simpa [remainderCode,he,R,c,s] using hres
#print axioms digit_mem
#print axioms trunc_zero
#print axioms zero_if_small
#print axioms remainder_zero
end LoomE4.Poly682.Canon692
