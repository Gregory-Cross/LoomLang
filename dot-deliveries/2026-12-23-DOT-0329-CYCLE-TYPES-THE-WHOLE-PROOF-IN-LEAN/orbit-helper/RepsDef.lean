import LabelsDomain
namespace Construct
def periodLabels (n:Nat) (p:List Nat) (m:Nat) : List Nat :=
  (labels n).filter (fun x=>cycleLen p x==m)
def periodReps (n:Nat) (p:List Nat) (m:Nat) : List Nat :=
  ((labels n).filter (isCycleRep p)).filter (fun x=>cycleLen p x==m)
end Construct
