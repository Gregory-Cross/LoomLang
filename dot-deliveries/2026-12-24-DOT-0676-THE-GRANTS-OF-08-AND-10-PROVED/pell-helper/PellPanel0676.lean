import PellBody676
import Shelf4.Pell.Program
open LoomE4 LoomE4.PellBody676
namespace PellPanel676
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
abbrev prog := PellGenerated.program
def yes : Value := .case ⟨"pell",3⟩ 0 .empty
def x2 : Value := (.tuple [(.nat 2), (.nat 3), (.nat 2), (.nat 0), (.nat 1), (.tuple [(.tuple [(.nat 1), (.nat 1), (.nat 2)])])])
theorem panel2_computed : close prog 100 9 prog.entry [x2] = some (yes,⟨2354,140⟩) := by rfl
theorem panel2_covered : Finishes prog none x2 ⟨4552,331⟩ ∧ ∀ o,Runs prog none x2 ⟨4552,331⟩ o → o.result=.returned yes ∧ total o.trace=⟨2355,140⟩ := by
  exact entry_covered panel2_computed ⟨_,_,rfl,rfl⟩ ⟨by decide,by decide⟩
#print axioms panel2_covered
def x7 : Value := (.tuple [(.nat 7), (.nat 8), (.nat 3), (.nat 0), (.nat 2), (.tuple [(.tuple [(.nat 2), (.nat 3), (.nat 1)]), (.tuple [(.nat 1), (.nat 2), (.nat 1)]), (.tuple [(.nat 1), (.nat 3), (.nat 1)]), (.tuple [(.nat 2), (.nat 1), (.nat 4)])])])
theorem panel7_computed : close prog 100 12 prog.entry [x7] = some (yes,⟨5828,366⟩) := by rfl
theorem panel7_covered : Finishes prog none x7 ⟨11912,900⟩ ∧ ∀ o,Runs prog none x7 ⟨11912,900⟩ o → o.result=.returned yes ∧ total o.trace=⟨5829,366⟩ := by
  exact entry_covered panel7_computed ⟨_,_,rfl,rfl⟩ ⟨by decide,by decide⟩
#print axioms panel7_covered
end PellPanel676
