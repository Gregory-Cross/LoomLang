import RankLabel
import LargeCycleDefs
namespace Construct

-- Actual explicit abstract successor, independent of witness's bit reconstruction.
def negativeTwo : Point → Bool
  | .two _ _ => true
  | _ => false

def orderedTwos (parts : List Nat) : List Point := (points parts).filter negativeTwo

def successor (parts : List Nat) (p : Point) : Point :=
  match p with
  | .two _ _ =>
    let ts := orderedTwos parts
    ts[ts.length - 1 - ts.findIdx (fun q => decide (q=p))]?.getD p
  | _ => phaseNext p

def peakWord (parts : List Nat) : List Nat :=
  (points parts).map (fun p => pointRank parts (successor parts p))

theorem value_peak_rank (parts : List Nat) (p : Point) (hp : p ∈ points parts) :
    value (peakWord parts) (pointRank parts p) = pointRank parts (successor parts p) := by
  unfold value peakWord pointRank
  rw [Nat.add_sub_cancel, List.getElem?_map, rank0_lookup parts p hp]
  rfl

theorem successor_cycleAt (parts : List Nat) (m id j : Nat) :
    successor parts (cycleAt m id j) = phaseNext (cycleAt m id j) := by
  unfold cycleAt
  split <;> try rfl
  split <;> rfl
#print axioms value_peak_rank
#print axioms successor_cycleAt
end Construct
