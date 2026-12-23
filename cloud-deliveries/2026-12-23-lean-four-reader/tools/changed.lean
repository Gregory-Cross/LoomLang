import LoomE3
import LoomE4
/- Which constants of edition 3 are another thing in edition 4? Run in E4 after `lake build LoomE3` there: lake env lean changed.lean
Every constant of LoomE3 is set beside that of the same name in LoomE4 with the comparison of Edition3/Real.lean (types and values, one step deep).
Then: which constants that the sentences on edition 3 speak of are neither the old text nor compared by Real.lean? -/
open Lean Elab Command Edition3Real
partial def plainNorm (env : Environment) (e : Expr) : Expr := e.replace fun
  | .const n ls => if helper n then match env.find? n with
      | some (.defnInfo d) => some (plainNorm env (d.value.instantiateLevelParams d.levelParams ls)) | _ => none
    else some (.const (n.replacePrefix `LoomE4 `LoomE3) ls)
  | .proj n i s => some (.proj (n.replacePrefix `LoomE4 `LoomE3) i (plainNorm env s))
  | .mdata _ e => some (plainNorm env e) | _ => none
run_cmd do
  let env ← getEnv
  let mut defs := #[]; let mut thms := #[]; let mut gone := #[]; let mut n := 0; let mut nt := 0
  for (m, d) in env.header.moduleNames.zip env.header.moduleData do
    if (`LoomE3).isPrefixOf m then for c in d.constNames do
      if c.isInternalDetail || helper c || prints c || !(`LoomE3).isPrefixOf c then continue
      let some x := env.find? c | continue
      let some y := env.find? (c.replacePrefix `LoomE3 `LoomE4) | gone := gone.push c; continue
      let f := fun (k : ConstantInfo) => plainNorm env (k.type.instantiateLevelParams k.levelParams (x.levelParams.map .param))
      if x matches .thmInfo _ then nt := nt + 1; if f x != f y then thms := thms.push c
      else
        n := n + 1
        let v := fun (k : ConstantInfo) => (k.value? (allowOpaque := true)).map fun t => plainNorm env (t.instantiateLevelParams k.levelParams (x.levelParams.map .param))
        if f x != f y || v x != v y then defs := defs.push c
  logInfo m!"{n} definitions, {defs.size} are something else in edition 4: {defs}"
  logInfo m!"{nt} theorems, {thms.size} have another statement: {thms}"
  logInfo m!"no counterpart: {gone}"
-- what Real.lean looks at: everything that Text.lean reaches
partial def reach (env : Environment) (todo : List Name) (seen : NameSet) : NameSet := match todo with
  | [] => seen
  | c :: rest => if seen.contains c || !ours c then reach env rest seen else match env.find? c with
    | none => reach env rest seen
    | some x => reach env ((x.type.getUsedConstants ++ (if x matches .thmInfo _ then #[] else ((x.value? (allowOpaque := true)).map (·.getUsedConstants)).getD #[])).toList ++ rest) (seen.insert c)
run_cmd do
  let env ← getEnv
  let looked := reach env (constantsOf env `LoomE4.Edition3.Text).toList {}
  for t in [`same_runs, `same_run, `same_entry, `same_record, `same_record_any_rule, `same_earlier_record, `same_literals, `same_names_in_order, `up_onto, `kth_forming_event] do
    let some x := env.find? (`LoomE4.Edition3 ++ t) | throwError "no {t}"
    let direct := x.type.getUsedConstants.filter fun c => ours c && !looked.contains c && !(`LoomE4.Edition3).isPrefixOf c
    logInfo m!"{t} speaks of these constants of today's text, which Real.lean doesn't look at: {direct}"
