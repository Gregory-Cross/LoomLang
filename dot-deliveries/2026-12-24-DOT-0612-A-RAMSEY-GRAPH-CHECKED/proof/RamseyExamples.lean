import RamseyProved
import Lower5
import Lower17
import Lower42
namespace LoomE4.RamseyGenerated
open _root_.Ramsey612
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
theorem logical5 : ∃ p,Returns program (input 5 3 3 rows5) yes p := by
 have h:=typed_returns 5 3 3 rows5 valid5 (by decide) (by decide)
 simpa only [answer,redSearch,blueSearch,pure_red5,pure_blue5,ite_true] using h
theorem logical17 : ∃ p,Returns program (input 17 4 4 rows17) yes p := by
 have h:=typed_returns 17 4 4 rows17 valid17 (by decide) (by decide)
 simpa only [answer,redSearch,blueSearch,pure_red17,pure_blue17,ite_true] using h
theorem logical42 : ∃ p,Returns program (input 42 5 5 rows42) yes p := by
 have h:=typed_returns 42 5 5 rows42 valid42 (by decide) (by decide)
 simpa only [answer,redSearch,blueSearch,pure_red42,pure_blue42,ite_true] using h
#print axioms logical5
#print axioms logical17
#print axioms logical42
end LoomE4.RamseyGenerated
