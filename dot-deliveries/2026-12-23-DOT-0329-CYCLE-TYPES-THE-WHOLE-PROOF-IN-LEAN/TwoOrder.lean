import TwoIndexKey
namespace Construct
theorem twoKey_lt_index_lt (parts:List Nat) (p q:Point) (hp:p∈orderedTwos parts) (hq:q∈orderedTwos parts)
    (h:compare (key p) (key q) = .lt) : twoIndex parts p < twoIndex parts q := by
  rcases Nat.lt_trichotomy (twoIndex parts p) (twoIndex parts q) with hl|he|hg
  · exact hl
  · have heq := twoIndex_injective parts p q hp hq he
    subst q
    rw [Std.ReflOrd.compare_self] at h
    contradiction
  · have hle := twoIndex_le_key parts q p hq hp hg
    have e := Std.OrientedCmp.gt_of_lt (cmp := (compare : (Int × Int × Int × Int) → _ → _)) h
    rw [e] at hle
    contradiction

#print axioms twoKey_lt_index_lt
end Construct
