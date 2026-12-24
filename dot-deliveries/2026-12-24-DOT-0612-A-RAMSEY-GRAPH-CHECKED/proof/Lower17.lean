import GraphValidity
import Graph17
namespace Ramsey612
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
theorem valid17 : Graph 17 rows17 := by rw [graph_fin]; decide +kernel
theorem lower17 (r:Nat)(hr:IsRamseyNumber 4 4 r):17<r := ramsey_lower rows17 17 _ _ r valid17 pure_bad17 hr
#print axioms lower17
end Ramsey612
