import PositiveOrder
import PeakTwoStep
namespace Construct

theorem tuple_first_lt (u v : Int×Int×Int×Int) (h:u.1<v.1) : compare u v = .lt := by
  rcases u with ⟨a,b,c,d⟩
  rcases v with ⟨a',b',c',d'⟩
  exact (tuple4_compare_lt a b c d a' b' c' d').mpr (Or.inl h)

theorem two_key_group (p:Point) (h:negativeTwo p=true) : (key p).1=3 := by
  cases p <;> try contradiction
  rfl

theorem two_successor_group (parts:List Nat) (p:Point) (hp:p∈orderedTwos parts) :
    (key (successor parts p)).1=3 :=
  two_key_group _ (List.mem_filter.mp (two_successor_index parts p hp).1).2
#print axioms tuple_first_lt
#print axioms two_key_group
#print axioms two_successor_group
end Construct
