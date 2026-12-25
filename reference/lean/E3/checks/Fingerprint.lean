import Lean
/-
Run by checks/fingerprints.py: `lean --run Fingerprint.lean MODULE,MODULE... THEOREM...` writes what the kernel holds of each theorem's statement and of
everything under it, down to Lean's core. One line for each declaration: its code, its name, whether it is this repository's, its text, and the
codes of what it names. Of a theorem only the statement counts, not the proof. Left out: names of bound variables, notes of the elaborator,
and the heights of definitions, which mean nothing. What can't be written stops the program. So does an axiom that isn't one of Lean's three, under
any theorem or definition of the folders, private ones included. The last line is the number of theorems in the first module's folder.

This file imports Lean alone and reads the module as data. If it imported the module, an instance there, for `BEq Name` say, could blind it.
-/
open Lean

/-- Each part with its length in front, so that no two lists read alike. -/
def seq (tag : String) (xs : List String) : String :=
  tag ++ toString xs.length ++ ":" ++ String.join (xs.map fun s => toString s.utf8ByteSize ++ ":" ++ s)
partial def nameCode : Name → String
  | .anonymous => "A"
  | .str p s => seq "S" [nameCode p, s]
  | .num p n => seq "N" [nameCode p, toString n]
def names (xs : List Name) := seq "names" (xs.map nameCode)
def ns (xs : List Nat) := seq "nats" (xs.map toString)
def bs (xs : List Bool) := seq "bools" (xs.map toString)
def binder : BinderInfo → String
  | .default => "explicit" | .implicit => "implicit"
  | .strictImplicit => "strict" | .instImplicit => "instance"
partial def lvl (params : List Name) : Level → Except String String
  | .zero => pure "0"
  | .succ a => do pure (seq "succ" [← lvl params a])
  | .max a b => do pure (seq "max" [← lvl params a, ← lvl params b])
  | .imax a b => do pure (seq "imax" [← lvl params a, ← lvl params b])
  | .param p => if params.contains p then pure (seq "param" [toString (params.idxOf p)]) else throw "unbound universe"
  | .mvar _ => throw "universe metavariable"

partial def expr (ps : List Name) : Expr → Except String String
  | .bvar k => pure (seq "bound" [toString k])
  | .fvar _ => throw "free variable"
  | .mvar _ => throw "expression metavariable"
  | .sort u => do pure (seq "sort" [← lvl ps u])
  | .const n us => do pure (seq "constant" (nameCode n :: (← us.mapM (lvl ps))))
  | .app f a => do pure (seq "app" [← expr ps f, ← expr ps a])
  | .lam _ t b i => do pure (seq "lambda" [binder i, ← expr ps t, ← expr ps b])
  | .forallE _ t b i => do pure (seq "forall" [binder i, ← expr ps t, ← expr ps b])
  | .letE _ t v b nd => do pure (seq "let" [toString nd, ← expr ps t, ← expr ps v, ← expr ps b])
  | .lit (.natVal n) => pure (seq "nat" [toString n])
  | .lit (.strVal s) => pure (seq "str" [s])
  | .mdata _ e => expr ps e
  | .proj n i e => do pure (seq "proj" [nameCode n, toString i, ← expr ps e])

partial def refs (e : Expr) (a : Std.HashSet Name) : Std.HashSet Name :=
  match e with
  | .const n _ => a.insert n
  | .proj n _ x => refs x (a.insert n)
  | .app f x => refs x (refs f a)
  | .lam _ t x _ | .forallE _ t x _ => refs x (refs t a)
  | .letE _ t v x _ => refs x (refs v (refs t a))
  | .mdata _ x => refs x a
  | _ => a

def hint : ReducibilityHints → String
  | .opaque => "opaque" | .abbrev => "abbrev" | .regular _ => "regular"
def safety : DefinitionSafety → String
  | .safe => "safe" | .unsafe => "unsafe" | .partial => "partial"
def quotKind : QuotKind → String
  | .type => "type" | .ctor => "ctor" | .lift => "lift" | .ind => "ind"

def record (i : ConstantInfo) : Except String (String × List Name) := do
  let ps := i.levelParams
  let mut es := [i.type]
  let mut more := []
  let k ← match i with
    | .axiomInfo d => pure (seq "axiom" [toString d.isUnsafe])
    | .thmInfo _ => pure "theorem"
    | .defnInfo d =>
      es := es ++ [d.value]; more := d.all
      pure (seq "definition" [hint d.hints, safety d.safety, names d.all])
    | .opaqueInfo d =>
      es := es ++ [d.value]; more := d.all
      pure (seq "opaque" [toString d.isUnsafe, names d.all])
    | .inductInfo d =>
      more := d.all ++ d.ctors
      pure (seq "inductive" [ns [d.numParams,d.numIndices,d.numNested],
        bs [d.isRec,d.isUnsafe,d.isReflexive], names d.all,names d.ctors])
    | .ctorInfo d =>
      more := [d.induct]
      pure (seq "constructor" [nameCode d.induct, ns [d.cidx,d.numParams,d.numFields],toString d.isUnsafe])
    | .recInfo d =>
      more := d.all ++ d.rules.map (·.ctor); es := es ++ d.rules.map (·.rhs)
      pure (seq "recursor" [names d.all,ns [d.numParams,d.numIndices,d.numMotives,d.numMinors],
        bs [d.k,d.isUnsafe],seq "rules" (d.rules.map fun r => seq "rule" [nameCode r.ctor,toString r.nfields])])
    | .quotInfo d => pure (seq "quotient" [quotKind d.kind])
  let body ← es.mapM (expr ps)
  let rs := (es.foldl (fun a e => refs e a) ({} : Std.HashSet Name)).toList ++ more
  pure (seq "decl" ([nameCode i.name,toString ps.length,k] ++ body), rs)

def main (args : List String) : IO Unit := do
  let modules :: roots := args | throw (IO.userError "MODULE,MODULE... THEOREM...")
  let modules := (modules.splitOn ",").map String.toName
  let roots := roots.map String.toName
  initSearchPath (← findSysroot)
  let env ← importModules (modules.map fun module => { module }).toArray {}
  for n in roots do
    unless env.find? n matches some (.thmInfo _) do throw (IO.userError s!"no theorem {n}")
  let rootOf (n : Name) := (env.getModuleIdxFor? n).map fun k => env.header.moduleNames[k.toNat]!.getRoot
  let own (n : Name) := (rootOf n).any (![`Init, `Std, `Lean].contains ·)
  -- File by file: if one file has an axiom and another a theorem of the same name, Lean keeps the theorem, and two such files can prove each other's.
  for m in env.header.moduleNames, d in env.header.moduleData do
    unless [`Init, `Std, `Lean].contains m.getRoot do
      unless [`LoomE3, `LoomE4, `Borrow, `Shelf, `Shelf4].contains m.getRoot do throw (IO.userError s!"the file {m} belongs to no folder that is checked")
      for i in d.constants do
        if i matches .axiomInfo _ then throw (IO.userError s!"the file {m} has the axiom {i.name}")
  let mut count := 0
  let mut clean : Std.HashSet Name := {}
  for (n, i) in env.constants.toList do
    unless own n do continue
    if i matches .thmInfo _ && rootOf n == some modules.head!.getRoot then count := count + 1
    let mut below := [n]
    while true do
      let m :: rest := below | break
      below := rest
      if clean.contains m then continue
      clean := clean.insert m
      let some j := env.find? m | continue
      if j matches .axiomInfo _ && ![``propext, ``Classical.choice, ``Quot.sound].contains m then throw (IO.userError s!"{n} rests on the axiom {m}")
      below := j.getUsedConstantsAsSet.toList ++ below
  let mut todo := roots
  let mut seen : Std.HashSet Name := {}
  while true do
    let n :: rest := todo | break
    todo := rest
    if seen.contains n then continue
    seen := seen.insert n
    let some i := env.find? n | throw (IO.userError s!"missing: {n}")
    let (text, under) ← IO.ofExcept ((record i).mapError fun e => s!"{n}: {e}")
    IO.println (Json.arr #[nameCode n, n.toString, own n, text, toJson (under.map nameCode)]).compress
    todo := under ++ todo
  IO.println count
