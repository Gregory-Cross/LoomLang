import Remaining692
import PolyTrial682
import FieldSource692
namespace LoomE4.Poly682.Canon692
open LoomE4 LoomE4.Poly682 LoomE4.Poly682.Packed LoomE4.Poly682.Missing LoomE4.Poly682.Final LoomE4.Poly682.Appearance689 LoomE4.Poly682.Arithmetic
open Poly685 Poly689
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

def residues (u:Poly)(p k:Nat):List Nat:=(List.range k).map (fun i=>((u i)%(p:Int)).toNat)++[1]

theorem residue_length (u:Poly)(p k:Nat):(residues u p k).length=k+1:=by simp [residues]

theorem residue_bound (u:Poly)(p k:Nat)(hp:1<p):∀ x∈residues u p k,x<p:=by
 intro x hx
 simp only [residues,List.mem_append,List.mem_map,List.mem_singleton] at hx
 rcases hx with ⟨i,hi,rfl⟩|rfl
 · have hh:=Int.emod_lt_of_pos (u i) (show (0:Int)<p by omega)
   omega
 · exact hp

theorem residue_monic (u:Poly)(p k:Nat)(hp:1<p)(hmono:Poly689.MonicDegree k u):
    Poly689.MonicDegree k (coeffs (castL (residues u p k))):=by
 constructor
 · unfold coeffs castL
   simp [residues,List.getElem?_append_right]
 · intro i hi
   unfold coeffs
   have hlen:(castL (residues u p k)).length=k+1:=by simp [castL,residue_length]
   rw [List.getElem?_eq_none (by omega)];rfl

theorem residue_cong (u:Poly)(p k:Nat)(hp:1<p)(hmono:Poly689.MonicDegree k u):
    Cong p (coeffs (castL (residues u p k))) u:=by
 intro i
 by_cases hi:i<k
 · have he : coeffs (castL (residues u p k)) i=(u i)%(p:Int):=by
     unfold coeffs castL
     simp only [List.getElem?_map,residues]
     rw [List.getElem?_append_left (by simp [hi]),List.getElem?_map,List.getElem?_eq_getElem (by simpa using hi)]
     simp [Int.toNat_of_nonneg (Int.emod_nonneg _ (by omega:(p:Int)≠0))]
   rw [he]
   refine ⟨-(u i/(p:Int)),?_⟩
   have hh:=Int.emod_add_mul_ediv (u i) p
   rw [Int.mul_neg];omega
 · by_cases h:i=k
   · subst i;rw [(residue_monic u p k hp hmono).1,hmono.1];simp
   · have hgt:k<i:=by omega
     rw [(residue_monic u p k hp hmono).2 i hgt,hmono.2 i hgt];simp

theorem actual_candidate (u:Poly)(p T k:Nat)(hp:1<p)(hT:p≤T)(hu:Poly689.MonicDegree k u):
    ∃ code<p^k, let G:=candidateCode code p T k
       Canon G T p (k+1) ∧ Poly689.MonicDegree k (poly G T (k+1)) ∧ Cong p (poly G T (k+1)) u:=by
 let xs:=(List.range k).map (fun i=>((u i)%(p:Int)).toNat)
 have hlen:xs.length=k:=by simp [xs]
 have hx:∀ x∈xs,x<p:=by intro x hx;exact residue_bound u p k hp x (List.mem_append_left _ hx)
 obtain ⟨code,hcode,hG⟩:=candidateCovers p T (by omega) xs hx
 have hc:code<p^k:=by simpa [hlen] using hcode
 refine ⟨code,hc,?_⟩
 dsimp
 have hg:candidateCode code p T k=pack T (residues u p k):=by simpa [hlen,residues,xs] using hG
 let ys:=residues u p k
 have hy:∀ x∈ys,x<p:=residue_bound _ _ _ hp
 have he:lower (pack T ys) T (k+1)=ys:=by
   rw [←residue_length u p k];exact lowerPack _ (by omega) _ (fun c hc=>Nat.lt_of_lt_of_le (hy c hc) hT)
 have hpoly:poly (pack T ys) T (k+1)=coeffs (castL ys):=by unfold poly;rw [low_cast,he]
 rw [hg,hpoly]
 exact ⟨⟨by rw [he],by rw [he];exact hy⟩,residue_monic u p k hp hu,residue_cong u p k hp hu⟩

theorem normalized_lift (P T p d:Nat)(hp:0<p)(hT:p≤T):
    Cong p (poly (subCode P 0 T p (d+1)) T (d+1)) (liftPoly T (d,P)):=by
 have h:=sub_mod_poly P 0 T p (d+1) hp hT
 have hz:poly 0 T (d+1)=zeroPoly:=by
   funext i
   by_cases hi:i<d+1
   · rw [poly_digit _ _ _ _ hi];simp [zeroPoly]
   · rw [poly_tail _ _ _ _ (by omega)];rfl
 rw [hz] at h
 have he:psub (poly P T (d+1)) zeroPoly=poly P T (d+1):=by funext i;simp [psub,zeroPoly]
 rw [he] at h
 exact h

theorem actual_trial_irreducible (P T p d:Nat)(hp:1<p)(hT:p≤T)(hbig:p*p<T)
    (hmono:Poly689.MonicDegree d (liftPoly T (d,P)))
    (h:program.value 10 [.nat P,.nat d,.nat p,.nat T]=some (.nat 1)):
    Poly689.IrreducibleMod p (liftPoly T (d,P)) d:=by
 intro u v j k hj hk hsum hu hv hprod
 let F:=subCode P 0 T p (d+1)
 have hF:Canon F T p (d+1):=canon_pack _ _ _ _ (by omega) hT
 have hf:=normalized_lift P T p d (by omega) hT
 have hsmall (u v:Poly)(j k:Nat)(hj:0<j)(hjk:j≤k)(hs:j+k=d)
     (hu:Poly689.MonicDegree j u)(hv:Poly689.MonicDegree k v)
     (hprod:Cong p (prodCoeff u v) (liftPoly T (d,P))):False:=by
   obtain ⟨code,hcode,hcan,hmon,hG⟩:=actual_candidate u p T j hp hT hu
   let G:=candidateCode code p T j
   have hprod2:Cong p (prodCoeff (poly G T (j+1)) v) (prodCoeff u v):=prod_congr hG (cong_refl _ _)
   have hc:=cong_trans hf (cong_symm (cong_trans hprod2 hprod))
   have hzero:=remainder_zero F G T p j d (by omega) (by omega) hT hbig hj hF hcan hmon ⟨v,k+1,monic_tail hv,hc⟩
   have hnonzero:=irreducSound P d p T h j code (by omega) (by omega) hcode
   exact hnonzero hzero
 by_cases hsmall0:j≤k
 · exact hsmall u v j k hj hsmall0 hsum hu hv hprod
 · rw [prod_comm] at hprod
   exact hsmall v u k j hk (by omega) (by omega) hv hu hprod
#print axioms residue_cong
#print axioms actual_candidate
#print axioms normalized_lift
#print axioms actual_trial_irreducible
end LoomE4.Poly682.Canon692
