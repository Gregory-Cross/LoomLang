import PolySubsets685
import PolyCenterJoin685
namespace LoomE4.Poly682.SubsetJoin
open LoomE4.Poly682 LoomE4.Poly682.Subsets LoomE4.Poly682.CenterJoin
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

/-- Actual subset checker rules out every covered nonempty small subgroup with good centered
digits whose signed evaluation divides N. This is the source endpoint needed to use a true
integer factor after the mathematical lifting/packing correspondence. -/
theorem noSubgroupDivides (fs chosen:List (Nat×Nat)) (n T M H B N:Nat)
    (hc:Subsets.Choice fs chosen)
    (hd:0<(selected T M 0 1 chosen).1)
    (hs:2*(selected T M 0 1 chosen).1≤n)
    (hb:goodDigits (selected T M 0 1 chosen).2 T M H ((selected T M 0 1 chosen).1+1))
    (hdiv:signedEval (selected T M 0 1 chosen).2 T M B ((selected T M 0 1 chosen).1+1) ∣ (N:Int))
    (hy:program.value 16 [fsval fs,.nat 0,.nat fs.length,.nat 0,.nat 1,.nat n,.nat T,.nat M,.nat H,.nat B,.nat N]=some (.nat 1)) :
    False := by
  have he := subsetValue [] fs 0 1 n T M H B N
  simp at he
  rw [hy] at he
  have hyes : subsetCode n T M H B N fs 0 1=1 := by
    exact (Value.nat.inj (Option.some.inj he)).symm
  have hg:=subsetAll hc n T M H B N 0 1 hs hyes
  have hv:=groupValue (selected T M 0 1 chosen).2 (selected T M 0 1 chosen).1 T M H B N
  rw [hg] at hv
  exact groupContradiction _ _ _ _ _ _ _ hd hb hdiv hv

#print axioms noSubgroupDivides
end LoomE4.Poly682.SubsetJoin
