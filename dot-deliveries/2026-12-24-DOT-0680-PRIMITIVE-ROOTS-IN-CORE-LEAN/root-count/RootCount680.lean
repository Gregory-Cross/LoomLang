import Shelf.Prime.Lucas
import Lean
namespace LoomE3.ShelfPrime
namespace Roots680

def eval (x:Int) : List Int → Int
 | [] => 0
 | c::cs => c*x^cs.length+eval x cs

/-- Quotient coefficients, in descending degree. -/
def syn (a c:Int) : List Int → List Int
 | [] => []
 | b::bs => c::syn a (c*a+b) bs

theorem syn_length (a c:Int)(cs:List Int): (syn a c cs).length=cs.length:=by
 induction cs generalizing c with
 | nil=>rfl
 | cons b bs ih=>simp [syn,ih]

theorem division (a x c:Int)(cs:List Int):
 eval x (c::cs)=(x-a)*eval x (syn a c cs)+eval a (c::cs):=by
 induction cs generalizing c with
 | nil=>simp [eval,syn]
 | cons b bs ih=>
   have h:=ih (c*a+b)
   simp only [eval,syn,List.length_cons,syn_length,Int.pow_succ] at *
   grind

theorem prime_int_mul {p:Nat}(hp:PrimeNat p){a b:Int}(h:(p:Int)∣a*b):
 (p:Int)∣a ∨ (p:Int)∣b:=by
 have h' := Int.natAbs_dvd_natAbs.2 h
 rw [Int.natAbs_natCast,Int.natAbs_mul] at h'
 rcases prime_dvd_mul hp h' with h'|h'
 · exact .inl (Int.natAbs_dvd_natAbs.1 (by simpa using h'))
 · exact .inr (Int.natAbs_dvd_natAbs.1 (by simpa using h'))

theorem distinct_diff_not_dvd {p x a:Nat}(_hp:PrimeNat p)(hx:x<p)(ha:a<p)(hne:x≠a):
 ¬ (p:Int) ∣ (x:Int)-(a:Int):=by
 intro h
 have h' := Int.natAbs_dvd_natAbs.2 h
 rw [Int.natAbs_natCast] at h'
 have hab:((x:Int)-(a:Int)).natAbs<p:=by omega
 have h0:0<((x:Int)-(a:Int)).natAbs:=by omega
 have := Nat.le_of_dvd h0 h'
 omega

theorem count (p:Nat)(hp:PrimeNat p)(cs:List Int)(c:Int)(xs:List Nat)
 (hc:¬(p:Int)∣c)(hn:xs.Nodup)(hr:∀ x∈xs,x<p ∧ (p:Int)∣eval (x:Int) (c::cs)):
 xs.length≤cs.length:=by
 cases cs with
 | nil=>
   cases xs with
   | nil=>simp
   | cons x xs=>exact False.elim (hc (by simpa [eval] using (hr x (by simp)).2))
 | cons b bs=>
   cases xs with
   | nil=>simp
   | cons a xs=>
     have ha:=hr a (by simp)
     have hn':=List.nodup_cons.mp hn
     have htail:∀ x∈xs,x<p ∧ (p:Int)∣eval (x:Int) (c::syn (a:Int) (c*a+b) bs):=by
       intro x hx
       have hh:=hr x (by simp [hx])
       refine ⟨hh.1,?_⟩
       have hd:=Int.dvd_sub hh.2 ha.2
       rw [division (a:Int) (x:Int) c (b::bs)] at hd
       have hprod:(p:Int)∣((x:Int)-(a:Int))*eval (x:Int) (c::syn (a:Int) (c*a+b) bs):=by
         simpa [syn] using hd
       exact (prime_int_mul hp hprod).resolve_left (distinct_diff_not_dvd hp hh.1 ha.1 (fun he=>hn'.1 (he ▸ hx)))
     have hlen:=count p hp (syn (a:Int) (c*a+b) bs) c xs hc hn'.2 htail
     simp only [syn_length] at hlen
     simp
     omega
termination_by cs.length
decreasing_by simp_all [syn_length]

theorem eval_zeros (x:Int)(d:Nat):eval x (List.replicate d 0)=0:=by
 induction d with
 | zero=>rfl
 | succ d ih=>simp [List.replicate_succ,eval,ih]

theorem eval_monomial (x:Int)(d:Nat):eval x (List.replicate d 0 ++ [-1]) = -1:=by
 induction d with
 | zero=>simp [eval]
 | succ d ih=>simp [List.replicate_succ,eval,ih]

theorem eval_pow_sub (x:Int)(d:Nat):eval x (1::(List.replicate d 0 ++ [-1]))=x^(d+1)-1:=by
 simp [eval,eval_monomial,Int.sub_eq_add_neg]

theorem power_dvd_sub {p x d:Nat}(h:x^d%p=1):(p:Int)∣(x:Int)^d-1:=by
 have hh:((x^d:Nat):Int)%(p:Int)=1:=by rw [←Int.natCast_emod,h];rfl
 have hm: (p:Int)∣((x^d:Nat):Int)-1:=by
   refine ⟨((x^d:Nat):Int)/(p:Int),?_⟩
   have hdiv:=Int.emod_add_mul_ediv ((x^d:Nat):Int) (p:Int)
   rw [hh] at hdiv
   omega
 simpa [Int.natCast_pow] using hm
end Roots680

theorem roots_one_bound (p d:Nat)(hp:PrimeNat p)(hd:0<d)(xs:List Nat)
 (hn:xs.Nodup)(hr:∀ x∈xs,x<p ∧ x^d%p=1): xs.length≤d:=by
 obtain ⟨k,rfl⟩:=Nat.exists_eq_succ_of_ne_zero (by omega:d≠0)
 have hc:¬(p:Int)∣(1:Int):=by
   intro h
   exact not_dvd_one hp (Int.natCast_dvd_natCast.1 (by simpa using h))
 have hroots:∀ x∈xs,x<p ∧ (p:Int)∣Roots680.eval (x:Int) (1::(List.replicate k 0 ++ [-1])):=by
   intro x hx
   refine ⟨(hr x hx).1,?_⟩
   rw [Roots680.eval_pow_sub]
   exact Roots680.power_dvd_sub (hr x hx).2
 have z:=Roots680.count p hp (List.replicate k 0 ++ [-1]) 1 xs hc hn hroots
 simpa using z

theorem power_root_count (p d:Nat)(hp:PrimeNat p)(hd:0<d):
 ((List.range p).filter (fun x=>x^d%p==1)).length≤d:=by
 apply roots_one_bound p d hp hd
 · exact List.Nodup.sublist List.filter_sublist List.nodup_range
 · intro x hx
   have hh:=List.mem_filter.mp hx
   exact ⟨List.mem_range.mp hh.1,of_decide_eq_true (by simpa using hh.2)⟩
#print axioms roots_one_bound
#print axioms power_root_count
end LoomE3.ShelfPrime
