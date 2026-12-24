import Network.Pins
open Lean Elab Command
/- Which declarations of Network.* no root uses, through any chain of constants. -/
def roots : List Name := [`LoomE4.Network.check_run_sound, `LoomE4.Network.typed_returns, `LoomE4.Network.malformed_no_claim, `LoomE4.Network.zeroOne,
  `LoomE4.Network.admitted600, `LoomE4.Network.screened600, `LoomE4.Network.admitted, `LoomE4.Network.screened]
run_cmd do
  let env ← getEnv
  let ours := env.constants.map₁.toList.filterMap fun (n, i) => do
    let k ← env.getModuleIdxFor? n
    if (`Network).isPrefixOf env.header.moduleNames[k.toNat]! then some (n, i, env.header.moduleNames[k.toNat]!) else none
  let table : Std.HashMap Name ConstantInfo := Std.HashMap.ofList (ours.map fun (n, i, _) => (n, i))
  let mut todo := roots ++ (ours.filter fun (_, _, m) => m == `Network.Pins).map (·.1)
  let mut seen : NameSet := {}
  while true do
    match todo with
    | [] => break
    | n :: r =>
      todo := r
      if seen.contains n then continue
      seen := seen.insert n
      if let some i := table[n]? then
        todo := i.getUsedConstantsAsSet.toList ++ todo
        if let .inductInfo v := i then todo := v.ctors ++ todo
  let mut dead := #[]
  let mut count := 0
  for (n, _, m) in ours do
    if (← findDeclarationRanges? n).isSome && !(n matches .str _ "match_1") then
      count := count + 1
      if !seen.contains n then dead := dead.push s!"{m} {n}"
  IO.println s!"declarations {count}, not reached {dead.size}\n{"\n".intercalate (dead.qsort (· < ·)).toList}"
