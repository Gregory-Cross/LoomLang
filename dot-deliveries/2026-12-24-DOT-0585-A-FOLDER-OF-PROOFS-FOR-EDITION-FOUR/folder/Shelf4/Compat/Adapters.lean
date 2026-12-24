import Shelf4.Compat.Input
namespace LoomE3.Pell576
open LoomE3.Pell LoomE3.Pell501
set_option maxRecDepth 30000
set_option maxHeartbeats 2000000
set_option linter.unusedSimpArgs false
theorem finish_yes (x y p q odd mode:Nat) :
    program.value 4 [.nat x,.nat y,.nat p,.nat q,.nat odd,.nat mode] = some yes ↔
    mode=0 ∧ (if odd=0 then x=p ∧ y=q else x=p*p+p*p+1 ∧ y=p*q+p*q) := by
  rw [ShelfPell.finish_value]
  by_cases hm:mode=0
  · subst mode
    by_cases ho:odd=0 <;> simp [ho,ShelfPell.pair_value,yes,no,ShelfPell.no,Value.empty]
  · by_cases h:mode=1 ∧ odd=1
    · simp [hm,h,ShelfPell.pair_value,yes,ShelfPell.no,Value.empty] <;> split <;> simp_all
    · simp [hm,h,yes,ShelfPell.no,Value.empty] <;> split <;> simp_all
theorem main_shape (v:Value) (h:program.value 6 [v]=some yes) :
    ∃ d x y mode a0 per, v=.tuple [.nat d,.nat x,.nat y,.nat mode,.nat a0,.tuple per] := by
  classical
  by_cases hshape:∃ d x y mode a0 per, v=.tuple [.nat d,.nat x,.nat y,.nat mode,.nat a0,.tuple per]
  · exact hshape
  have hbad:=ShelfPell.main_bad v (fun d x y mode a0 per he => hshape ⟨d,x,y,mode,a0,per,he⟩)
  rw [hbad] at h
  simp [yes,ShelfPell.no,Value.empty] at h
theorem loop_shape (d a0:Nat) (per:List Value) (i mp dp ap p2 p1 q2 q1 odd mode x y:Nat) (hi:i<per.length)
    (h:program.value 5 (loopArgs d a0 per i mp dp ap p2 p1 q2 q1 odd mode x y)=some yes) :
    ∃ r:LoomE3.Pell501.Row, per[i]?=some (pv r) := by
  classical
  by_cases hshape:∃ r:LoomE3.Pell501.Row, per[i]?=some (pv r)
  · exact hshape
  have hh:(getEvent (.tuple per) (.nat i)).2 = per[i] := by simp [get_nat,List.getElem?_eq_getElem hi]
  have hbad : ∀ M Z A, (getEvent (.tuple per) (.nat i)).2 ≠ .tuple [.nat M,.nat Z,.nat A] := by
    intro M Z A he
    apply hshape
    refine ⟨(M,Z,A),?_⟩
    simp [List.getElem?_eq_getElem hi,←hh,he,pv]
  have he:=ShelfPell.loop_bad d a0 (.tuple per) per.length i mp dp ap p2 p1 q2 q1 odd (.nat mode) (.nat x) (.nat y) hbad
  rw [show program.value 5 (loopArgs d a0 per i mp dp ap p2 p1 q2 q1 odd mode x y)=some no from he] at h
  simp [yes,ShelfPell.no,Value.empty] at h
theorem loop_typed (d a0:Nat) (per:List Value) (i mp dp ap p2 p1 q2 q1 odd mode x y m z a:Nat)
    (hr:per[i]?=some (pv (m,z,a))) :
    program.value 5 (loopArgs d a0 per i mp dp ap p2 p1 q2 q1 odd mode x y) =
      loopStepValue d a0 per i mp dp ap p2 p1 q2 q1 odd mode x y m z a := by
  have hh:(getEvent (.tuple per) (.nat i)).2 = pv (m,z,a) := by simp [get_nat,hr]
  simpa [loopArgs,loopStepValue,rowCheck,ShelfPell.RowOk,Nat.two_mul,pv] using
    ShelfPell.loop_row d a0 (.tuple per) per.length i mp dp ap p2 p1 q2 q1 odd (.nat mode) (.nat x) (.nat y) hh
end LoomE3.Pell576
