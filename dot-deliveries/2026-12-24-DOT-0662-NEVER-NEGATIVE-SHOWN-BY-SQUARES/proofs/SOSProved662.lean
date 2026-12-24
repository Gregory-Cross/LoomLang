import SOSMain662
import SOSGate662
import SOSCover662
namespace LoomE4.SOS662
open _root_.SOS662
set_option maxRecDepth 80000
set_option maxHeartbeats 20000000

theorem allPairs_sound {P:Poly}{W:Squares}{K:List Exp}(hP:(P.map Prod.fst).Nodup)(h:allPairs P W K=true):
 ∀ e∈K,coeffI P e=coeffI (expand W) e:=by
 intro e he
 have h':=(List.all_eq_true.mp h) e he
 have heq:(coeffFirst P e).1+(weightedPair W e zeroP).2=(coeffFirst P e).2+(weightedPair W e zeroP).1:=of_decide_eq_true h'
 exact pair_match_coeff hP heq

/-- Right-form typed source theorem, not arbitrary raw decoded values. Shape includes equal
length exponent vectors and uniqueness of target exponent rows and key list. It does not
assume coverage, coefficient equality, or mathematical truth. -/
theorem program_yes (n D:Nat)(P:Poly)(W:Squares)(K:List Exp)
 (hP:allShape n P)(hW:weightsShape n W)(hK:∀ e∈K,e.length=n)
 (hPN:(P.map Prod.fst).Nodup)(hKN:K.Nodup)
 (hy:program.value 23 [input n D P W K]=some yes):
 ∀ xs:List Rat,0≤eval xs P/(D:Rat):=by
 have hD:=main_positive n D P W K hy
 rw [main_gate n D P W K hD] at hy
 have hTail1:=gate_tail (gate_tail (gate_tail hy))
 have hTail2:=gate_tail hTail1
 have hTail3:=gate_tail hTail2
 have hpval:=coversP_value n 0 P K hP hK (by omega)
 have hpval':program.value 10 [.nat n,polyV P,keysV K,.nat 0]=some (tv (coversPBool P K)):=by simpa using hpval
 have hwval:=coversW_value n 0 W K hW hK (by omega)
 have hwval':program.value 14 [.nat n,weightsV W,keysV K,.nat 0]=some (tv (coversWBool W K)):=by simpa using hwval
 have heval:=allEqual_value n 0 P W K hP hW hK (by omega)
 have heval':program.value 22 [.nat n,polyV P,weightsV W,keysV K,.nat 0]=some (tv (allPairs P W K)):=by simpa using heval
 rw [hpval'] at hTail1
 rw [hwval'] at hTail2
 rw [heval'] at hTail3
 exact nonnegative n D P W K hD hW hKN (coversP_sound (gate_tv_yes hTail1))
   (coversW_sound (gate_tv_yes hTail2)) (allPairs_sound hPN (gate_tv_yes hTail3))
theorem run_yes (n D:Nat)(P:Poly)(W:Squares)(K:List Exp)
 (hP:allShape n P)(hW:weightsShape n W)(hK:∀ e∈K,e.length=n)
 (hPN:(P.map Prod.fst).Nodup)(hKN:K.Nodup)
 {σ g o}(hr:Runs program σ (input n D P W K) g o)(hy:o.result=.returned yes):
 ∀ xs:List Rat,0≤eval xs P/(D:Rat):=
 program_yes n D P W K hP hW hK hPN hKN (value_of_run hr hy)
#print axioms program_yes
#print axioms run_yes
end LoomE4.SOS662
