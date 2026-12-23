import PeakDefs
import TwoCount
namespace Construct
def twoIndex (parts : List Nat) (p : Point) : Nat :=
  (orderedTwos parts).findIdx (fun q => decide (q=p))

theorem orderedTwos_even (parts : List Nat) : (orderedTwos parts).length = 2*twoCount parts :=
  twos_even parts

theorem orderedTwos_nodup (parts : List Nat) : (orderedTwos parts).Nodup :=
  List.Pairwise.filter negativeTwo (points_nodup parts)

#print axioms orderedTwos_even
#print axioms orderedTwos_nodup
end Construct
