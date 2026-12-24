import NetControls623
import SievePrimePrice623
import SieveGraph623
import Lean.Elab.Command
open Lean Elab Command LoomE4
example (v:Value):∃ w,(Network.rawExact v).1=.returned w ∧ Returns Network.program v w (Network.rawPrice v) :=
 Network.raw_exact v
example (n:Nat)(cs:List Network.Cmp)(hv:Network.valid n cs): ∃ w,Returns Network.program (Network.question n cs) w (Network.price n cs hv) :=
 Network.exact_typed n cs hv
example (v:Value):Returns CountGenerated.program v (SievePrice623.result v) (SievePrice623.price v) :=
 SievePrice623.whole v
run_cmd do
 let env ← getEnv
 let allowed := [``propext,``Classical.choice,``Quot.sound]
 let mut count:=0
 for (nm,info) in env.constants.toList do
  let some idx:=env.getModuleIdxFor? nm | continue
  let root:=env.header.moduleNames[idx.toNat]!.getRoot
  if [`LoomE4,`Shelf4,`Shelf,`CountCompat623,`CostRun623,`NetPrice623,`NetControls623,`SieveGraph623,`SievePrice623,`SievePrimePrice623].contains root then
   if info matches .axiomInfo _ then throwError "unexpected assumption {nm}"
   let bad:=(←collectAxioms nm).filter (!allowed.contains ·)
   if !bad.isEmpty then throwError "{nm}: {bad}"
   if info matches .thmInfo _ then count:=count+1
 logInfo m!"audited {count} theorem declarations, only {allowed}"
