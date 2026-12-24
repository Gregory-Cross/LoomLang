import Lean
import Fixtures
open Lean Elab Command
run_cmd do
  let env ← getEnv
  for n in [`F11.claim,`F21.claim,`F31.claim,`F41.claim,`F51.claim] do
    let some (.thmInfo d) := env.find? n | throwError "missing {n}"
    IO.println s!"{n} type {d.type.hash} proof {d.value.hash}"
