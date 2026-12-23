import RankOrder
import KeyInject
namespace Construct

theorem rank_lt_key_lt (parts : List Nat) (p q : Point) (hp:p∈points parts) (hq:q∈points parts)
    (h:pointRank0 parts p < pointRank0 parts q) : compare (key p) (key q) = .lt := by
  have hs := sorted_rank_order parts p q hp hq h
  cases e : compare (key p) (key q) with
  | lt => rfl
  | eq =>
    have he := key_injective p q (Std.LawfulEqOrd.eq_of_compare e)
    subst q
    exact False.elim (Nat.lt_irrefl _ h)
  | gt => rw [e] at hs; contradiction
#print axioms rank_lt_key_lt
end Construct
