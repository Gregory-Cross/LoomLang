import Lean
namespace Poly682.Point
def eval (B:Int) : List Int → Int
 | [] => 0
 | c::cs => c+B*eval B cs

def Bounded (D:Int)(cs:List Int):Prop:=∀ c∈cs,-D≤c ∧ c≤D

/-- Signed coefficients with 2D<B give an evaluation strictly within half
the next power of B. -/
theorem halfBound (B D:Int)(hB:0<B)(_hD:0≤D)(hsmall:2*D<B)
 (cs:List Int)(hc:Bounded D cs):
 -(B^cs.length)<2*eval B cs ∧ 2*eval B cs<B^cs.length:=by
 induction cs with
 | nil=>simp [eval]
 | cons c cs ih=>
   have hc0:=hc c (by simp)
   have htail:Bounded D cs:=fun x hx=>hc x (by simp [hx])
   have hi:=ih htail
   have low:-(B^cs.length)+1≤2*eval B cs:=by omega
   have high:2*eval B cs≤B^cs.length-1:=by omega
   have hl:=Int.mul_le_mul_of_nonneg_left low (by omega:0≤B)
   have hh:=Int.mul_le_mul_of_nonneg_left high (by omega:0≤B)
   simp only [List.length_cons,Int.pow_succ,eval]
   simp [Int.mul_add,Int.mul_sub,Int.mul_neg] at hl hh
   constructor <;> grind

theorem small_dvd_zero (B c:Int)(hB:0<B)(hc0:-B<c)(hc1:c<B)(h:B∣c):c=0:=by
 apply Int.eq_zero_of_dvd_of_natAbs_lt_natAbs h
 omega

theorem eval_zero_coeffs (B D:Int)(hB:0<B)(_hD:0≤D)(hsmall:2*D<B) (cs:List Int)
 (hc:Bounded D cs)(hz:eval B cs=0):∀ c∈cs,c=0:=by
 induction cs with
 | nil=>simp
 | cons c cs ih=>
   have h:=hc c (by simp)
   have htail:Bounded D cs:=fun x hx=>hc x (by simp [hx])
   simp only [eval] at hz
   have hdvd:B∣c:=⟨-eval B cs,by rw [Int.mul_neg];omega⟩
   have hcz:=small_dvd_zero B c hB (by omega) (by omega) hdvd
   have ht:eval B cs=0:=by
     rw [hcz,Int.zero_add] at hz
     exact (Int.mul_eq_zero.mp hz).resolve_left (by omega)
   intro x hx
   rcases List.mem_cons.mp hx with rfl|hx
   · exact hcz
   · exact ih htail ht x hx

/-- The degree-k monic candidate is represented by k lower coefficients.
A genuine remainder has fewer than or equal to k slots (degree<k),
and cannot accidentally be divisible at B. -/
theorem remainder_separation (B D H:Int)(hB:0<B)(hD:0≤D)(hH:0≤H)
 (hDsmall:2*D<B)(hHsmall:2*H<B)
 (q r:List Int)(hq:Bounded H q)(hr:Bounded D r)(hlen:r.length≤q.length)
 (hne:∃ c∈r,c≠0):
 ¬ (B^q.length+eval B q) ∣ eval B r:=by
 have qbound:=halfBound B H hB hH hHsmall q hq
 have rbound:=halfBound B D hB hD hDsmall r hr
 have hpow:B^r.length≤B^q.length:=by
   obtain ⟨k,hk⟩:=Nat.exists_eq_add_of_le hlen
   rw [hk,Int.pow_add]
   have hpos:0<B^k:=Int.pow_pos hB
   have hpos2:0≤B^r.length:=Int.pow_nonneg (by omega)
   have hmul:=Int.mul_le_mul_of_nonneg_left (show 1≤B^k by omega) hpos2
   simpa using hmul
 have hqpos:0<B^q.length+eval B q:=by
   have hp:B^q.length>0:=Int.pow_pos hB
   omega
 intro hd
 have hsmall: (eval B r).natAbs < (B^q.length+eval B q).natAbs:=by omega
 have hz:=Int.eq_zero_of_dvd_of_natAbs_lt_natAbs hd hsmall
 obtain ⟨c,hcr,hnz⟩:=hne
 exact hnz (eval_zero_coeffs B D hB hD hDsmall r hr hz c hcr)

#print axioms halfBound
#print axioms eval_zero_coeffs
#print axioms remainder_separation
end Poly682.Point
