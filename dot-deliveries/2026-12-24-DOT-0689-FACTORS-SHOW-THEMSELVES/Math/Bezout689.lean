import Algebra689
namespace Poly689
open Poly685

theorem prod_swap (a b c:Poly):
 prodCoeff a (prodCoeff b c)=prodCoeff b (prodCoeff a c):=by
 rw [←prod_assoc,prod_comm a b,prod_assoc]

theorem product_reorder {α:Type}(f:α→Poly){xs ys zs:List α}(h:SplitChoice xs ys zs):
 product f xs=prodCoeff (product f ys) (product f zs):=by
 induction h with
 | nil=>simp [product,prod_one_left]
 | leftC h ih=>simp only [product];rw [ih,prod_assoc]
 | rightC h ih=>simp only [product];rw [ih,prod_swap]

def BezoutMod (p:Int)(A B:Poly):Prop:=
 ∃ L K n m, TailZero n L ∧ TailZero m K ∧
 Cong p (padd (prodCoeff L A) (prodCoeff K B)) onePoly

/-- Exact modular Bézout identity gives same-group division for a
cross-discrepancy. No coprime existence assumption hidden here. -/
theorem cross_div_one (p:Int)(A B L K U V:Poly)
 (hbez:Cong p (padd (prodCoeff L A) (prodCoeff K B)) onePoly)
 (hzero:Cong p (padd (prodCoeff A V) (prodCoeff U B)) zeroPoly):
 Cong p U (prodCoeff A (psub (prodCoeff L U) (prodCoeff K V))):=by
 have h1:=prod_congr hbez (cong_refl p U)
 rw [prod_add_left,prod_one_left] at h1
 have h2:=prod_congr (cong_refl p K) hzero
 rw [prod_add_right,prod_zero_right] at h2
 have hd:=cong_sub h1 h2
 rw [sub_zero] at hd
 have hx:psub (padd (prodCoeff (prodCoeff L A) U) (prodCoeff (prodCoeff K B) U))
                  (padd (prodCoeff K (prodCoeff A V)) (prodCoeff K (prodCoeff U B)))=
       prodCoeff A (psub (prodCoeff L U) (prodCoeff K V)):=by
   rw [prod_assoc L A U,prod_swap L A U,prod_assoc K B U,
       prod_swap K A V,prod_comm U B,prod_sub_right]
   funext i
   simp [padd,psub];omega
 rw [hx] at hd
 exact cong_symm hd

theorem cross_div_from_bezout (p:Int)(A B:Poly)(ka kb:Nat)
 (hbez:BezoutMod p A B)(U V:Poly)(hu:TailZero ka U)(hv:TailZero kb V)
 (hzero:∀ i,p∣prodCoeff A V i+prodCoeff U B i):
 (∃ q N,TailZero N q ∧ Cong p U (prodCoeff A q)) ∧
 (∃ q N,TailZero N q ∧ Cong p V (prodCoeff B q)):=by
 obtain ⟨L,K,n,m,hL,hK,hb⟩:=hbez
 have hz:Cong p (padd (prodCoeff A V) (prodCoeff U B)) zeroPoly:=(cong_zero_iff _ _).2 hzero
 have hU:=cross_div_one p A B L K U V hb hz
 have hb':Cong p (padd (prodCoeff K B) (prodCoeff L A)) onePoly:=by rwa [add_comm]
 have hz':Cong p (padd (prodCoeff B U) (prodCoeff V A)) zeroPoly:=by
   rw [prod_comm B U,prod_comm V A,add_comm];exact hz
 have hV:=cross_div_one p B A K L V U hb' hz'
 exact ⟨⟨_,_,tailzero_sub (tailzero_prod hL hu) (tailzero_prod hK hv),hU⟩,
        ⟨_,_,tailzero_sub (tailzero_prod hK hv) (tailzero_prod hL hu),hV⟩⟩

theorem cancellation_from_bezout (p:Int)(A B:Poly)(ka kb:Nat)
 (ha:MonicDegree ka A)(hb:MonicDegree kb B)(hbez:BezoutMod p A B):
 Cancellation p A B ka kb:=by
 intro U V hu hv hz
 obtain ⟨⟨q,N,hq,hu'⟩,⟨r,M,hr,hv'⟩⟩:=cross_div_from_bezout p A B ka kb hbez U V hu hv hz
 exact ⟨low_multiple_zero p A U q ka N ha hu hq hu',low_multiple_zero p B V r kb M hb hv hr hv'⟩

/-- Ordinary field prime divisor theorem stated as the genuinely remaining
single irreducible step: one monic factor has an actual monic quotient. -/
def PrimeMonic (p:Int)(g:Poly)(dg:Nat):Prop:=
 ∀ q r rest:Poly,∀ dq dr de:Nat,
 MonicDegree dq q→MonicDegree dr r→MonicDegree de rest→
 Cong p (prodCoeff q r) (prodCoeff g rest)→
 (∃ q' k,MonicDegree k q'∧dg+k=dq∧Cong p q (prodCoeff g q'))
 ∨ (∃ r' k,MonicDegree k r'∧dg+k=dr∧Cong p r (prodCoeff g r'))

/-- Monic multiplication cancels modulo any p for finitely supported
polynomials; no field assumptions are required. -/
theorem monic_cancel (p:Int)(g q r:Poly)(dg N M:Nat)
 (hg:MonicDegree dg g)(hq:TailZero N q)(hr:TailZero M r)
 (h:Cong p (prodCoeff g q) (prodCoeff g r)):Cong p q r:=by
 have hz:Cong p (prodCoeff g (psub q r)) zeroPoly:=by
   rw [prod_sub_right]
   intro i
   simpa [psub,zeroPoly] using h i
 have hfin:=tailzero_sub hq hr
 -- low_multiple_zero only states the small multiple vanishes; use
 -- highest coefficient directly for the quotient.
 intro i
 by_cases hn:∃ i,¬p∣psub q r i
 · obtain ⟨j,hj,hnd,hmax⟩:=highest_of_nonzero p (psub q r) (N+M) hfin hn
   have hl:=prod_mod_lead p g (psub q r) dg j hg hmax
   have hc:=hz (dg+j)
   simp only [zeroPoly,Int.sub_zero] at hc
   have hh:=Int.dvd_sub hc hl
   have he:prodCoeff g (psub q r) (dg+j)-(prodCoeff g (psub q r) (dg+j)-psub q r j)=psub q r j:=by omega
   exact False.elim (hnd (he ▸ hh))
 · exact Classical.byContradiction (fun hc=>hn ⟨i,hc⟩)

theorem monic_tail {d:Nat}{q:Poly}(h:MonicDegree d q):TailZero (d+1) q:=fun i hi=>h.2 i (by omega)

theorem peel_from_prime (p:Int)(g:Poly)(dg:Nat)(hg:MonicDegree dg g)
 (hprime:PrimeMonic p g dg):Peel p g dg:=by
 intro q r rest dq dr de hq hr hrest hprod
 rcases hprime q r rest dq dr de hq hr hrest hprod with ⟨q',k,hk,he,hq'⟩|⟨r',k,hk,he,hr'⟩
 · have h:=prod_congr hq' (cong_refl p r)
   have hh:=cong_trans (cong_symm h) hprod
   rw [prod_assoc] at hh
   have hm:=prod_monic hk hr
   exact .inl ⟨q',k,hk,he,hq',monic_cancel p g (prodCoeff q' r) rest dg (k+dr+1) (de+1) hg (monic_tail hm) (monic_tail hrest) hh⟩
 · have h:=prod_congr (cong_refl p q) hr'
   have hh:=cong_trans (cong_symm h) hprod
   rw [prod_swap q g r'] at hh
   have hm:=prod_monic hq hk
   exact .inr ⟨r',k,hk,he,hr',monic_cancel p g (prodCoeff q r') rest dg (dq+k+1) (de+1) hg (monic_tail hm) (monic_tail hrest) hh⟩

#print axioms product_reorder
#print axioms cancellation_from_bezout
#print axioms monic_cancel
#print axioms peel_from_prime
end Poly689
