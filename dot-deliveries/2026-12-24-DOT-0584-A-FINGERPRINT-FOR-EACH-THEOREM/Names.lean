import LoomE3
import Shelf
import Lean
open Lean Elab Command
elab "theorem_names" : command => do
  let env ← getEnv
  for (n,i) in env.constants.toList do
    if let .thmInfo _ := i then
      if n.getRoot == `LoomE3 then IO.println n
theorem_names
