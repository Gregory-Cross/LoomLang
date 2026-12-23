import OrbitBlocks
import BlocksCover
import BlocksDisjoint
import BlocksNodup
import OrbitBasics
namespace Construct
theorem period_count_lengths (n:Nat) (p:List Nat) (m:Nat) (hp:IsPermutation n p) (hm:0<m) :
    (periodLabels n p m).length=m*(periodReps n p m).length := by
  exact disjoint_blocks_count _ _ _ m (periodLabels_nodup n p m)
    (fun x _=>orbit_length p m x) (blocks_nodup n p m hp hm)
    (blocks_disjoint n p m hm) (blocks_cover n p m hp hm)
#print axioms period_count_lengths
end Construct
