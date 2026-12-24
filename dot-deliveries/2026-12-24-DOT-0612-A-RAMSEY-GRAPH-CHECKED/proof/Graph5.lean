import RamseyThreshold
namespace Ramsey612
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
def rows5:List Nat := [18, 5, 10, 20, 9]
theorem pure_red5:search rows5 5 3 0 (2^5-1) 0 0=0:=by decide +kernel
theorem pure_blue5:search rows5 5 3 0 (2^5-1) 0 1=0:=by decide +kernel
theorem pure_bad5:Bad 5 3 3 rows5:=⟨(no_spoiler rows5 5 0 3).1 pure_red5,(no_spoiler rows5 5 1 3).1 pure_blue5⟩
#print axioms pure_bad5
end Ramsey612
