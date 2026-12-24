import LoomE3.Names.Old
import LoomE3.Names.Paid
import LoomE3.Admission
import LoomE4.Edition3.Text
import LoomE4.Names.Old
import LoomE4.Names.Paid
/-
`Text.lean` is edition 3. This file has the library `LoomE3` itself, as Lean builds it from `../E3`, beside the definitions that
`Text.lean` read from its files, and compares them as terms of Lean's kernel: every definition of `LoomE4.Edition3`, and everything of
today's text that they reach, is the definition of the same name in `LoomE3`, once `LoomE4.Edition3` and `LoomE4` are read as `LoomE3`.
And nothing of its programs, prices and runs is missing. So each theorem on `Edition3` is one on `LoomE3`, but for these names.
If this fails, the file doesn't build. The method is that of `tools/Frozen.lean` of claude/cloud-2026-12-23-larger-in-lean.
-/
open Lean Elab Command

namespace Edition3Real

/-- The name in `LoomE3`. There the run with names stands in `LoomE3.Names`; here it doesn't, since the two have no name in common. -/
def old (env : Environment) (n : Name) : Name :=
  let a := n.replacePrefix `LoomE4.Edition3 `LoomE3
  if a == n then n.replacePrefix `LoomE4 `LoomE3 else
  if env.contains a then a else n.replacePrefix `LoomE4.Edition3 `LoomE3.Names

/-- Lean gives a `match` a helper with a number of its own, which may differ between two texts. So a helper is replaced by what it is. -/
def helper : Name → Bool
  | .str _ s => s.startsWith "match_" || s.startsWith "_sparseCasesOn_"
  | _ => false

/-- The names of `LoomE3`, helpers opened, marks dropped. -/
partial def norm (env : Environment) (e : Expr) : Expr := e.replace fun
  | .const n ls => if helper n then match env.find? n with
      | some (.defnInfo d) => some (norm env (d.value.instantiateLevelParams d.levelParams ls))
      | _ => none
    else some (.const (old env n) ls)
  | .proj n i s => some (.proj (old env n) i (norm env s))
  | .mdata _ e => some (norm env e)
  | _ => none

def ours (n : Name) : Bool := (`LoomE4).isPrefixOf n
/-- `deriving Repr` writes the name of the namespace into what it prints. -/
def prints (n : Name) : Bool := (n.toString.splitOn "instRepr").length > 1

def same (env : Environment) (x y : ConstantInfo) : Bool :=
  let f := fun e => norm env (e.instantiateLevelParams x.levelParams (y.levelParams.map .param))
  f x.type == norm env y.type && match x, y with
    | .inductInfo a, .inductInfo b => a.ctors.map (old env) == b.ctors && a.numParams == b.numParams
    | .ctorInfo a, .ctorInfo b => a.cidx == b.cidx && a.numFields == b.numFields
    | .recInfo a, .recInfo b => a.rules.map (f ·.rhs) == b.rules.map (norm env ·.rhs)
    | x, y => (x.value? (allowOpaque := true)).map f == (y.value? (allowOpaque := true)).map (norm env)

/-- The constants that a module declares. -/
def constantsOf (env : Environment) (m : Name) : Array Name :=
  match env.getModuleIdx? m with
  | some i => env.header.moduleData[i.toNat]!.constNames
  | none => #[]

run_cmd do
  let env ← getEnv
  -- and what the sentences of `Record.lean` say of edition 3 with words of today's text: the two rules for names, the names of a document, and what a value costs
  let spoken := [`LoomE4.Names.newRule, `LoomE4.Names.oldRule, `LoomE4.Names.Catalogue.table, `LoomE4.Names.Catalogue.keys, `LoomE4.Names.inB, `LoomE4.Names.Key.cost]
  for c in spoken do unless env.contains c do throwError "no {c}"
  let mut todo := (constantsOf env `LoomE4.Edition3.Text).toList ++ spoken
  let mut seen : NameSet := {}
  let mut reached : NameSet := {}
  let mut read := 0
  let mut shared := 0
  let mut passed : Array Name := #[]     -- what isn't compared; it is said below
  let mut made : Array Name := #[]
  while true do
    let c :: rest := todo | break
    todo := rest
    if seen.contains c || helper c || !ours c then continue
    seen := seen.insert c
    let some x := env.find? c | continue
    let some y := env.find? (old env c) | if c.isInternalDetail then do passed := passed.push c; continue else throwError "not in LoomE3: {c}"
    reached := reached.insert y.name
    if prints c then do passed := passed.push c; continue
    unless same env x y do throwError "{c} is not {y.name}"
    if (`LoomE4.Edition3).isPrefixOf c then read := read + 1 else shared := shared + 1
    if !(x matches .thmInfo _) then
      todo := (x.type.getUsedConstants ++ ((x.value? (allowOpaque := true)).map (·.getUsedConstants)).getD #[]).toList ++ todo
  for m in [`LoomE3.Program, `LoomE3.Price, `LoomE3.Run] do
    for c in constantsOf env m do
      if !(`LoomE3).isPrefixOf c || c.isInternalDetail || helper c || reached.contains c then continue
      if let some x := env.find? c then
        -- what Lean makes by itself stands under the name of a type or a definition, or is an instance; those that are used were compared
        let derived := reached.contains c.getPrefix || c.components.any fun n => n.toString.startsWith "inst"
        if !(x matches .thmInfo _) && !derived then throwError "missing in LoomE4.Edition3: {c}"
        if !(x matches .thmInfo _) then made := made.push c
  if read < 100 || shared < 50 then throwError "too little was compared: {read} and {shared}"
  logInfo m!"edition 3: {read} constants read from its files and {shared} shared ones are those of LoomE3"
  let types := (passed.filter (·.getString! == "repr")).map fun n => (n.getPrefix.getString!.drop "instRepr".length).toString
  logInfo m!"not compared, what prints a value of the types {types.qsort (· < ·)}, and besides: {passed.filter fun n => !prints n}"
  logInfo m!"in Program, Price and Run of LoomE3, made by Lean and used by nothing here: {made.size}, by the ends of their names: {
    (made.foldl (init := #[]) fun (l : Array String) n => if l.contains n.getString! then l else l.push n.getString!).qsort (· < ·)}"

end Edition3Real
