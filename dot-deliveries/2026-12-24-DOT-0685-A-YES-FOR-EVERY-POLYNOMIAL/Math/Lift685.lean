import Lean
namespace Poly685

abbrev Poly := Nat→Int
def coeffs (xs:List Int):Poly:=fun i=>xs[i]?.getD 0
def prodCoeff (a b:Poly)(n:Nat):Int :=
 ((List.range (n+1)).map (fun i=>a i*b (n-i))).sum
def Cong (m:Int)(a b:Poly):Prop:=∀ i,m∣a i-b i
def TailZero (k:Nat)(a:Poly):Prop:=∀ i,k≤i→a i=0
def AddScaled (k:Int)(a u:Poly):Poly:=fun i=>a i+k*u i

theorem sum_map_add (xs:List Nat)(f g:Nat→Int):
 (xs.map (fun i=>f i+g i)).sum=(xs.map f).sum+(xs.map g).sum:=by
 induction xs with
 | nil=>rfl
 | cons x xs ih=>simp [ih];omega

theorem sum_map_scale (xs:List Nat)(k:Int)(f:Nat→Int):
 (xs.map (fun i=>k*f i)).sum=k*(xs.map f).sum:=by
 induction xs with
 | nil=>simp
 | cons x xs ih=>simp [ih,Int.mul_add]

theorem product_expand (K:Int)(A B U V:Poly)(n:Nat):
 prodCoeff (AddScaled K A U) (AddScaled K B V) n =
 prodCoeff A B n + K*(prodCoeff A V n+prodCoeff U B n)+K*K*prodCoeff U V n:=by
 have h (i:Nat):AddScaled K A U i * AddScaled K B V (n-i) =
   A i*B (n-i)+(K*(A i*V (n-i))+K*(U i*B (n-i)))+K*K*(U i*V (n-i)):=by
   simp [AddScaled];grind
 unfold prodCoeff
 simp only [h,sum_map_add,sum_map_scale,Int.mul_add]

theorem congr_scaled (m:Int)(a A:Poly)(h:Cong m a A):
 ∃ u:Poly,a=AddScaled m A u:=by
 classical
 let u : Poly := fun i=>Classical.choose (h i)
 refine ⟨u,funext fun i=>?_⟩
 have hi:=Classical.choose_spec (h i)
 unfold AddScaled u
 omega

theorem congr_scaled_tail (m:Int)(hm:m≠0)(a A:Poly)(k:Nat)(h:Cong m a A)
 (ht:∀ i,k≤i→a i=A i):
 ∃ u:Poly,a=AddScaled m A u ∧ TailZero k u:=by
 obtain ⟨u,hu⟩:=congr_scaled m a A h
 refine ⟨u,hu,?_⟩
 intro i hi
 have he:=congrFun hu i
 rw [ht i hi] at he
 have hz:m*u i=0:=by simp [AddScaled] at he;omega
 exact (Int.mul_eq_zero.mp hz).resolve_left hm

theorem int_cancel_mul_dvd {m p z:Int}(hm:m≠0)(h:m*p∣m*z):p∣z:=by
 obtain ⟨w,hw⟩:=h
 refine ⟨w,?_⟩
 have he:m*z=m*(p*w):=by simpa [Int.mul_assoc] using hw
 exact (Int.eq_of_mul_eq_mul_left hm he)

def Cancellation (p:Int)(A B:Poly)(ka kb:Nat):Prop:=
 ∀ U V, TailZero ka U → TailZero kb V →
 (∀ i,p∣prodCoeff A V i+prodCoeff U B i) →
 (∀ i,p∣U i) ∧ (∀ i,p∣V i)

theorem step (p:Int)(j ka kb:Nat)(hp:0<p)(hj:0<j)(A B a b:Poly)
 (hA:Cong (p^j) a A)(hB:Cong (p^j) b B)
 (hAt:∀ i,ka≤i→a i=A i)(hBt:∀ i,kb≤i→b i=B i)
 (hprod:∀ i,p^(j+1)∣prodCoeff a b i-prodCoeff A B i)
 (hcancel:Cancellation p A B ka kb):
 Cong (p^(j+1)) a A ∧ Cong (p^(j+1)) b B:=by
 have hpow:0<p^j:=Int.pow_pos hp
 obtain ⟨U,hu,htU⟩:=congr_scaled_tail (p^j) (by omega) a A ka hA hAt
 obtain ⟨V,hv,htV⟩:=congr_scaled_tail (p^j) (by omega) b B kb hB hBt
 have hpj:p∣p^j:=by
   obtain ⟨k,rfl⟩:=Nat.exists_eq_succ_of_ne_zero (by omega:j≠0)
   exact ⟨p^k,by rw [Int.pow_succ,Int.mul_comm]⟩
 have hh (i:Nat): p∣prodCoeff A V i+prodCoeff U B i:=by
   have hpi:=hprod i
   rw [hu,hv,product_expand,Int.pow_succ] at hpi
   have hei:(prodCoeff A B i+p^j*(prodCoeff A V i+prodCoeff U B i)+p^j*p^j*prodCoeff U V i-prodCoeff A B i)=
      p^j*((prodCoeff A V i+prodCoeff U B i)+p^j*prodCoeff U V i):=by grind
   rw [hei] at hpi
   have hmid:=int_cancel_mul_dvd (by omega : p^j≠0) hpi
   have hlast:p∣p^j*prodCoeff U V i:=by
     obtain ⟨t,ht⟩:=hpj
     exact ⟨t*prodCoeff U V i,by rw [ht,Int.mul_assoc]⟩
   have hd:=Int.dvd_sub hmid hlast
   have he:prodCoeff A V i+prodCoeff U B i+p^j*prodCoeff U V i-p^j*prodCoeff U V i=prodCoeff A V i+prodCoeff U B i:=by omega
   exact he ▸ hd
 obtain ⟨hU,hV⟩:=hcancel U V htU htV hh
 constructor
 · intro i
   obtain ⟨v,hv'⟩:=hU i
   refine ⟨v,?_⟩
   rw [hu,Int.pow_succ]
   simp [AddScaled,hv'];grind
 · intro i
   obtain ⟨v,hu'⟩:=hV i
   refine ⟨v,?_⟩
   rw [hv,Int.pow_succ]
   simp [AddScaled,hu'];grind

theorem power_dvd (p:Int)(j a:Nat)(h:j≤a):p^j∣p^a:=by
 obtain ⟨k,hk⟩:=Nat.exists_eq_add_of_le h
 rw [hk,Int.pow_add]
 exact ⟨p^k,rfl⟩

theorem uniqueness (p:Int)(aExp ka kb:Nat)(hp:0<p)(hExp:0<aExp)(A B a b:Poly)
 (hA:Cong p a A)(hB:Cong p b B)
 (hAt:∀ i,ka≤i→a i=A i)(hBt:∀ i,kb≤i→b i=B i)
 (hprod:∀ i,p^aExp∣prodCoeff a b i-prodCoeff A B i)
 (hcancel:Cancellation p A B ka kb):
 Cong (p^aExp) a A ∧ Cong (p^aExp) b B:=by
 induction aExp with
 | zero=>omega
 | succ j ih=>
   by_cases hj:j=0
   · subst j;simpa [Int.pow_succ] using And.intro hA hB
   · have hprodj (i:Nat):p^j∣prodCoeff a b i-prodCoeff A B i:=
       Int.dvd_trans (power_dvd p j (j+1) (by omega)) (hprod i)
     obtain ⟨ha,hb⟩:=ih (by omega) hprodj
     exact step p j ka kb hp (by omega) A B a b ha hb hAt hBt hprod hcancel

#print axioms product_expand
#print axioms congr_scaled_tail
#print axioms step
#print axioms uniqueness
end Poly685
