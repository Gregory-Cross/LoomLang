import ReadWrapper656
import ParserExact656
namespace LoomE4.Reader656
open LoomE4.Decode
theorem read_exact (text:String)(more:Nat)
    (hb:2*text.toList.length+4≤more) : read text=readWith more text := by
  rw [read_wrapper]
  unfold readWith
  rw [(exact_bound (2*text.toList.length+4)).1 more 64 text.toList (by omega) hb]
#print axioms read_exact
end LoomE4.Reader656
