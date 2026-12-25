import Packing689
import Bezout689
namespace LoomE4.Poly682.Appearance689
open LoomE4.Poly682.Final LoomE4.Poly682.Main LoomE4.Poly682.Missing LoomE4.Poly682.Subsets LoomE4.Poly682.Packed LoomE4.Poly682.CenterJoin LoomE4.Poly682.Valid
open LoomE4.Poly682.Arithmetic LoomE4.Poly682
open Poly685
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

theorem factor_facts (raw:List Value)(n p M T target:Nat)(gs:List (Nat×Nat))(i d P:Nat)
    (hv:validFacts raw n p M T target gs i d P):
    d+(gs.map Prod.fst).sum=n ∧ ∀ g∈gs,0<g.1 ∧ digitsCode g.2 T M 1 g.1=1:=by
 induction gs generalizing i d P with
 | nil=>simpa [validFacts] using hv.1
 | cons g gs ih=>
   obtain ⟨hpos,_,hd,_,_,ht⟩:=hv
   obtain ⟨hs,hg⟩:=ih _ _ _ ht
   constructor
   · simp;omega
   · intro g' hg'
     rcases List.mem_cons.mp hg' with rfl|hh
     · exact ⟨hpos,hd⟩
     · exact hg g' hh

theorem selected_sum_le {gs chosen:List (Nat×Nat)}(hc:Subsets.Choice gs chosen):
    (chosen.map Prod.fst).sum≤(gs.map Prod.fst).sum:=by
 induction hc <;> simp_all <;> omega

theorem choice_mem {gs chosen:List (Nat×Nat)}(hc:Subsets.Choice gs chosen):
    ∀ x∈chosen,x∈gs:=by
 induction hc <;> simp_all <;> grind

theorem inputFactorEncoding (T M d P:Nat)(hM:1<M)(hMT:M≤T)(h:digitsCode P T M 1 d=1):
    pack T (lower P T (d+1))=P ∧ ∀ c∈lower P T (d+1),c<M:=by
 obtain ⟨hd,hpack⟩:=digitsMeaning P T M 1 d h
 let xs:=lower P T d++[1]
 have hl:xs.length=d+1:=by simp [xs,lower_length]
 have hb:∀ c∈xs,c<M:=by
   intro c hc
   simp [xs] at hc
   rcases hc with h|rfl
   · exact hd c h
   · exact hM
 have hp:pack T xs=P:=hpack
 have hT:0<T:=by omega
 have he:lower P T (d+1)=xs:=by rw [←hp,←hl]; exact lowerPack _ hT _ (fun c hc=>Nat.lt_of_lt_of_le (hb c hc) hMT)
 rw [he];exact ⟨hp,hb⟩

theorem init_poly (T:Nat)(hT:1<T):Poly685.coeffs (lowDigits 1 T 1)=Missing.onePoly:=by
 funext i
 cases i with
 | zero=>simp [Poly685.coeffs,lowDigits,Missing.onePoly,Nat.mod_eq_of_lt hT]
 | succ i=>simp [Poly685.coeffs,lowDigits,Missing.onePoly]

theorem selected_packed (n T M:Nat)(hM:1<M)(hMT:M≤T)(hT:T=(n+1)*(M*M)+1)
    (d P:Nat)(xs:List (Nat×Nat))(hdeg:d+(xs.map Prod.fst).sum≤n)
    (hP:pack T (lower P T (d+1))=P)
    (hres:∀ c∈lower P T (d+1),c<M)
    (hxs:∀ g∈xs,0<g.1 ∧ digitsCode g.2 T M 1 g.1=1):
    let z:=selected T M d P xs
    pack T (lower z.2 T (z.1+1))=z.2 ∧
    Poly685.Cong M (liftPoly T z) (Poly685.prodCoeff (Poly685.coeffs (lowDigits P T (d+1))) (productPoly T xs)):=by
 induction xs generalizing d P with
 | nil=>
   simp only [selected,productPoly,liftPoly]
   change pack T (lower P T (d+1))=P ∧ Cong M (coeffs (lowDigits P T (d+1))) (prodCoeff (coeffs (lowDigits P T (d+1))) Poly689.onePoly)
   rw [Poly689.prod_one_right]
   exact ⟨hP,Poly689.cong_refl _ _⟩
 | cons g gs ih=>
   obtain ⟨_,hg⟩:=hxs g (by simp)
   obtain ⟨hpack,hresg⟩:=inputFactorEncoding T M g.1 g.2 hM hMT hg
   have hs:(d+1)*(M*M)<T:=by
     have hh:d+1≤n+1:=by simp at hdeg;omega
     have hmul:=Nat.mul_le_mul_right (M*M) hh
     omega
   obtain ⟨hp',hc'⟩:=productStep P g.2 T M d g.1 (by omega) hMT hP hpack hres hresg hs
   let R:=subCode (P*g.2) 0 T M (d+g.1+1)
   have htail:d+g.1+(gs.map Prod.fst).sum≤n:=by simp at hdeg;omega
   obtain ⟨hout,hcong⟩:=ih (d+g.1) R htail hp' (normResidues _ _ _ _ (by omega) hMT) (fun g hg=>hxs g (by simp [hg]))
   simp only [selected,productPoly]
   refine ⟨hout,?_⟩
   have hc:Cong M (prodCoeff (coeffs (lowDigits R T (d+g.1+1))) (productPoly T gs))
       (prodCoeff (prodCoeff (coeffs (lowDigits P T (d+1))) (liftPoly T g)) (productPoly T gs)) :=
     Poly689.prod_congr hc' (Poly689.cong_refl _ _)
   rw [Poly689.prod_assoc] at hc
   exact Poly689.cong_trans hcong hc

theorem packedFromValid (n p a Fp Fm:Nat)(gs chosen:List (Nat×Nat))
    (hm:mainFacts n p a Fp Fm (gs.map fval))
    (hv:validFacts (gs.map fval) n p (sourceM p a) (sourceT n p a)
      (subCode Fp Fm (sourceT n p a) (sourceM p a) (n+1)) gs 0 0 1)
    (hc:Subsets.Choice gs chosen):
    let T:=sourceT n p a
    let M:=sourceM p a
    let z:=selected T M 0 1 chosen
    z.1=(chosen.map Prod.fst).sum ∧
    Poly685.Cong M (liftPoly T z) (productPoly T chosen):=by
 dsimp
 let T:=sourceT n p a
 let M:=sourceM p a
 have hT:T=(n+1)*(M*M)+1:=rfl
 have hp:2≤p:=hm.2.1
 have ha:0<a:=hm.2.2.1
 have hM:1<M:=Nat.one_lt_pow (by omega) (by omega)
 have hMT:M≤T:=by
   have h1:M≤M*M:=by simpa using Nat.mul_le_mul_left M (show 1≤M by omega)
   have h2:M*M≤(n+1)*(M*M):=by simpa using Nat.mul_le_mul_right (M*M) (show 1≤n+1 by omega)
   omega
 have hinit:pack T (lower 1 T 1)=1:=by simp [lower,pack,Nat.mod_eq_of_lt (show 1<T by omega)]
 obtain ⟨hs,hf⟩:=factor_facts _ _ _ _ _ _ _ _ _ _ hv
 have hh:=selected_sum_le hc
 have hmemb:=choice_mem hc
 obtain ⟨_,hcong⟩:=selected_packed n T M hM hMT hT 0 1 chosen (by omega)
   hinit (initialResidues _ _ hM hMT) (fun g hg=>hf g (hmemb g hg))
 have hi:=init_poly T (by omega)
 change Cong M (liftPoly T (selected T M 0 1 chosen)) (prodCoeff (coeffs (lowDigits 1 T 1)) (productPoly T chosen)) at hcong
 rw [hi] at hcong
 change Cong M (liftPoly T (selected T M 0 1 chosen)) (prodCoeff Poly689.onePoly (productPoly T chosen)) at hcong
 rw [Poly689.prod_one_left] at hcong
 exact ⟨by simpa using degree_selected T M 0 1 chosen,hcong⟩
#print axioms inputFactorEncoding
#print axioms selected_packed
#print axioms packedFromValid
end LoomE4.Poly682.Appearance689
