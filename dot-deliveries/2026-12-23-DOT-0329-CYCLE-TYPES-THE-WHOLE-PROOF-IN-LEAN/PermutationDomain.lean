import Construct
namespace Construct

def InRange (n i:Nat) : Prop := 1≤i ∧ i≤n

def reflect (n i:Nat) : Nat := n+1-i

end Construct
