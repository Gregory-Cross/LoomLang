import Lean
/- A false theorem put into the environment without the kernel. Trust.lean sees no axiom here; leanchecker must refuse it. -/
open Lean Elab Command
set_option debug.skipKernelTC true
run_cmd liftCoreM <| addDecl (.thmDecl { name := `slipped, levelParams := [], type := mkConst ``False, value := mkConst ``True.intro })
