import Lean
/- The reviewer's audit. lake env lean --run Trust.lean MODULE...
For every constant of the given modules: walk by hand through all constants its statement and its proof use, down to
Lean's own library, and list the axioms, unsafe/partial/opaque constants met. Then look at every constant of every
imported module that is not Lean's own (Init, Std, Lean) for implemented_by, extern, csimp, unsafe, and added axioms.
Prints one line for each theorem. Exit 1 on a finding. -/
open Lean

structure S where
  seen : NameSet := {}
  ax : NameSet := {}
  odd : NameSet := {}

partial def walk (env : Environment) (n : Name) : StateM S Unit := do
  if (← get).seen.contains n then return
  modify fun s => { s with seen := s.seen.insert n }
  let some c := env.find? n | modify fun s => { s with odd := s.odd.insert n }
  let go (e : Expr) : StateM S Unit := do for m in e.getUsedConstants do walk env m
  go c.type
  match c with
  | .axiomInfo _ => modify fun s => { s with ax := s.ax.insert n }
  | .defnInfo v => if v.safety != .safe then modify fun s => { s with odd := s.odd.insert n }
                   go v.value
  | .thmInfo v => go v.value
  | .opaqueInfo v => modify fun s => { s with odd := s.odd.insert n }; go v.value
  | .inductInfo v => for m in v.ctors do walk env m
  | .recInfo v => for m in v.all do walk env m
  | .ctorInfo v => walk env v.induct
  | .quotInfo _ => pure ()

unsafe def main (args : List String) : IO UInt32 := do
  enableInitializersExecution
  initSearchPath (← findSysroot)
  let mods := args.map String.toName
  let env ← importModules (mods.map fun m => { module := m }).toArray {} (loadExts := true)
  let own := [`Init, `Std, `Lean]
  let mut bad := 0
  let mut theorems := 0
  let mut core : NameSet := {}
  for m in mods do
    let some i := env.getModuleIdx? m | throw <| IO.userError s!"no module {m}"
    for n in env.header.moduleData[i.toNat]!.constNames do
      unless env.find? n matches some (.thmInfo _) do continue
      let (_, s) := (walk env n).run {}
      let extra := s.ax.toList.filter (· ∉ [``propext, ``Classical.choice, ``Quot.sound])
      -- Lean's own library has harmless opaque constants on the way; of the text and of Proved none may be
      let odd := s.odd.toList.filter fun m => match env.getModuleIdxFor? m with
        | some j => !own.any (·.isPrefixOf env.header.moduleNames[j.toNat]!)
        | none => true
      core := (s.odd.toList.filter (· ∉ odd)).foldl .insert core
      if !extra.isEmpty then
        bad := bad + 1; IO.println s!"FINDING {n}: axioms {extra}"
      if !odd.isEmpty then
        bad := bad + 1; IO.println s!"FINDING {n}: opaque or unsafe {odd}"
      if !n.isInternalDetail then
        theorems := theorems + 1
        IO.println s!"{n}: {s.ax.toList}, {s.seen.size} constants"
  IO.println s!"opaque constants of Lean's own library met on the way: {core.toList}"
  let mut looked := 0
  for (m, d) in env.header.moduleNames.zip env.header.moduleData do
    if own.any (·.isPrefixOf m) then continue
    looked := looked + 1
    for n in d.constNames do
      if (env.find? n matches some (.axiomInfo _)) then bad := bad + 1; IO.println s!"FINDING added axiom {n}"
      if (Lean.Compiler.getImplementedBy? env n).isSome then bad := bad + 1; IO.println s!"FINDING implemented_by {n}"
      if isExtern env n then bad := bad + 1; IO.println s!"FINDING extern {n}"
      if (env.find? n).any (·.isUnsafe) then bad := bad + 1; IO.println s!"FINDING unsafe {n}"
      if Lean.Compiler.hasCSimpAttribute env n then bad := bad + 1; IO.println s!"FINDING csimp {n}"
  IO.println s!"theorems {theorems}; modules outside Lean's own looked at {looked}; findings {bad}"
  return if bad == 0 && theorems > 0 then 0 else 1
