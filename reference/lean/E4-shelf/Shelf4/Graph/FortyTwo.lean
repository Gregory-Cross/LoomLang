import Shelf4.Graph.Proved
import Shelf4.Graph.Valid
import Shelf4.Graph.Textbook
/-! The graph of `examples/20-ramsey-graph/graph-42.start.json`: the kernel runs the search on it. -/
namespace RamseyMath
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
def rows42 : List Nat := [2280274621574, 162502732045, 325005464091, 650010928166, 1300021856324, 2600043712648, 802040914192, 1604081828641, 3208163657410, 2018280803716, 4034414123785, 3675076703762, 2952106888229, 1506167261259, 3012334522519, 1626622533934, 3253245198941, 2108443952314, 4216887904629, 4035729298154, 3673412085205, 2948777659307, 1499500418903, 2998996643503, 1599980330334, 3199977437885, 2001908364666, 4003816729333, 3609586947562, 2820053642197, 1243671386027, 2488416512855, 570196582062, 1153278066013, 2315146066618, 232245622132, 464491244265, 928982488530, 1308209163172, 2341540419400, 285034327696, 570068655393]
theorem red42 : search rows42 42 5 0 (2^42-1) 0 0 = 0 := by decide +kernel
theorem blue42 : search rows42 42 5 0 (2^42-1) 0 1 = 0 := by decide +kernel
theorem bad42 : Bad 42 5 5 rows42 := ⟨(no_spoiler rows42 42 0 5).1 red42, (no_spoiler rows42 42 1 5).1 blue42⟩
theorem valid42 : Graph 42 rows42 := by rw [graph_fin]; decide +kernel
end RamseyMath
namespace Textbook
open RamseyMath
/-- If every graph on n points has five points all joined or five all apart, then n ≥ 43. -/
theorem graph42 (n : Nat) (h : Holds 5 5 n) : 43 ≤ n := lower_bound rows42 42 5 5 n valid42 bad42 (property 5 5 n h)
theorem ramsey55 (r : Nat) (h : Least 5 5 r) : 43 ≤ r := graph42 r h.1
end Textbook
namespace LoomE4.ShelfGraph
open RamseyMath
set_option maxRecDepth 100000
theorem returns42 : ∃ p, Returns program (input 42 5 5 rows42) yes p := by
  have h := typed_returns 42 5 5 rows42 valid42 (by decide) (by decide)
  simpa only [answer, redSearch, blueSearch, red42, blue42, ite_true] using h
end LoomE4.ShelfGraph
