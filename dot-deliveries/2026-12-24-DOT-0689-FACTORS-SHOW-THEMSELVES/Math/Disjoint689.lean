import FieldLift689
namespace Poly689
open Poly685

theorem tailzero_add {a b:Poly}{N M:Nat}(ha:TailZero N a)(hb:TailZero M b):TailZero (N+M) (padd a b):=by
 intro i hi;simp [padd,ha i (by omega),hb i (by omega)]
theorem zero_finite:TailZero 0 zeroPoly:=fun _ _=>rfl
theorem one_finite:TailZero 1 onePoly:=monic_tail one_monic

theorem bezout_symm {p:Int}{A B:Poly}(h:BezoutMod p A B):BezoutMod p B A:=by
 obtain ⟨L,K,n,m,hL,hK,h⟩:=h
 exact ⟨K,L,m,n,hK,hL,by rwa [add_comm]⟩
theorem bezout_one (p:Int)(A:Poly):BezoutMod p A onePoly:=by
 refine ⟨zeroPoly,onePoly,0,1,zero_finite,one_finite,?_⟩
 rw [prod_zero_left,prod_one_left,add_comm,add_zero]
 exact cong_refl _ _
theorem prod_four (a b c d:Poly):
 prodCoeff (prodCoeff a b) (prodCoeff c d)=prodCoeff (prodCoeff a c) (prodCoeff b d):=by
 rw [prod_assoc,prod_swap b c d,←prod_assoc a c _]
theorem prod_three_swap (a b c:Poly):prodCoeff (prodCoeff a b) c=prodCoeff (prodCoeff a c) b:=by
 rw [prod_assoc,prod_comm b c,←prod_assoc]

theorem bezout_mul_right (p:Int)(A B C:Poly)(dA dB dC:Nat)
 (hA:MonicDegree dA A)(hB:MonicDegree dB B)(hC:MonicDegree dC C)
 (h1:BezoutMod p A B)(h2:BezoutMod p A C):BezoutMod p A (prodCoeff B C):=by
 obtain ⟨L,K,nL,nK,hL,hK,hb1⟩:=h1
 obtain ⟨S,T,nS,nT,hS,hT,hb2⟩:=h2
 let N:=padd (padd (prodCoeff (prodCoeff L S) A) (prodCoeff (prodCoeff L T) C)) (prodCoeff (prodCoeff K S) B)
 let M:=prodCoeff K T
 have hn:=tailzero_add
  (tailzero_add (tailzero_prod (tailzero_prod hL hS) (monic_tail hA))
    (tailzero_prod (tailzero_prod hL hT) (monic_tail hC)))
  (tailzero_prod (tailzero_prod hK hS) (monic_tail hB))
 have hm:=tailzero_prod hK hT
 refine ⟨N,M,_,_,hn,hm,?_⟩
 have hh:=prod_congr hb1 hb2
 rw [prod_one_left] at hh
 have he:prodCoeff (padd (prodCoeff L A) (prodCoeff K B)) (padd (prodCoeff S A) (prodCoeff T C))=
   padd (prodCoeff N A) (prodCoeff M (prodCoeff B C)):=by
   rw [prod_add_left,prod_add_right,prod_add_right]
   dsimp [N,M]
   rw [prod_four L A S A,prod_four L A T C,prod_four K B S A,prod_four K B T C,
     prod_add_left,prod_add_left,prod_assoc (prodCoeff L S) A A,
     prod_assoc (prodCoeff L T) C A,prod_comm C A]
   -- remaining parentheses and commutation
   rw [prod_assoc (prodCoeff K S) B A]
   funext i
   simp only [padd]
   omega
 rw [←he]
 exact hh

theorem bezout_product_right {α:Type}(p:Int)(A:Poly)(dA:Nat)(hA:MonicDegree dA A)
 (fac:α→Poly)(degree:α→Nat)(xs:List α)
 (hm:∀ x∈xs,MonicDegree (degree x) (fac x))
 (hb:∀ x∈xs,BezoutMod p A (fac x)):
 BezoutMod p A (product fac xs):=by
 induction xs with
 | nil=>exact bezout_one p A
 | cons x xs ih=>
   exact bezout_mul_right p A (fac x) (product fac xs) dA (degree x) ((xs.map degree).sum) hA
     (hm x (by simp)) (product_monic fac degree xs (fun y hy=>hm y (by simp [hy])))
     (hb x (by simp)) (ih (fun y hy=>hm y (by simp [hy])) (fun y hy=>hb y (by simp [hy])))

theorem disjoint_bezout {α:Type}(p:Int)(fac:α→Poly)(degree:α→Nat)
 {xs ys zs:List α}(hs:SplitChoice xs ys zs)
 (hm:∀ x∈xs,MonicDegree (degree x) (fac x))
 (hpair:xs.Pairwise (fun x y=>BezoutMod p (fac x) (fac y))):
 BezoutMod p (product fac ys) (product fac zs):=by
 induction hs with
 | nil=>exact bezout_one p onePoly
 | @leftC xs ys zs x hs ih=>
   have hm':∀ z∈xs,MonicDegree (degree z) (fac z):=fun z hz=>hm z (by simp [hz])
   have hpair':=List.pairwise_cons.mp hpair
   have hz:=bezout_product_right p (fac x) (degree x) (hm x (by simp)) fac degree zs
     (fun z hz=>hm' z (split_right_mem hs z hz))
     (fun z hz=>hpair'.1 z (split_right_mem hs z hz))
   have hys:=product_monic fac degree ys (fun y hy=>hm' y (split_left_mem hs y hy))
   have hzs:=product_monic fac degree zs (fun z hz=>hm' z (split_right_mem hs z hz))
   exact bezout_symm (bezout_mul_right p (product fac zs) (fac x) (product fac ys)
     ((zs.map degree).sum) (degree x) ((ys.map degree).sum)
      hzs (hm x (by simp)) hys (bezout_symm hz) (bezout_symm (ih hm' hpair'.2)))
 | @rightC xs ys zs x hs ih=>
   have hm':∀ z∈xs,MonicDegree (degree z) (fac z):=fun z hz=>hm z (by simp [hz])
   have hpair':=List.pairwise_cons.mp hpair
   have hy:=bezout_product_right p (fac x) (degree x) (hm x (by simp)) fac degree ys
     (fun y hy=>hm' y (split_left_mem hs y hy))
     (fun y hy=>hpair'.1 y (split_left_mem hs y hy))
   have hys:=product_monic fac degree ys (fun y hy=>hm' y (split_left_mem hs y hy))
   have hzs:=product_monic fac degree zs (fun z hz=>hm' z (split_right_mem hs z hz))
   exact bezout_mul_right p (product fac ys) (fac x) (product fac zs)
     ((ys.map degree).sum) (degree x) ((zs.map degree).sum)
      hys (hm x (by simp)) hzs (bezout_symm hy) (ih hm' hpair'.2)

theorem grouping_lift_pairwise {α:Type}(p:Int)(aExp:Nat)(hp:1<p)(ha:0<aExp)(fac:α→Poly)(degree:α→Nat)(xs:List α)
 (hm:∀ x∈xs,MonicDegree (degree x) (fac x))
 (hprime:∀ x∈xs,PrimeMonic p (fac x) (degree x))
 (hpair:xs.Pairwise (fun x y=>BezoutMod p (fac x) (fac y)))
 (q r:Poly)(dq dr:Nat)(hq:MonicDegree dq q)(hr:MonicDegree dr r)
 (hprod:Cong (p^aExp) (prodCoeff q r) (product fac xs)):
 ∃ ys zs,SplitChoice xs ys zs ∧ (ys.map degree).sum=dq ∧ (zs.map degree).sum=dr ∧
 Cong (p^aExp) q (product fac ys) ∧ Cong (p^aExp) r (product fac zs):=
 grouping_lift p aExp hp ha fac degree xs hm hprime
 (fun ys zs hs=>disjoint_bezout p fac degree hs hm hpair) q r dq dr hq hr hprod

#print axioms bezout_mul_right
#print axioms disjoint_bezout
#print axioms grouping_lift_pairwise
end Poly689
