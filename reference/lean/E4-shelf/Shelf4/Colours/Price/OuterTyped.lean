import Shelf4.Colours.Price.Outer
import Shelf4.Colours.Price.ColourEdges
import Shelf4.Colours.Price.CliquePairs
set_option linter.all false
set_option linter.deprecated false
namespace LoomE4.ColourBound639
open Allow639 ColourPrice631 PackedColour Colour631 Colour631Graph
set_option maxRecDepth 100000
set_option maxHeartbeats 50000000

theorem colourGraph_bound (n:Nat)(rs cs:List Nat)(hL:rs.length=n)(hR:∀r∈rs,r<2^n)(hC:cs.length=n)
 (hW:∀ c∈cs,c≤max 5 n)
 (hp:∀ i j,i<n→j<n→bit rs i j=true→cs.getD i 0≠cs.getD j 0)
 (I:Nat)(hi:I≤n):
 Bound program (.transfer 8 [graphVal rs,graphVal cs,.nat I]) (.nat 1) (colourGraphBill n I) := by
 apply outer_colour_bound n I _ _ hi
 · intro i hii
   exact edge_code_good rs cs n hL hC hp i i (by omega) (by omega)
 · intro i hii
   exact edges_bound n rs cs hL hR hC hW hp i i (by omega) (by omega)

theorem cliqueGraph_bound (n k:Nat)(rs qs:List Nat)(hL:rs.length=n)(hR:∀r∈rs,r<2^n)(hQ:qs.length=k)(hkn:k≤n)
 (hm:∀ q∈qs,q<n)(hp:qs.Pairwise (fun i j=>i<j∧bit rs i j=true))
 (I:Nat)(hi:I≤k):
 Bound program (.transfer 11 [graphVal rs,graphVal qs,.nat I]) (.nat 1) (cliqueGraphBill n I) := by
 apply outer_clique_bound n I _ _ (by omega)
 · intro i hii
   exact pairs_code_good rs qs n k hL hQ hm hp i i (by omega) (by omega)
 · intro i hii
   exact pairs_bound n k rs qs hL hR hQ hkn hm hp i i (by omega) (by omega)
end LoomE4.ColourBound639
