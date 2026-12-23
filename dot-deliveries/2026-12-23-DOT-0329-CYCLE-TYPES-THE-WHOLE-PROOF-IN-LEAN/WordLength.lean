import Construct
namespace Construct
theorem intervalWord_length (bs : List Bool) : (intervalWord bs).length = bs.length := by
  induction bs with
  | nil => rfl
  | cons b bs ih =>
    cases b with
    | false =>
      change (intervalWord bs ++ [(intervalWord bs).length+1]).length = bs.length+1
      rw [List.length_append, ih]; rfl
    | true =>
      change ((intervalWord bs).map Nat.succ ++ [1]).length = bs.length+1
      rw [List.length_append, List.length_map, ih]; rfl
#print axioms intervalWord_length
end Construct
