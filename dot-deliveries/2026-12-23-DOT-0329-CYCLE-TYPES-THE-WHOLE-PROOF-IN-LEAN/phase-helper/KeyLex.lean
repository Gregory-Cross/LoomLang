import LargeCycleDefs
import Init.Data.Int.Compare
namespace Construct

theorem tuple4_compare_lt (a b c d a' b' c' d' : Int) :
    compare ((a,b,c,d) : Int × Int × Int × Int) (a',b',c',d') = .lt ↔
      a < a' ∨ (a=a' ∧ (b<b' ∨ (b=b' ∧ (c<c' ∨ (c=c' ∧ d<d'))))) := by
  change (compare a a').then ((compare b b').then ((compare c c').then (compare d d'))) = .lt ↔ _
  simp only [Ordering.then_eq_lt, Int.compare_eq_lt, Int.compare_eq_eq]

#print axioms tuple4_compare_lt
end Construct
