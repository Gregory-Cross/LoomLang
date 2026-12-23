import Construct
namespace Construct

theorem mapped_count_filter (xs:List Nat) (f:Nat→Nat) (m:Nat) :
    (xs.map f).count m=(xs.filter (fun x=>f x==m)).length := by
  rw [List.count_eq_countP,List.countP_map,List.countP_eq_length_filter]
  rfl
#print axioms mapped_count_filter
end Construct
