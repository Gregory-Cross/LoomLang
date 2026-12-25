import Normalize692
namespace Poly689
open Poly685

def LinearCombination (p:Int)(A B f:Poly):Prop:=
 ∃ L K n m,TailZero n L ∧ TailZero m K ∧
 Cong p f (padd (prodCoeff L A) (prodCoeff K B))

theorem linear_A (p:Int)(A B:Poly):LinearCombination p A B A:=by
 refine ⟨onePoly,zeroPoly,1,0,one_finite,zero_finite,?_⟩
 rw [prod_one_left,prod_zero_left,add_zero]
 exact cong_refl p A
theorem linear_B (p:Int)(A B:Poly):LinearCombination p A B B:=by
 refine ⟨zeroPoly,onePoly,0,1,zero_finite,one_finite,?_⟩
 rw [prod_one_left,prod_zero_left,add_comm,add_zero]
 exact cong_refl p B
theorem linear_congr {p:Int}{A B f g:Poly}(h:Cong p f g)(hg:LinearCombination p A B g):LinearCombination p A B f:=by
 obtain ⟨L,K,n,m,hL,hK,hg⟩:=hg
 exact ⟨L,K,n,m,hL,hK,cong_trans h hg⟩
theorem linear_mul {p:Int}{A B f g:Poly}{N:Nat}(hf:LinearCombination p A B f)(hg:TailZero N g):
 LinearCombination p A B (prodCoeff g f):=by
 obtain ⟨L,K,n,m,hL,hK,hf⟩:=hf
 have h:=prod_congr (cong_refl p g) hf
 rw [prod_add_right,←prod_assoc,←prod_assoc] at h
 exact ⟨_,_,N+n,N+m,tailzero_prod hg hL,tailzero_prod hg hK,h⟩
theorem linear_sub {p:Int}{A B f g:Poly}(hf:LinearCombination p A B f)(hg:LinearCombination p A B g):
 LinearCombination p A B (psub f g):=by
 obtain ⟨L,K,n,m,hL,hK,hf⟩:=hf
 obtain ⟨U,V,k,l,hU,hV,hg⟩:=hg
 have h:=cong_sub hf hg
 refine ⟨psub L U,psub K V,n+k,m+l,tailzero_sub hL hU,tailzero_sub hK hV,?_⟩
 rw [prod_sub_left,prod_sub_left]
 have he:psub (padd (prodCoeff L A) (prodCoeff K B)) (padd (prodCoeff U A) (prodCoeff V B))=
  padd (psub (prodCoeff L A) (prodCoeff U A)) (psub (prodCoeff K B) (prodCoeff V B)):=by
   funext i;simp [psub,padd];omega
 rwa [he] at h
theorem linear_scale {p:Int}{A B f:Poly}(v:Int)(hf:LinearCombination p A B f):
 LinearCombination p A B (pscale v f):=by
 let c:=pscale v onePoly
 have htail:TailZero 1 c:=by intro i hi;simp [c,pscale,onePoly,show i≠0 by omega]
 have h:=linear_mul hf htail
 simpa [c,prod_scale_left,prod_one_left] using h

theorem leastNat (P:Nat→Prop)(n:Nat)(hn:P n):∃ d,P d ∧ ∀ j,j<d→¬P j:=by
 induction n using Nat.strongRecOn with
 | ind n ih=>
   by_cases h:∃ j,j<n ∧ P j
   · obtain ⟨j,hj,hp⟩:=h;exact ih j hj hp
   · exact ⟨n,hn,fun j hj hp=>h ⟨j,hj,hp⟩⟩

/-- A least-degree monic linear combination divides all finite
linear combinations modulo p, by actual integer monic division and
normalization of any nonzero remainder. -/
theorem minimal_divides (p:Int)(hun:ScalarUnits p)(A B g f:Poly)(d N:Nat)
 (hg:MonicDegree d g)(hlin:LinearCombination p A B g)
 (hmin:∀ j,j<d→¬∃ h,MonicDegree j h ∧ LinearCombination p A B h)
 (hf:TailZero N f)(hfl:LinearCombination p A B f):
 ∃ q,TailZero N q ∧ Cong p f (prodCoeff g q):=by
 obtain ⟨q,r,hq,hr,he⟩:=monic_division g f d N hg hf
 have hqg:=linear_mul hlin hq
 rw [prod_comm q g] at hqg
 have hrl:LinearCombination p A B r:=by
   have h:=linear_sub hfl hqg
   have heq:psub f (prodCoeff g q)=r:=by rw [he,add_sub_cancel]
   simpa [heq] using h
 have hrz:∀ i,p∣r i:=by
   apply Classical.byContradiction
   intro hh
   have hn:∃ i,¬p∣r i:=by
     apply Classical.byContradiction
     intro h
     exact hh (fun i=>Classical.byContradiction (fun hi=>h ⟨i,hi⟩))
   obtain ⟨g',j,v,hjd,hgj,hcon⟩:=normalize_mod p hun r d hr hn
   have hl:=linear_congr hcon (linear_scale v hrl)
   exact hmin j hjd ⟨g',hgj,hl⟩
 refine ⟨q,hq,?_⟩
 intro i
 rw [he]
 have heq:padd (prodCoeff g q) r i-prodCoeff g q i=r i:=by simp [padd];omega
 rw [heq]
 exact hrz i

/-- Monic A gives nonempty ideal; gcd constructed from a minimum degree
monic element.  No choice of Euclidean gcd assumed. -/
theorem gcd_monic (p:Int)(hun:ScalarUnits p)(A B:Poly)(d N:Nat)
 (hA:MonicDegree d A)(hB:TailZero N B):
 ∃ g j q r,MonicDegree j g ∧ LinearCombination p A B g ∧
 TailZero (d+1) q ∧ TailZero N r ∧ Cong p A (prodCoeff g q) ∧ Cong p B (prodCoeff g r):=by
 let P:=fun j=>∃ g,MonicDegree j g ∧ LinearCombination p A B g
 obtain ⟨j,⟨g,hg,hlin⟩,hmin⟩:=leastNat P d ⟨A,hA,linear_A p A B⟩
 obtain ⟨q,hq,hqa⟩:=minimal_divides p hun A B g A j (d+1) hg hlin hmin (monic_tail hA) (linear_A p A B)
 obtain ⟨r,hr,hrb⟩:=minimal_divides p hun A B g B j N hg hlin hmin hB (linear_B p A B)
 exact ⟨g,j,q,r,hg,hlin,hq,hr,hqa,hrb⟩

theorem irreducible_dichotomy (p:Int)(hp:1<p)(hun:ScalarUnits p)(A B:Poly)(d N:Nat)
 (hA:MonicDegree d A)(hirr:IrreducibleMod p A d)(hB:TailZero N B):
 BezoutMod p A B ∨ ∃ q,TailZero N q ∧ Cong p B (prodCoeff A q):=by
 obtain ⟨g,j,q,r,hg,hlin,hq,hr,hga,hgb⟩:=gcd_monic p hun A B d N hA hB
 obtain ⟨u,k,hu,he,hau⟩:=monic_quotient p hp A g q d j (d+1) hA hg hq hga
 by_cases hj:j=0
 · subst j
   have heq:=mono_zero_one hg
   rw [heq] at hlin
   obtain ⟨L,K,n,m,hL,hK,hL'⟩:=hlin
   exact .inl ⟨L,K,n,m,hL,hK,cong_symm hL'⟩
 · have hk:k=0:=by
     apply Classical.byContradiction;intro hk
     exact hirr g u j k (by omega) (by omega) he hg hu (cong_symm hau)
   subst k
   rw [mono_zero_one hu,prod_one_right] at hau
   have hr' :=prod_congr (cong_symm hau) (cong_refl p r)
   exact .inr ⟨r,hr,cong_trans hgb hr'⟩

#print axioms minimal_divides
#print axioms gcd_monic
#print axioms irreducible_dichotomy
end Poly689
