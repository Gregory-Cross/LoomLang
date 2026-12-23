import LoomE3.Total
import Shelf10
open LoomE3
set_option maxRecDepth 100000
set_option maxHeartbeats 8000000

def inp (x y : Nat) : Value :=
  .tuple [.nat 2,.nat x,.nat y,.nat 0,.nat 1,.tuple [.tuple [.nat 1,.nat 1,.nat 2]]]
def main : IO Unit := do
  for (x,y) in [(3,2),(17,12)] do
    let o := runFor Shelf10.shelf none 100000 (start (inp x y) ⟨1000000,1000000⟩)
    IO.println s!"{x}, {y}: {reprStr (o.map fun v => (v.result, total v.trace))}"
