import GraphValidity
import Graph5
namespace Ramsey612
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
theorem valid5 : Graph 5 rows5 := by rw [graph_fin]; decide +kernel
theorem lower5 (r:Nat)(hr:IsRamseyNumber 3 3 r):5<r := ramsey_lower rows5 5 _ _ r valid5 pure_bad5 hr
#print axioms lower5
end Ramsey612
