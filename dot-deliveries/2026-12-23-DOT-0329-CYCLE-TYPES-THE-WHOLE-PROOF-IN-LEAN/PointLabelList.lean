import PeakRankIndex
import ReflectTwice
import FiniteSubset
namespace Construct

def reflectedLabel (parts:List Nat) (p:Point):Nat := reflect parts.sum (pointRank parts p)

def labels (n:Nat):List Nat := (List.range n).map (·+1)

end Construct
