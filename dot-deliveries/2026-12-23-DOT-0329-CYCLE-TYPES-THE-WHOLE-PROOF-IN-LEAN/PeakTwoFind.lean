import PeakTwoBase
namespace Construct
theorem twoIndex_bounds (parts : List Nat) (p : Point) (hp : p ∈ orderedTwos parts) :
    twoIndex parts p < (orderedTwos parts).length :=
  List.findIdx_lt_length_of_exists ⟨p,hp,decide_eq_true rfl⟩

theorem twoIndex_lookup (parts : List Nat) (p : Point) (hp : p ∈ orderedTwos parts) :
    (orderedTwos parts)[twoIndex parts p]? = some p := by
  let ts := orderedTwos parts
  have ex : ∃ q∈ts, decide (q=p) = true := ⟨p,hp,decide_eq_true rfl⟩
  have hi : ts.findIdx (fun q => decide (q=p)) < ts.length := List.findIdx_lt_length_of_exists ex
  have he : ts[ts.findIdx (fun q=>decide (q=p))]'hi = p := of_decide_eq_true (List.findIdx_getElem (w:=hi))
  change ts[ts.findIdx (fun q=>decide (q=p))]? = some p
  rw [List.findIdx_getElem?_eq_getElem_of_exists ex,he]

#print axioms twoIndex_bounds
#print axioms twoIndex_lookup
end Construct
