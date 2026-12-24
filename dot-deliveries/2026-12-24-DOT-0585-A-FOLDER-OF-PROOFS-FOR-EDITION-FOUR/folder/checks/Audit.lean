import Lean.Elab.Command
import Shelf4
open Lean Elab Command
def named : List Name := [
  `LoomE4.ShelfPrime.primeRun,`LoomE4.ShelfPrime.yes_iff_good,`LoomE4.ShelfPrime.accepts,
  `BothEditions.same_yes,`LoomE4.Pell576.smallestRun,`LoomE4.Pell576.positive_iff,
  `LoomE4.Pell576.acceptsAnswer,`LoomE4.Pell576.acceptsLeast,`PellBoth576.same_yes,
  `LoomE4.Pell576.price2,`LoomE4.Pell576.price3,`LoomE4.Pell576.price13,`LoomE4.ShelfPrime.returns7,
  `BothEditions.lower_lift,`BothEditions.lift_lower,`LoomE4.value_of_run,`LoomE4.returns_of_value]
run_cmd do
  let env ← getEnv
  let allowed := [``propext, ``Classical.choice, ``Quot.sound]
  for name in named do
    unless (env.find? name matches some (.thmInfo _)) do throwError "missing theorem {name}"
  let mut count := 0
  let mut own := 0
  for (name, info) in env.constants.toList do
    let some i := env.getModuleIdxFor? name | continue
    let root := env.header.moduleNames[i.toNat]!.getRoot
    if root == `Shelf4 || root == `Shelf || root == `LoomE3 || root == `LoomE4 then
      if info matches .axiomInfo _ then throwError "added axiom {name}"
      let bad := (← collectAxioms name).filter (!allowed.contains ·)
      if !bad.isEmpty then throwError "{name} rests on {bad}"
      if info matches .thmInfo _ then
        count := count + 1
        if root == `Shelf4 then own := own + 1
  logInfo m!"axioms: {own} shelf4 theorems, {count} total dependency theorems, only {allowed}"
