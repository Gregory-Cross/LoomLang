import RamseyThreshold
namespace Ramsey612
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
def rows17:List Nat := [107286, 83501, 35931, 71862, 12653, 25306, 50612, 101224, 71377, 11683, 23366, 46732, 93464, 55857, 111714, 92357, 53643]
theorem pure_red17:search rows17 17 4 0 (2^17-1) 0 0=0:=by decide +kernel
theorem pure_blue17:search rows17 17 4 0 (2^17-1) 0 1=0:=by decide +kernel
theorem pure_bad17:Bad 17 4 4 rows17:=⟨(no_spoiler rows17 17 0 4).1 pure_red17,(no_spoiler rows17 17 1 4).1 pure_blue17⟩
#print axioms pure_bad17
end Ramsey612
