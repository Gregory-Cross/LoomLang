import Lift685
namespace Poly689
open Poly685

def MonicDegree (d:Nat)(f:Poly):Prop:=f d=1 ∧ ∀ j,d<j→f j=0

theorem cong_refl (p:Int)(f:Poly):Cong p f f:=by intro i;simp
theorem cong_symm {p:Int}{f g:Poly}(h:Cong p f g):Cong p g f:=by
 intro i
 have e:g i-f i=-(f i-g i):=by omega
 rw [e,Int.dvd_neg];exact h i
theorem cong_trans {p:Int}{f g h:Poly}(hf:Cong p f g)(hg:Cong p g h):Cong p f h:=by
 intro i
 have hd:=Int.dvd_add (hf i) (hg i)
 have e:f i-g i+(g i-h i)=f i-h i:=by omega
 exact e ▸ hd
theorem cong_zero_iff (p:Int)(f:Poly):Cong p f (fun _=>0)↔∀ i,p∣f i:=by simp [Cong]

theorem sum_zero_of_all (xs:List Nat)(f:Nat→Int)(h:∀ i∈xs,f i=0):
 (xs.map f).sum=0:=by
 induction xs with
 | nil=>rfl
 | cons i xs ih=>
   have hi:=h i (by simp)
   have ht:=ih (fun j hj=>h j (by simp [hj]))
   simp [hi,ht]

theorem sum_dvd_of_all (p:Int)(xs:List Nat)(f:Nat→Int)(h:∀ i∈xs,p∣f i):
 p∣(xs.map f).sum:=by
 induction xs with
 | nil=>simp
 | cons i xs ih=>
   exact Int.dvd_add (h i (by simp)) (ih (fun j hj=>h j (by simp [hj])))

theorem sum_single (xs:List Nat)(f:Nat→Int)(k:Nat)(hn:xs.Nodup)(hk:k∈xs)
 (hz:∀ i∈xs,i≠k→f i=0):(xs.map f).sum=f k:=by
 induction xs with
 | nil=>simp at hk
 | cons i xs ih=>
   have hn':=List.nodup_cons.mp hn
   by_cases he:i=k
   · subst i
     have hz':∀ j∈xs,f j=0:=fun j hj=>hz j (by simp [hj]) (fun e=>hn'.1 (e ▸ hj))
     simp [sum_zero_of_all xs f hz']
   · have hk':k∈xs:=(List.mem_cons.mp hk).resolve_left (Ne.symm he)
     have h:=ih hn'.2 hk' (fun i hi hne=>hz i (by simp [hi]) hne)
     simp [hz i (by simp) he,h]

theorem prod_tail {a b:Poly}{d e:Nat}(ha:MonicDegree d a)(hb:MonicDegree e b)
 {n:Nat}(hn:d+e<n):prodCoeff a b n=0:=by
 apply sum_zero_of_all
 intro i hi
 have hni:=List.mem_range.mp hi
 by_cases h:d<i
 · rw [ha.2 i h,Int.zero_mul]
 · rw [hb.2 (n-i) (by omega),Int.mul_zero]

theorem prod_lead {a b:Poly}{d e:Nat}(ha:MonicDegree d a)(hb:MonicDegree e b):
 prodCoeff a b (d+e)=1:=by
 unfold prodCoeff
 rw [sum_single _ _ d List.nodup_range (List.mem_range.mpr (by omega))]
 · simp [ha.1,hb.1]
 · intro i hi hne
   have hni:=List.mem_range.mp hi
   by_cases h:d<i
   · rw [ha.2 i h,Int.zero_mul]
   · rw [hb.2 (d+e-i) (by omega),Int.mul_zero]

theorem prod_monic {a b:Poly}{d e:Nat}(ha:MonicDegree d a)(hb:MonicDegree e b):
 MonicDegree (d+e) (prodCoeff a b):=⟨prod_lead ha hb,fun _ hn=>prod_tail ha hb hn⟩

theorem monic_degree_unique {p:Int}{a b:Poly}{d e:Nat}(hp:1<p)(ha:MonicDegree d a)(hb:MonicDegree e b)
 (h:Cong p a b):d=e:=by
 apply Classical.byContradiction;intro hn
 have hd: p∣(1:Int):=by
   rcases Nat.lt_or_gt_of_ne hn with hlt|hgt
   · have he:=cong_symm h e
     simpa [hb.1,ha.2 e hlt] using he
   · simpa [ha.1,hb.2 d hgt] using h d
 have hz:=Int.eq_zero_of_dvd_of_natAbs_lt_natAbs hd (by omega)
 omega

/-- Highest coefficient not divisible by p of a finite support polynomial. -/
theorem highest_of_nonzero (p:Int)(q:Poly)(N:Nat)(hfinite:TailZero N q)
 (hn:∃ i,¬p∣q i):∃ j, j<N ∧ ¬p∣q j ∧ ∀ i,j<i→p∣q i:=by
 induction N generalizing q with
 | zero=>
   obtain ⟨i,hi⟩:=hn
   exact False.elim (hi (by rw [hfinite i (by omega)];simp))
 | succ N ih=>
   by_cases hn' : p∣q N
   · let q' : Poly := fun i=>if i=N then 0 else q i
     have hfin:TailZero N q':=by
       intro i hi
       by_cases he:i=N
       · simp [q',he]
       · simp [q',he,hfinite i (by omega)]
     have hnon:∃ i,¬p∣q' i:=by
       obtain ⟨i,hi⟩:=hn
       refine ⟨i,?_⟩
       have hne:i≠N:=fun e=>hi (e ▸ hn')
       simpa [q',hne] using hi
     -- use strong rather than structural induction on the actual q
     obtain ⟨j,hj,hnd,hmax⟩:=ih q' hfin hnon
     refine ⟨j,by omega,?_,?_⟩
     · simpa [q',show j≠N by omega] using hnd
     · intro i hi
       by_cases he:i=N
       · simpa [he] using hn'
       · simpa [q',he] using hmax i hi
   · exact ⟨N,by omega,hn',fun i hi=>by rw [hfinite i (by omega)];simp⟩

/-- All monic factors have leading coefficient one, so multiplying by
one cannot lower the highest nonzero modular coefficient of a finite quotient. -/
theorem prod_mod_lead (p:Int)(a q:Poly)(d j:Nat)(ha:MonicDegree d a)
 (hq:∀ i,j<i→p∣q i):
 p∣prodCoeff a q (d+j)-q j:=by
 let xs:List Nat:=List.range (d+j+1)
 let f:Nat→Int:=fun i=>a i*q (d+j-i)
 let g:Nat→Int:=fun i=>if i=d then q j else 0
 have hg:(xs.map g).sum=q j:=by
   rw [sum_single _ _ d (by exact List.nodup_range) (by apply List.mem_range.mpr;omega)]
   · simp [g]
   · intro i hi hne;simp [g,hne]
 have hterm:∀ i∈xs,p∣f i-g i:=by
   intro i hi
   by_cases he:i=d
   · subst i;simp [f,g,ha.1]
   · have hni:=List.mem_range.mp (show i∈List.range (d+j+1) from hi)
     by_cases h:d<i
     · simp [f,g,he,ha.2 i h]
     · have hd:=hq (d+j-i) (by omega)
       obtain ⟨v,hv⟩:=hd
       refine ⟨a i*v,?_⟩
       simp [f,g,he,hv];grind
 have hsum:=sum_dvd_of_all p xs (fun i=>f i-g i) hterm
 have heq:(xs.map (fun i=>f i-g i)).sum=(xs.map f).sum-(xs.map g).sum:=by
   induction xs with
   | nil=>simp
   | cons h t ih=>simp [ih];omega
 rw [heq,hg] at hsum
 exact hsum

theorem low_multiple_zero (p:Int)(a u q:Poly)(d N:Nat)
 (ha:MonicDegree d a)(hu:TailZero d u)(hfin:TailZero N q)(hc:Cong p u (prodCoeff a q)):
 ∀ i,p∣u i:=by
 by_cases hn:∃ i,¬p∣q i
 · obtain ⟨j,hj,hnd,hmax⟩:=highest_of_nonzero p q N hfin hn
   have hd:=prod_mod_lead p a q d j ha hmax
   have hu0:=hu (d+j) (by omega)
   have hcon:=hc (d+j)
   rw [hu0,Int.zero_sub,Int.dvd_neg] at hcon
   have hsub:=Int.dvd_sub hcon hd
   have he:prodCoeff a q (d+j)-(prodCoeff a q (d+j)-q j)=q j:=by omega
   exact False.elim (hnd (he ▸ hsub))
 · have hn':∀ i,p∣q i:=by intro i;exact Classical.byContradiction (fun h=>hn ⟨i,h⟩)
   intro i
   have hh:p∣prodCoeff a q i:=by
     apply sum_dvd_of_all
     intro j hj
     obtain ⟨v,hv⟩:=hn' (i-j)
     exact ⟨a j*v,by rw [hv];grind⟩
   have hsub:=Int.dvd_add (hc i) hh
   have he:u i-prodCoeff a q i+prodCoeff a q i=u i:=by omega
   exact he ▸ hsub

def CrossDivisibility (p:Int)(A B:Poly):Prop :=
 ∀ U V, (∀ i,p∣prodCoeff A V i+prodCoeff U B i)→
   (∃ q N,TailZero N q ∧ Cong p U (prodCoeff A q)) ∧
   (∃ q N,TailZero N q ∧ Cong p V (prodCoeff B q))

theorem cancellation_of_cross_division (p:Int)(A B:Poly)(ka kb:Nat)
 (ha:MonicDegree ka A)(hb:MonicDegree kb B)(hc:CrossDivisibility p A B):
 Cancellation p A B ka kb:=by
 intro U V hu hv hprod
 obtain ⟨⟨q,N,hq,hu'⟩,⟨r,M,hr,hv'⟩⟩:=hc U V hprod
 exact ⟨low_multiple_zero p A U q ka N ha hu hq hu',low_multiple_zero p B V r kb M hb hv hr hv'⟩

#print axioms prod_monic
#print axioms monic_degree_unique
#print axioms low_multiple_zero
#print axioms cancellation_of_cross_division
end Poly689
