import Shelf.Code.CodeDistance
import Shelf.Planar.PlanarBridge
import Mine.Statement13
import Mine.Statement11
open Lean Elab Command
/-- All constants that a statement needs, definitions followed down to Lean's core; theorems, constructors, recursors and what Lean generates left out. -/
partial def go (env : Environment) (todo : List Name) (seen : NameSet) : NameSet := match todo with
  | [] => seen
  | n :: rest => if seen.contains n then go env rest seen else
    match env.getModuleIdxFor? n with
    | none => go env rest seen
    | some i =>
      let r := env.header.moduleNames[i.toNat]!.getRoot
      if r != `Shelf && r != `Mine && r != `LoomE3 then go env rest seen else
      let info := (env.find? n).get!
      let more := info.type.getUsedConstants.toList ++ (match info with
        | .defnInfo d => d.value.getUsedConstants.toList | .inductInfo d => d.ctors | _ => [])
      go env (more ++ rest) (seen.insert n)
run_cmd do
  let env ← getEnv
  for t in [`LoomE3.ShelfCode.code13_exactPairDistance, `LoomE3.ShelfPlanar.ordinaryYesCertificate, `Statement13.frozen13, `Statement11.frozen11] do
    let s := go env ((env.find? t).get!.type.getUsedConstants.toList) {}
    let mut byMod : Array (Name × Array Name) := #[]
    for n in s.toList do
      if n.isInternalDetail || (env.find? n).get! matches .ctorInfo _ | .recInfo _ | .thmInfo _ then continue
      if (n.getString! |>.startsWith "inst") || n.getString! == "casesOn" || n.getString! == "ctorIdx" || n.getString! == "noConfusionType" then continue
      let m := env.header.moduleNames[(env.getModuleIdxFor? n).get!.toNat]!
      byMod := match byMod.findIdx? (·.1 == m) with
        | some i => byMod.modify i fun (a, b) => (a, b.push n)
        | none => byMod.push (m, #[n])
    logInfo m!"{t}\n{(env.find? t).get!.type}\n{"\n".intercalate (byMod.toList.map fun (m, ns) => s!"  {m}: {ns.size}: {", ".intercalate ((ns.toList.map fun n => n.getString!).take 60)}")}"
