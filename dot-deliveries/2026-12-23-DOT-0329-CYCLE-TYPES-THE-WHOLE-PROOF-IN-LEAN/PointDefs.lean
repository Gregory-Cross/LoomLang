import Construct
namespace Construct

-- Expose exact existing indexed point map for proof, without changing execution.
def pointAt (m id i : Nat) : Point :=
    if m == 1 then .fixed id else if m == 2 then .two id (i != 0)
    else if i == 0 then .a m id else if i == 1 then .b m id else .zero m id (i-1)

def pointId : Point → Nat
  | .fixed id => id
  | .zero _ id _ => id
  | .a _ id => id
  | .two id _ => id
  | .b _ id => id

def pointIndex : Point → Nat
  | .fixed _ => 0
  | .a _ _ => 0
  | .b _ _ => 1
  | .two _ side => if side then 1 else 0
  | .zero _ _ r => r+1

theorem partPoints_map (m id : Nat) : partPoints m id = (List.range m).map (pointAt m id) := rfl

#print axioms partPoints_map
end Construct
