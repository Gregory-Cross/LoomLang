import Lean.Elab.Command
import Shelf4.Flow.Examples
open Lean Elab Command LoomE4 Flow16 FlowGenerated LoomE4.FlowShelf
def targets : List Name := [`Flow16.certificate_optimal,`Flow16.digit_eq,`LoomE4.FlowShelf.valueYes,`LoomE4.FlowShelf.ordinaryYes,`LoomE4.FlowShelf.sample_returns,`LoomE4.FlowShelf.cycle_returns]
run_cmd do
 let env ← getEnv
 let allowed := [``propext,``Classical.choice,``Quot.sound]
 for name in targets do
  unless (env.find? name matches some (.thmInfo _)) do throwError "missing theorem {name}"
 let mut count:=0
 for (name,info) in env.constants.toList do
  let some i:=env.getModuleIdxFor? name | continue
  let mod:=env.header.moduleNames[i.toNat]!
  if mod.getRoot==`Shelf4 || mod.getRoot==`LoomE4 then
   if info matches .axiomInfo _ then throwError "added axiom {name}"
   let bad:=(← collectAxioms name).filter (!allowed.contains ·)
   if !bad.isEmpty then throwError "{name} rests on {bad}"
   if mod.toString.startsWith "Shelf4.Flow." && (info matches .thmInfo _) then count:=count+1
 logInfo m!"Flow theorems: {count}; standard axioms only."
example {x σ k o}(h:Runs program σ x k o)(hr:o.result=.returned (.nat 1)) :
 ∃ n s t c v:Nat,∃ es:List Edge,
 x=input n s t es c v ∧ CertGood n s t es c v ∧ Optimal n s t v es := ordinaryYes h hr
example : ∃ p, Returns program (input 4 0 3 cycleEdges 3 3) (.nat 1) p := cycle_returns
