import RootCount680
namespace Poly685.Height
open LoomE3.ShelfPrime.Roots680

def Bounded (V:Int)(xs:List Int):Prop := ∀ x∈xs,-V≤x ∧ x≤V
def Within (V z:Int):Prop := -V≤z ∧ z≤V

theorem eval_at_step (a c b:Int)(bs:List Int):
 eval a (c::b::bs)=eval a ((c*a+b)::bs):=by
 simp only [eval,List.length_cons,Int.pow_succ]
 grind

theorem coefficient_recover (a c:Int)(cs:List Int)(V Q:Int)
 (ha:0≤a)(hV:0≤V)(hQ:0≤Q)(hq:Bounded Q (syn a c cs))
 (hr:Within V (eval a (c::cs))):
 Bounded ((a+1)*Q+V) (c::cs):=by
 induction cs generalizing c with
 | nil=>
   have hh:Within V c:=by simpa [Within,eval] using hr
   have hK:V≤(a+1)*Q+V:=by have hh:=Int.mul_nonneg (show 0≤a+1 by omega) hQ;omega
   intro x hx
   simp at hx
   subst x
   exact ⟨by unfold Within at hh;omega,by unfold Within at hh;omega⟩
 | cons b bs ih=>
   have hc:Within Q c:=hq c (by simp [syn])
   have hq':Bounded Q (syn a (c*a+b) bs):=fun x hx=>hq x (by simp [syn,hx])
   have hr':Within V (eval a ((c*a+b)::bs)):=by rwa [eval_at_step] at hr
   have hnext:Within (Q+V) (c*a+b):=by
     cases bs with
     | nil=>
       have hh:Within V (c*a+b):=by simpa [Within,eval] using hr'
       unfold Within at *
       omega
     | cons d ds=>
       have hh:Within Q (c*a+b):=hq' _ (by simp [syn])
       unfold Within at *
       omega
   have htail:=ih (c*a+b) hq' hr'
   have hca0:-(a*Q)≤c*a:=by
     have h:=Int.mul_le_mul_of_nonneg_right hc.1 ha
     simpa [Int.neg_mul,Int.mul_comm Q a] using h
   have hca1:c*a≤a*Q:=by
     have h:=Int.mul_le_mul_of_nonneg_right hc.2 ha
     simpa [Int.mul_comm Q a] using h
   intro x hx
   simp only [List.mem_cons] at hx
   rcases hx with rfl|rfl|hx
   · unfold Within at hc
     rw [Int.add_mul,Int.one_mul]
     have h:=Int.mul_nonneg ha hQ
     omega
   · unfold Within at hnext
     rw [Int.add_mul,Int.one_mul]
     omega
   · exact htail x (by simp [hx])

/-- Nonnegative starting evaluation point, d+1 successive points; bound
is computed by recursive divided differences and coefficient recovery. -/
def height (a V:Int):Nat→Int
 | 0 => V
 | d+1 => (a+1)*height (a+1) (2*V) d+V

theorem height_nonneg (a V:Int)(d:Nat)(ha:0≤a)(hV:0≤V):0≤height a V d:=by
 induction d generalizing a V with
 | zero=>exact hV
 | succ d ih=>
   have h:=ih (a+1) (2*V) (by omega) (by omega)
   simp [height]
   exact Int.add_nonneg (Int.mul_nonneg (by omega) h) hV

theorem values_bound (a c V:Int)(cs:List Int)(ha:0≤a)(hV:0≤V)
 (hv:∀ i:Nat,i≤cs.length→Within V (eval (a+i) (c::cs))):
 Bounded (height a V cs.length) (c::cs):=by
 cases cs with
 | nil=>
   have h:=hv 0 (by simp)
   simpa [Within,Bounded,height,eval] using h
 | cons b bs=>
   have href:Within V (eval a (c::b::bs)):=by simpa using hv 0 (by simp)
   have hvals (i:Nat)(hi:i≤(syn a (c*a+b) bs).length):
       Within (2*V) (eval (a+1+i) (c::syn a (c*a+b) bs)):=by
     have hidx:i+1≤(b::bs).length:=by simp only [List.length_cons,syn_length] at *;omega
     have hval:=hv (i+1) hidx
     have hx:a+1+(i:Int)=a+((i+1:Nat):Int):=by omega
     rw [←hx] at hval
     have hdiv:=division a (a+1+i) c (b::bs)
     simp only [syn] at hdiv
     have hx':0<(a+1+(i:Int))-a:=by omega
     have hl:0≤(a+1+(i:Int))-a-1:=by omega
     unfold Within at hval href ⊢
     let q:=eval (a+1+i) (c::syn a (c*a+b) bs)
     change -(2*V)≤q ∧ q≤2*V
     change eval (a+1+i) (c::b::bs) = ((a+1+(i:Int))-a)*q+eval a (c::b::bs) at hdiv
     by_cases hq:0≤q
     · have hm:=Int.mul_nonneg hl hq
       have he:((a+1+(i:Int))-a-1)*q=((a+1+(i:Int))-a)*q-q:=by grind
       rw [he] at hm
       omega
     · have hm:=Int.mul_nonneg hl (show 0≤-q by omega)
       have he:((a+1+(i:Int))-a-1)*(-q)=q-((a+1+(i:Int))-a)*q:=by grind
       rw [he] at hm
       omega
   have hQ:=values_bound (a+1) c (2*V) (syn a (c*a+b) bs) (by omega) (by omega) hvals
   rw [syn_length] at hQ
   have hQ0:=height_nonneg (a+1) (2*V) bs.length (by omega) (by omega)
   simpa [height] using coefficient_recover a c (b::bs) V (height (a+1) (2*V) bs.length) ha hV hQ0 hQ href
termination_by cs.length
decreasing_by simp_all [syn_length]

theorem factor_value_bound (f g h V:Int)(_hV:0≤V)(hf:Within V f)(hf0:f≠0)(hprod:f=g*h):
 Within V g:=by
 have hg0:g≠0:=fun e=>hf0 (by simp [hprod,e])
 have hh0:h≠0:=fun e=>hf0 (by simp [hprod,e])
 have hhpos:1≤h.natAbs:=by omega
 have habs:f.natAbs=g.natAbs*h.natAbs:=by rw [hprod,Int.natAbs_mul]
 have hle:=Nat.mul_le_mul_left g.natAbs hhpos
 unfold Within at *
 simp only [Nat.mul_one] at hle
 omega

theorem conditional_factor_height (a c V:Int)(cs:List Int)(f h:Int→Int)
 (ha:0≤a)(hV:0≤V)
 (hf:∀ i:Nat,i≤cs.length→Within V (f (a+i)))
 (hf0:∀ i:Nat,i≤cs.length→f (a+i)≠0)
 (hprod:∀ i:Nat,i≤cs.length→f (a+i)=eval (a+i) (c::cs)*h (a+i)):
 Bounded (height a V cs.length) (c::cs):=by
 apply values_bound a c V cs ha hV
 intro i hi
 exact factor_value_bound _ _ _ _ hV (hf i hi) (hf0 i hi) (hprod i hi)

#print axioms coefficient_recover
#print axioms values_bound
#print axioms conditional_factor_height
end Poly685.Height
