import Shelf4.Flow.Whole
namespace LoomE4.FlowShelf
open FlowGenerated Flow16
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000
set_option linter.unusedSimpArgs false
def exampleEdges : List Edge := [⟨0,1,3,3⟩,⟨0,2,2,2⟩,⟨1,2,1,1⟩,⟨1,3,2,2⟩,⟨2,3,3,3⟩]
def cycleEdges : List Edge := [⟨0,1,5,5⟩,⟨1,0,2,2⟩,⟨1,2,3,3⟩,⟨2,3,4,4⟩,⟨3,2,1,1⟩,⟨1,1,7,7⟩]
theorem sample_value : program.value program.entry [input 4 0 3 exampleEdges 1 5]=some (.nat 1) := by
 have hE:program.value 5 [encEdges exampleEdges,.nat exampleEdges.length,.nat 4]=yesV := by rw [allEdges_mean];rfl
 have hb:program.value 9 [encEdges exampleEdges,.nat exampleEdges.length,.nat 4,.nat 0,.nat 3,.nat 5]=yesV := by rw [balance_mean];rfl
 have hc:program.value 6 [encEdges exampleEdges,.nat exampleEdges.length,.nat 1,.nat 0]=some (.nat 5) := by rw [cut_full];rfl
 have hv:program.value 10 [.nat 4,.nat 0,.nat 3,encEdges exampleEdges,.nat exampleEdges.length,.nat 1,.nat 5]=yesV := by
   rw [verify_mean];simp [verifyR,hE,hb,hc,yesV,noV,eqV,flag]
 change program.value 11 [input 4 0 3 exampleEdges 1 5]=yesV
 rw [main_mean,mainR]
 simp only [input,size_tuple,List.length_cons,List.length_nil,get_tuple,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some]
 change mainArgs (.nat 4) (.nat 0) (.nat 3) (encEdges exampleEdges) (size (encEdges exampleEdges)) (.nat 1) (.nat 5)=yesV
 change mainArgs (.nat 4) (.nat 0) (.nat 3) (encEdges exampleEdges) (.nat exampleEdges.length) (.nat 1) (.nat 5)=yesV
 unfold mainArgs
 rw [hv];rfl
theorem cycle_value : program.value program.entry [input 4 0 3 cycleEdges 3 3]=some (.nat 1) := by
 have hE:program.value 5 [encEdges cycleEdges,.nat cycleEdges.length,.nat 4]=yesV := by rw [allEdges_mean];rfl
 have hb:program.value 9 [encEdges cycleEdges,.nat cycleEdges.length,.nat 4,.nat 0,.nat 3,.nat 3]=yesV := by rw [balance_mean];rfl
 have hc:program.value 6 [encEdges cycleEdges,.nat cycleEdges.length,.nat 3,.nat 0]=some (.nat 3) := by rw [cut_full];rfl
 have hv:program.value 10 [.nat 4,.nat 0,.nat 3,encEdges cycleEdges,.nat cycleEdges.length,.nat 3,.nat 3]=yesV := by
   rw [verify_mean];simp [verifyR,hE,hb,hc,yesV,noV,eqV,flag]
 change program.value 11 [input 4 0 3 cycleEdges 3 3]=yesV
 rw [main_mean,mainR]
 simp only [input,size_tuple,List.length_cons,List.length_nil,get_tuple,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some]
 change mainArgs (.nat 4) (.nat 0) (.nat 3) (encEdges cycleEdges) (.nat cycleEdges.length) (.nat 3) (.nat 3)=yesV
 unfold mainArgs
 rw [hv];rfl
theorem sample_returns : ∃ p, Returns program (input 4 0 3 exampleEdges 1 5) (.nat 1) p := returns_of_value sample_value
theorem cycle_returns : ∃ p, Returns program (input 4 0 3 cycleEdges 3 3) (.nat 1) p := returns_of_value cycle_value
#print axioms sample_returns
#print axioms cycle_returns
#print axioms sample_value
#print axioms cycle_value
end LoomE4.FlowShelf
