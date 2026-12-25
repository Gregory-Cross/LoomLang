import Lean
open Lean
unsafe def main (a : List String) : IO Unit := do
  initSearchPath (← findSysroot)
  let env ← importModules (a.map fun m => { module := m.toName }).toArray {} 0
  for (n, i) in env.constants.toList do
    if (`LoomE3).isPrefixOf n || (`LoomE4).isPrefixOf n || (`Shelf).isPrefixOf n || (`Shelf4).isPrefixOf n then
      if !n.isInternal then IO.println s!"{if i matches .thmInfo _ then "T" else "D"} {n}"
