import Lean.Elab.Command
import Lean.Compiler.ImplementedByAttr
import Shelf
/- What in the folder's proof files could change how the audit reads its statements: instances, own readers of syntax, replaced code. -/
open Lean Elab Command
run_cmd do
  let env ← getEnv
  let mine (n : Name) := match env.getModuleIdxFor? n with
    | some i => env.header.moduleNames[i.toNat]!.getRoot == `Shelf
    | none => false
  for (n, i) in env.constants.toList do
    if mine n then
      if (← liftCoreM <| Meta.isInstance n) then logInfo m!"instance {n} : {i.type}"
      if (Lean.Compiler.getImplementedBy? env n).isSome then logInfo m!"implemented_by {n}"
      if Lean.isExtern env n then logInfo m!"extern {n}"
      let t := i.type.getForallBody
      if t.getAppFn.constName? matches some ``Macro | some ``CommandElab | some ``Term.TermElab | some ``Tactic.Tactic | some ``Lean.ParserDescr | some ``Lean.TrailingParserDescr
        | some ``PrettyPrinter.Unexpander then logInfo m!"syntax {n} : {t}"
