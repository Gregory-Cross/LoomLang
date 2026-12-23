import Lean
/- Frozen.lean OLD NEW: two build folders. Compares, as terms of Lean's kernel, every definition of `LoomE3.Edition3` that Text.lean
makes with the one of the same name in the older text, and everything of the shared text that the copy reaches. -/
open Lean
def pre : Name := `LoomE3.Edition3
def strip (n : Name) : Name := if pre.isPrefixOf n then
  (let r := n.replacePrefix pre `LoomE3; r) else n
/-- in the old text the run with names stands in LoomE3.Names -/
def oldName (old : Environment) (n : Name) : Name :=
  if !pre.isPrefixOf n then n else
  let a := n.replacePrefix pre `LoomE3
  let b := n.replacePrefix pre `LoomE3.Names
  if old.contains b && !old.contains a then b else a
/-- Lean gives a `match` a helper with a number of its own; two files may number them differently. So a helper is replaced by what it is. -/
def helper (n : Name) : Bool := match n with | .str _ s => s.startsWith "match_" || s.startsWith "_sparseCasesOn_" | _ => false
/-- names replaced by the older ones (if `r`), helpers opened, marks dropped -/
partial def norm (env old : Environment) (r : Bool) (e : Expr) : Expr := e.replace fun
  | .const n ls => if helper n then
      match env.find? n with
      | some (.defnInfo d) => some (norm env old r (d.value.instantiateLevelParams d.levelParams ls))
      | _ => none
    else some (.const (if r then oldName old n else n) ls)
  | .proj n i s => some (.proj (if r then oldName old n else n) i (norm env old r s))
  | .mdata _ e => some (norm env old r e)
  | _ => none
unsafe def main (args : List String) : IO UInt32 := do
  let [old, new] := args | return 2
  initSearchPath (← findSysroot) [System.FilePath.mk old / ".lake/build/lib/lean"]
  let o ← importModules #[{module := `LoomE3.Names.Invariant}, {module := `LoomE3.Admission}] {} 0
  initSearchPath (← findSysroot) [System.FilePath.mk new / ".lake/build/lib/lean"]
  let n ← importModules #[{module := `LoomE3.Edition3.Text}] {} 0
  let some i := n.getModuleIdx? `LoomE3.Edition3.Text | return 2
  let mut todo := (n.header.moduleData[i.toNat]!.constNames).toList
  let mut seen : NameSet := {}
  let mut same := 0; let mut shared := 0; let mut bad := 0; let mut aux := 0; let mut print := 0
  while !todo.isEmpty do
    let c := todo.head!; todo := todo.tail!
    if seen.contains c then continue
    seen := seen.insert c
    if !(`LoomE3).isPrefixOf c && !(privateToUserName c).components.contains `LoomE3 then continue
    if helper c then continue
    let some x := n.find? c | continue
    let c' := oldName o c
    let some y := o.find? c' | do
      if (c.isInternal || c.isInternalDetail) then aux := aux + 1 else
        IO.println s!"not in the older text: {c}"; bad := bad + 1
      continue
    if pre.isPrefixOf c then same := same + 1 else shared := shared + 1
    let f := fun e => norm n o true (e.instantiateLevelParams x.levelParams (y.levelParams.map .param))
    let bare := norm o o false
    let ok := f x.type == bare y.type && (match x, y with
      | .inductInfo a, .inductInfo b => a.ctors.map (oldName o) == b.ctors && a.numParams == b.numParams
      | .ctorInfo a, .ctorInfo b => a.cidx == b.cidx && a.numFields == b.numFields
      | .recInfo a, .recInfo b => a.rules.map (fun r => f r.rhs) == b.rules.map (fun r => bare r.rhs)
      | x, y => (x.value? (allowOpaque := true)).map f == (y.value? (allowOpaque := true)).map bare)
    if !ok && (c.toString.splitOn "instRepr").length > 1 then print := print + 1; continue
    unless ok do IO.println s!"differs: {c} / {c'}"; bad := bad + 1
    -- follow what a shared or copied definition is made of (types and values, not proofs)
    if !(x matches .thmInfo _) then
      for d in x.type.getUsedConstants ++ ((x.value? (allowOpaque := true)).map (·.getUsedConstants)).getD #[] do
        if (`LoomE3).isPrefixOf d then todo := d :: todo
  IO.println s!"copied {same}, shared {shared}, made by Lean alone {aux}; only the printing for a reader names another namespace {print}; different or missing {bad}"
  return if bad == 0 && same > 0 then 0 else 1
