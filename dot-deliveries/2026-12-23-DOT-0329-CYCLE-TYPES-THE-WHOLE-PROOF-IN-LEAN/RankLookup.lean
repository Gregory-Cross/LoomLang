import RankDefs
namespace Construct
theorem rank0_lookup (parts : List Nat) (p : Point) (h : p ∈ points parts) :
    (points parts)[pointRank0 parts p]? = some p := by
  let ps := points parts
  have ex := rank_exists parts p h
  have hi : ps.findIdx (fun q => decide (q = p)) < ps.length := List.findIdx_lt_length_of_exists ex
  have he : ps[ps.findIdx (fun q => decide (q = p))]'hi = p :=
    of_decide_eq_true (List.findIdx_getElem (w:=hi))
  change ps[ps.findIdx (fun q => decide (q = p))]? = some p
  rw [List.findIdx_getElem?_eq_getElem_of_exists ex, he]

#print axioms rank0_lookup
end Construct
