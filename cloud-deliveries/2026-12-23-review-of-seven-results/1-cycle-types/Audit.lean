import Lean
/-! Reads the built modules as data, lists every constant they add, looks for shortcuts,
then sends the constants of each module again to the kernel, on top of the modules it imports.
usage: LEAN_PATH=<olean folder> lean --run Audit.lean MODULE          (list and axiom walk)
       LEAN_PATH=<olean folder> lean --run Audit.lean MODULE replay   (replay this one module) -/
open Lean

def userWords := ["sorryAx","ofReduceBool","ofReduceNat","trustCompiler"]

unsafe def main (args : List String) : IO UInt32 := do
  initSearchPath (((← IO.appPath).parent.bind (·.parent)).get!)
  let target := args.headD "FullProof" |>.toName
  if args.contains "replay" then
    let (d, _) ← readModuleData (← findOLean target)
    let base ← importModules d.imports {}
    let mut m : Std.HashMap Name ConstantInfo := {}
    for c in d.constants do m := m.insert c.name c
    let env' ← base.replay m
    let missing := m.toList.filter fun (n,c) => !c.isUnsafe && !c.isPartial && !env'.contains n
    IO.println s!"replayed {target} {m.size} missing {missing.length}"
    return if missing.isEmpty then 0 else 1
  let env ← importModules #[{module := target}] {}
  let mods := env.header.moduleNames
  let mut own : Std.HashMap Name ConstantInfo := {}
  let mut nm := 0
  let mut outside : List Name := []
  let isLib (m : Name) := m.getRoot == `Init || m.getRoot == `Std || m.getRoot == `Lean
  for i in [0:mods.size] do
    unless isLib mods[i]! do
      nm := nm + 1
      let d := env.header.moduleData[i]!
      for c in d.constants do own := own.insert c.name c
      for c in d.constants do
        let u := (privateToUserName? c.name).getD c.name
        unless c.isUnsafe || (`Construct).isPrefixOf u || (`SignedOrder).isPrefixOf u || (`Own).isPrefixOf u do
          outside := c.name :: outside
      -- entries that could change parsing, printing, elaboration, instances or attributes
      for (ext, es) in d.entries do
        if es.size > 0 && [`Lean.Parser.parserExtension,`Lean.Elab.macroAttribute,`Lean.Elab.Term.termElabAttribute,
           `Lean.Elab.Tactic.tacticElabAttribute,`Lean.Elab.Command.commandElabAttribute,`Lean.Compiler.implementedByAttr,
           `Lean.externAttr,`Lean.Meta.instanceExtension,`Lean.Meta.simpExtension,`Lean.Compiler.CSimp.ext,`Lean.csimpExt,
           `Lean.reducibilityAttrs,`Lean.reducibilityCore,`Lean.reducibilityExtra,`Lean.unificationHintExtension, `Lean.Elab.InfoTree, `Lean.regularInitAttr,`Lean.classExtension].contains ext then
          IO.println s!"  entries {ext} {es.size} in {mods[i]!}"
  let mut k : Std.HashMap String Nat := {}
  let mut bad := 0
  let mut gen := 0
  for (n, c) in own.toList do
    let kind := match c with
      | .axiomInfo _ => "axiom" | .defnInfo _ => "definition" | .thmInfo _ => "theorem"
      | .opaqueInfo _ => "opaque" | .quotInfo _ => "quot" | .inductInfo _ => "inductive"
      | .ctorInfo _ => "constructor" | .recInfo _ => "recursor"
    -- Compiled code is stored as `unsafe` constants beside each definition. The kernel lets no
    -- ordinary constant use one, and the replay below leaves them out, so they are only counted.
    if c.isUnsafe || (c.isPartial && n.toString.endsWith "_unsafe_rec") then gen := gen + 1; continue
    if c.isPartial then IO.println s!"PARTIAL {n}"; bad := bad + 1
    k := k.insert kind (k.getD kind 0 + 1)
    if kind == "axiom" || kind == "opaque" then IO.println s!"{kind} {n}"; bad := bad + 1
    let used := c.getUsedConstantsAsSet
    for u in used.toList do
      if userWords.any (fun w => u.toString.endsWith w) then IO.println s!"{n} uses {u}"; bad := bad + 1
  IO.println s!"modules {nm}; constants {own.size}; {k.toList}; unsafe (compiled code), left out {gen}"
  IO.println s!"outside the namespaces: {outside}"
  let mut seen : NameSet := {}
  let mut todo := [if own.contains `Own.statement then `Own.statement else `Construct.cycle_type_equal_stat]
  let mut ax : List Name := []
  while !todo.isEmpty do
    let n := todo.head!; todo := todo.tail!
    unless seen.contains n do
      seen := seen.insert n
      if let some c := env.find? n then
        if let .axiomInfo _ := c then ax := n :: ax
        todo := c.getUsedConstantsAsSet.toList ++ todo
  IO.println s!"axioms reached, by my own walk: {ax}; constants reached {seen.size}"
  return if bad == 0 then 0 else 1
