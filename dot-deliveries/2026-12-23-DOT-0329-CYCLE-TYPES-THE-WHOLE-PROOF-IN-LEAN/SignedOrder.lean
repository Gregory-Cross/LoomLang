import BitPeakMem
namespace Construct

def signAt (bs:List Bool) (x:Nat) : Bool := bs[x-1]?.getD false

def SignedBefore (bs:List Bool) (x y:Nat):Prop :=
  if signAt bs x then signAt bs y=true ∧ y<x else signAt bs y=true ∨ x<y

end Construct
