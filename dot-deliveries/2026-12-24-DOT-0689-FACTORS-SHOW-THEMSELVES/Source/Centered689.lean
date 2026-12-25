import Missing685
import Center682
import PolyPacked685
namespace LoomE4.Poly682.Appearance689
open LoomE4.Poly682.Final LoomE4.Poly682.Missing LoomE4.Poly682.CenterJoin LoomE4.Poly682.Packed
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

def evalI (B:Int) : List Int→Int
 | []=>0
 | x::xs=>x+B*evalI B xs

theorem digit_matches (x M H:Nat)(a:Int)(hx:x<M)(hm:2*H<M)
    (ha:-(H:Int)≤a)(hb:a≤H)(hc:(M:Int)∣a-x) :
    digitInt x M=a ∧ digitMag x M≤H := by
  have he := Poly682.centered_equal_of_congruent (M:Int) H a x (by omega) ha hb hc
  have hz : digitInt x M=Poly682.centered (M:Int) x := by
    rw [digitInt_center x M hx]
    have hmod:(x:Int)%(M:Int)=x:=Int.emod_eq_of_lt (by omega) (by omega)
    simp only [Poly682.centered,hmod]
    by_cases ht:M<2*x
    · have hi : ¬(2*(x:Int)≤(M:Int)):=by omega
      simp [ht,hi]
    · have hi : 2*(x:Int)≤(M:Int):=by omega
      simp [ht,hi]
  have hd:digitInt x M=a:=hz.trans he
  refine ⟨hd,?_⟩
  by_cases ht:M<2*x
  · simp [digitInt,ht] at hd
    simp [digitMag,ht]
    omega
  · simp [digitInt,ht] at hd
    simp [digitMag,ht]
    omega

/-- Source digit recurrence, equality of every centered coefficient, and signed Horner evaluation. -/
theorem centered_eval (P T M H B:Nat)(q:List Int)
    (hm:2*H<M)(hres:∀ c∈lower P T q.length,c<M)
    (hbound:∀ c∈q,-(H:Int)≤c ∧ c≤H)
    (hcong:Poly685.Cong M (Poly685.coeffs q) (Poly685.coeffs (lowDigits P T q.length))) :
    goodDigits P T M H q.length ∧ signedEval P T M B q.length=evalI B q := by
  induction q generalizing P with
  | nil => simp [goodDigits,signedEval,evalI]
  | cons c cs ih =>
    have hx:P%T<M:=hres _ (by simp [lower])
    have hc:=hbound c (by simp)
    have he:(M:Int)∣c-(P%T:Nat):=by simpa [Poly685.coeffs,lowDigits] using hcong 0
    obtain ⟨hval,hmag⟩:=digit_matches (P%T) M H c hx hm hc.1 hc.2 he
    have ht : Poly685.Cong M (Poly685.coeffs cs)
      (Poly685.coeffs (lowDigits (P/T) T cs.length)) := by
      intro i
      simpa [Poly685.coeffs,lowDigits] using hcong (i+1)
    obtain ⟨hgood,hev⟩:=ih (P/T) (fun x hx=>hres x (by simp [lower,hx]))
      (fun x hx=>hbound x (by simp [hx])) ht
    simp [goodDigits,signedEval,evalI,hx,hmag,hgood,hval,hev]
#print axioms digit_matches
#print axioms centered_eval
end LoomE4.Poly682.Appearance689
