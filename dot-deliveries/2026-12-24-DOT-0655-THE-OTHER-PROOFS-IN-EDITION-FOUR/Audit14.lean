import Carried.Audit06_07
import Carried.Table.Typed
open Lean Elab Command LoomE4
run_cmd do
  same "14-changing-table" TableShelf.program
#print axioms TableShelf.typedReturns
#print axioms TableShelf.typedAnyReturn
#print axioms TableShelf.whole_outside
#print axioms TableShelf.ordinaryReturned
#print axioms TableShelf.returned_iff
#print axioms TableShelf.store_then_look
#print axioms TableShelf.outside
#print axioms TableShelf.prices
open LoomE4.TableShelf in
example : Returns program (input 1 [([1],7),([3],5),([1],9)] [[1],[3],[0]]) (.nat 14) ⟨478,43⟩ := typedReturns 1 _ _ (by decide) (by decide)
