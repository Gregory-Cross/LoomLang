import LoomE4
/- Of which constants of today's text do the sentences in Edition3/ speak that Real.lean, mended, doesn't compare with LoomE3?
And which theorems written by hand does check 7 not list? Run in E4: lake env lean spoken.lean -/
open Lean Elab Command Edition3Real
partial def reach (env : Environment) (todo : List Name) (seen : NameSet) : NameSet := match todo with
  | [] => seen
  | c :: rest => if seen.contains c || !ours c then reach env rest seen else match env.find? c with
    | none => reach env rest seen
    | some x => reach env ((x.type.getUsedConstants ++ (if x matches .thmInfo _ then #[] else ((x.value? (allowOpaque := true)).map (·.getUsedConstants)).getD #[])).toList ++ rest) (seen.insert c)
run_cmd do
  let env ← getEnv
  let spoken := [`LoomE4.Names.newRule, `LoomE4.Names.oldRule, `LoomE4.Names.Catalogue.table, `LoomE4.Names.Catalogue.keys, `LoomE4.Names.inB]
  let looked := reach env ((constantsOf env `LoomE4.Edition3.Text).toList ++ spoken) {}
  let mut out : NameSet := {}
  for m in [`LoomE4.Edition3.Same, `LoomE4.Edition3.Entry, `LoomE4.Edition3.Record] do for t in constantsOf env m do
    if let some (.thmInfo x) := env.find? t then if !t.isInternalDetail then
      for c in x.type.getUsedConstants do
        if ours c && !looked.contains c && !(`LoomE4.Edition3).isPrefixOf c then out := out.insert c
  logInfo m!"not compared: {out.toList}"
  let listed ← IO.FS.lines "checks/statements.txt"
  let names := listed.map fun l => (l.splitOn " ").head!
  let mut lost := #[]
  for (n, i) in env.constants.map₁.toList do
    if (i matches .thmInfo _) && (`LoomE4).isPrefixOf n && !n.isInternalDetail && !names.contains n.toString then
      if (← liftCoreM <| findDeclarationRanges? n).isSome && !(n matches .str _ "injEq") then lost := lost.push n
  logInfo m!"with a place in a file, not in statements.txt: {lost}"
