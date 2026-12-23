import InvMap
import InvExtrema
import MajMap
import MajExtrema
import WordRange
namespace Construct

theorem interval_equal (bs : List Bool) :
    inversionNumber (intervalWord bs) = majorIndex (intervalWord bs) := by
  induction bs with
  | nil => rfl
  | cons b bs ih =>
    cases b with
    | false =>
      change inversionNumber (intervalWord bs ++ [(intervalWord bs).length+1]) =
        majorIndex (intervalWord bs ++ [(intervalWord bs).length+1])
      have h : ∀ y ∈ intervalWord bs, y < (intervalWord bs).length+1 := by
        intro y hy
        exact Nat.lt_succ_of_le (interval_range bs y hy).2
      rw [inv_snoc_max _ _ h, major_snoc_max _ _ h, ih]
    | true =>
      change inversionNumber ((intervalWord bs).map Nat.succ ++ [1]) =
        majorIndex ((intervalWord bs).map Nat.succ ++ [1])
      have h : ∀ y ∈ (intervalWord bs).map Nat.succ, 1 < y := by
        intro y hy
        obtain ⟨z,hz,rfl⟩ := List.mem_map.mp hy
        exact Nat.lt_succ_of_le (interval_range bs z hz).1
      rw [inv_snoc_min _ _ h, major_snoc_min _ _ h, inv_map_succ, maj_map_succ, ih]

theorem witness_equal (parts : List Nat) : inversionNumber (witness parts) = majorIndex (witness parts) :=
  interval_equal (bits parts)
#print axioms interval_equal
#print axioms witness_equal
end Construct
