import ConjPeriod
import PeakBitEquality
import PeakCycleLen
import WitnessCore
namespace Construct

theorem witness_exact_part_period (parts:List Nat) (i m:Nat) (hi:parts[i]?=some m)
    (p:Point) (hm:p∈partPoints m i) :
    let x:=reflect parts.sum (pointRank parts p)
    iter (witness parts) m x=x ∧ ∀ k,0<k→k<m→iter (witness parts) k x≠x := by
  have hp : p∈points parts := part_subset_points parts i m hi p hm
  have hr := rank_bounds parts p hp
  have hper := peak_exact_part_period parts i m hi p hm
  have hw:=witness_permutation parts
  have hpp:=peak_permutation parts
  have hconj:=witness_peak_conjugate parts
  refine ⟨(conjugate_period _ _ _ _ _ hw hpp hr hconj).mpr hper.1,?_⟩
  intro k hk hkm hc
  exact hper.2 k hk hkm ((conjugate_period _ _ _ _ _ hw hpp hr hconj).mp hc)

#print axioms witness_exact_part_period
end Construct
