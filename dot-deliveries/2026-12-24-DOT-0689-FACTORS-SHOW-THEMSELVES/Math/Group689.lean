import Degree689
namespace Poly689
open Poly685

def onePoly : Poly := fun i=>if i=0 then 1 else 0
def product {α:Type}(f:α→Poly):List α→Poly
 | []=>onePoly
 | x::xs=>prodCoeff (f x) (product f xs)

theorem one_monic:MonicDegree 0 onePoly:=by
 refine ⟨by simp [onePoly],fun i hi=>by simp [onePoly,show i≠0 by omega]⟩
theorem mono_zero_one {q:Poly}(hq:MonicDegree 0 q):q=onePoly:=by
 funext i
 by_cases h:i=0
 · subst i;simpa [onePoly] using hq.1
 · simpa [onePoly,h] using hq.2 i (by omega)

theorem prod_congr {p:Int}{a b A B:Poly}(ha:Cong p a A)(hb:Cong p b B):
 Cong p (prodCoeff a b) (prodCoeff A B):=by
 intro n
 let xs:=List.range (n+1)
 let f:=fun i=>a i*b (n-i)
 let g:=fun i=>A i*B (n-i)
 have h:∀ i∈xs,p∣f i-g i:=by
   intro i hi
   obtain ⟨x,hx⟩:=ha i
   obtain ⟨y,hy⟩:=hb (n-i)
   refine ⟨x*b (n-i)+A i*y,?_⟩
   have ha':a i=A i+p*x:=by omega
   have hb':b (n-i)=B (n-i)+p*y:=by omega
   simp [f,g];grind
 have hd:=sum_dvd_of_all p xs (fun i=>f i-g i) h
 have he:(xs.map (fun i=>f i-g i)).sum=(xs.map f).sum-(xs.map g).sum:=by
   induction xs with
   | nil=>simp
   | cons a xs ih=>simp [ih];omega
 rw [he] at hd
 exact hd

theorem product_monic {α:Type}(f:α→Poly)(degree:α→Nat)(xs:List α)
 (h:∀ x∈xs,MonicDegree (degree x) (f x)):
 MonicDegree ((xs.map degree).sum) (product f xs):=by
 induction xs with
 | nil=>exact one_monic
 | cons x xs ih=>
   exact prod_monic (h x (by simp)) (ih (fun y hy=>h y (by simp [hy])))

inductive SplitChoice {α:Type}:List α→List α→List α→Prop
 | nil : SplitChoice [] [] []
 | leftC : SplitChoice xs ys zs→SplitChoice (x::xs) (x::ys) zs
 | rightC : SplitChoice xs ys zs→SplitChoice (x::xs) ys (x::zs)

/-- Named one-irreducible field lemma still needed: a monic
irreducible divides one factor of a product, admits monic quotient,
and cancellation leaves the equality with the remaining product. -/
def Peel (p:Int)(g:Poly)(dg:Nat):Prop:=
 ∀ q r rest:Poly,∀ dq dr de:Nat,
 MonicDegree dq q → MonicDegree dr r → MonicDegree de rest →
 Cong p (prodCoeff q r) (prodCoeff g rest) →
 (∃ q' k,MonicDegree k q' ∧ dg+k=dq ∧ Cong p q (prodCoeff g q') ∧ Cong p (prodCoeff q' r) rest)
 ∨ (∃ r' k,MonicDegree k r' ∧ dg+k=dr ∧ Cong p r (prodCoeff g r') ∧ Cong p (prodCoeff q r') rest)

theorem grouping {α:Type}(p:Int)(hp:1<p)(fac:α→Poly)(degree:α→Nat)(xs:List α)
 (hm:∀ x∈xs,MonicDegree (degree x) (fac x))(hpeel:∀ x∈xs,Peel p (fac x) (degree x))
 (q r:Poly)(dq dr:Nat)(hq:MonicDegree dq q)(hr:MonicDegree dr r)
 (hprod:Cong p (prodCoeff q r) (product fac xs)):
 ∃ ys zs,SplitChoice xs ys zs ∧ (ys.map degree).sum=dq ∧ (zs.map degree).sum=dr ∧
  Cong p q (product fac ys) ∧ Cong p r (product fac zs):=by
 induction xs generalizing q r dq dr with
 | nil=>
   have hdeg:=monic_degree_unique hp (prod_monic hq hr) one_monic hprod
   have hdq:dq=0:=by omega
   have hdr:dr=0:=by omega
   subst dq;subst dr
   rw [mono_zero_one hq,mono_zero_one hr]
   exact ⟨[],[],.nil,rfl,rfl,cong_refl _ _,cong_refl _ _⟩
 | cons x xs ih=>
   have hrest:=product_monic fac degree xs (fun y hy=>hm y (by simp [hy]))
   have h:=hpeel x (by simp) q r (product fac xs) dq dr ((xs.map degree).sum) hq hr hrest hprod
   have hp':∀ y∈xs,Peel p (fac y) (degree y):=fun y hy=>hpeel y (by simp [hy])
   have hm':∀ y∈xs,MonicDegree (degree y) (fac y):=fun y hy=>hm y (by simp [hy])
   rcases h with ⟨q',k,hk,he,hq',hr'⟩|⟨r',k,hk,he,hr',hq'⟩
   · obtain ⟨ys,zs,hs,hy,hz,hq'',hr''⟩:=ih hm' hp' q' r k dr hk hr hr'
     have hleft:=cong_trans hq' (prod_congr (cong_refl p (fac x)) hq'')
     exact ⟨x::ys,zs,.leftC hs,by simp [hy,he],hz,hleft,hr''⟩
   · obtain ⟨ys,zs,hs,hy,hz,hq'',hr''⟩:=ih hm' hp' q r' dq k hq hk hq'
     have hright:=cong_trans hr' (prod_congr (cong_refl p (fac x)) hr'')
     exact ⟨ys,x::zs,.rightC hs,hy,by simp [hz,he],hq'',hright⟩

theorem split_left_mem {α:Type}{xs ys zs:List α}(h:SplitChoice xs ys zs):∀ y∈ys,y∈xs:=by
 induction h with
 | nil=>simp
 | leftC h ih=>
   intro y hy
   rcases List.mem_cons.mp hy with rfl|hy
   · exact List.mem_cons_self
   · exact List.mem_cons_of_mem _ (ih y hy)
 | rightC h ih=>intro y hy;exact List.mem_cons_of_mem _ (ih y hy)
theorem split_right_mem {α:Type}{xs ys zs:List α}(h:SplitChoice xs ys zs):∀ z∈zs,z∈xs:=by
 induction h with
 | nil=>simp
 | leftC h ih=>intro z hz;exact List.mem_cons_of_mem _ (ih z hz)
 | rightC h ih=>
   intro z hz
   rcases List.mem_cons.mp hz with rfl|hz
   · exact List.mem_cons_self
   · exact List.mem_cons_of_mem _ (ih z hz)

/-- If leading coefficient and degrees match exactly, congruent monics
have literal equal tails as required by integer lifting. -/
theorem monic_same_tail {d:Nat}{q r:Poly}(hq:MonicDegree d q)(hr:MonicDegree d r):
 ∀ i,d≤i→q i=r i:=by
 intro i hi
 by_cases h:i=d
 · subst i;rw [hq.1,hr.1]
 · rw [hq.2 i (by omega),hr.2 i (by omega)]

/-- Positional grouping plus actual Lift685.Cancellation follows if the
field supplies (only) per-irreducible Peel and disjoint-group cross division. -/
theorem grouping_and_cancellation {α:Type}(p:Int)(hp:1<p)(fac:α→Poly)(degree:α→Nat)(xs:List α)
 (hm:∀ x∈xs,MonicDegree (degree x) (fac x))(hpeel:∀ x∈xs,Peel p (fac x) (degree x))
 (hcross:∀ ys zs,SplitChoice xs ys zs→CrossDivisibility p (product fac ys) (product fac zs))
 (q r:Poly)(dq dr:Nat)(hq:MonicDegree dq q)(hr:MonicDegree dr r)
 (hprod:Cong p (prodCoeff q r) (product fac xs)):
 ∃ ys zs,SplitChoice xs ys zs ∧ (ys.map degree).sum=dq ∧ (zs.map degree).sum=dr ∧
 Cong p q (product fac ys) ∧ Cong p r (product fac zs) ∧
 (∀ i,dq≤i→q i=product fac ys i) ∧ (∀ i,dr≤i→r i=product fac zs i) ∧
 Cancellation p (product fac ys) (product fac zs) dq dr:=by
 obtain ⟨ys,zs,hs,hy,hz,hq',hr'⟩:=grouping p hp fac degree xs hm hpeel q r dq dr hq hr hprod
 have hmem:=split_left_mem hs
 have hmem2:=split_right_mem hs
 have hys:=product_monic fac degree ys (fun x hx=>hm x (hmem x hx))
 have hzs:=product_monic fac degree zs (fun x hx=>hm x (hmem2 x hx))
 rw [hy] at hys
 rw [hz] at hzs
 exact ⟨ys,zs,hs,hy,hz,hq',hr',monic_same_tail hq hys,monic_same_tail hr hzs,
  cancellation_of_cross_division p _ _ dq dr hys hzs (hcross ys zs hs)⟩
#print axioms product_monic
#print axioms grouping
#print axioms grouping_and_cancellation
end Poly689
