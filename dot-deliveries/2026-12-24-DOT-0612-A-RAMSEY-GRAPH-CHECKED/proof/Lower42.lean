import GraphValidity
import Graph42
namespace Ramsey612
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
theorem valid42 : Graph 42 rows42 := by rw [graph_fin]; decide +kernel
theorem lower42 (r:Nat)(hr:IsRamseyNumber 5 5 r):42<r := ramsey_lower rows42 42 _ _ r valid42 pure_bad42 hr
#print axioms lower42
end Ramsey612
