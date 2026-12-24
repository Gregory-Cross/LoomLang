import SquaresTheorem
import LoomE4.Admission
namespace LoomE4.Squares625
theorem admitted625 : program.admitted=true := by decide
theorem screened625 : program.screened=true := by decide
theorem price_panel :
 price (.tuple [.nat 45,.nat 7,.nat 2])=⟨294,21⟩ ∧
 price (.tuple [.nat 45,.nat 6,.nat 2])=⟨294,21⟩ ∧
 price (.tuple [.nat 45,.nat 8,.nat 2])=⟨300,22⟩ ∧
 price (.tuple [.nat 999999,.nat 500000,.nat 499999])=⟨1666,120⟩ ∧
 price (.tuple [.nat 0,.nat 0,.nat 0])=⟨195,9⟩ ∧
 price (.tuple [.nat 45,.nat 7])=⟨35,4⟩ ∧
 price (.tuple [.nat 45,.nat 7,.nat 2,.nat 0])=⟨33,5⟩ ∧
 price (.tuple [.nat 45,.empty,.nat 2])=⟨178,13⟩ ∧
 price (.nat 45)=⟨14,0⟩ := by decide
#print axioms admitted625
#print axioms screened625
#print axioms price_panel
end LoomE4.Squares625
