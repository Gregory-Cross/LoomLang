import PolyCenter682
namespace LoomE4.Poly682.CenterJoin
open LoomE4.Poly682
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

def digitMag (x M:Nat) := if M<2*x then M-x else x
def digitInt (x M:Nat) : Int := if M<2*x then -(↑(M-x):Int) else ↑x
def goodDigits (P T M H:Nat) : Nat→Prop
 | 0 => True
 | k+1 => P%T<M ∧ digitMag (P%T) M≤H ∧ goodDigits (P/T) T M H k
def signedEval (P T M B:Nat) : Nat→Int
 | 0 => 0
 | k+1 => digitInt (P%T) M+(B:Int)*signedEval (P/T) T M B k

theorem centerCorrect (P T M B H k:Nat)
    (h:goodDigits P T M H k) :
    let z:=centerCode P T M B H k
    z.2.2=1 ∧ (z.1:Int)-z.2.1=signedEval P T M B k := by
  induction k generalizing P with
  | zero => simp [centerCode,signedEval]
  | succ k ih =>
    obtain ⟨hx,hmag,ht⟩:=h
    obtain ⟨hflag,heval⟩:=ih _ ht
    by_cases hn:M<2*(P%T)
    · have hh:¬H<M-P%T := by simpa [digitMag,hn] using Nat.not_lt.mpr hmag
      simp [centerCode,hflag,hn,hh,signedEval,digitInt]
      grind
    · have hh:¬H<P%T := by simpa [digitMag,hn] using Nat.not_lt.mpr hmag
      simp [centerCode,hflag,hn,hh,signedEval,digitInt]
      grind

theorem digitInt_center (x M:Nat) (hx:x<M) :
    digitInt x M=if M<2*x then (x:Int)-M else x := by
  by_cases h:M<2*x <;> simp [digitInt,h] <;> omega

/-- A true factor's bounded centered digits, positive evaluation, and exact divisibility
contradict an actual positive return from the source grouping test. No nonzero remainder
separation or constructive Hensel theorem is needed here. -/
theorem groupContradiction (P d T M H B N : Nat) (hd:0<d)
    (hb:goodDigits P T M H (d+1))
    (hdiv:signedEval P T M B (d+1) ∣ (N:Int))
    (hv:program.value 15 [.nat P,.nat d,.nat T,.nat M,.nat H,.nat B,.nat N]=some (.nat 1)) :
    False := by
  obtain ⟨hf,he⟩:=centerCorrect P T M B H (d+1) hb
  have hflag : (centerCode P T M B H (d+1)).2.2≠0 := by omega
  obtain ⟨hpos,hnondvd⟩:=groupNondiv P d T M H B N hd hflag hv
  let z:=centerCode P T M B H (d+1)
  change z.2.1<z.1 at hpos
  change N%(z.1-z.2.1)≠0 at hnondvd
  change (z.1:Int)-z.2.1=signedEval P T M B (d+1) at he
  have hcast : ((z.1-z.2.1:Nat):Int)=signedEval P T M B (d+1) := by omega
  rw [←hcast] at hdiv
  have hnat:z.1-z.2.1∣N := by simpa using (Int.natAbs_dvd_natAbs.mpr hdiv)
  exact hnondvd (Nat.mod_eq_zero_of_dvd hnat)

#print axioms centerCorrect
#print axioms digitInt_center
#print axioms groupContradiction
end LoomE4.Poly682.CenterJoin
