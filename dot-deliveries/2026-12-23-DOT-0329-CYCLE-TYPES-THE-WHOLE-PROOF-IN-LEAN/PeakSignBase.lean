import PeakDefs
namespace Construct

def sourceNegative : Point → Bool
  | .a _ _ | .b _ _ | .two _ _ => true
  | _ => false

theorem predNeg_of_two (p:Point) (h:negativeTwo p=true) : predecessorNegative p=true := by
  cases p <;> try contradiction
  rfl
#print axioms predNeg_of_two
end Construct
