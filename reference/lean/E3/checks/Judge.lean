import Lean
/-
The judge. judge.py runs it with the text that Export.lean makes of the compiled files. It loads Lean's own library and nothing else, and gives Lean's kernel each declaration of the text, one after the other. `put` is the only place where a declaration comes in, and
it comes in only if the kernel has checked it on top of those before. So a theorem that stands here at the end follows from Lean's rules and the axioms under it,
whatever the text said and whoever wrote it. The axioms are looked for in what the kernel holds, at once: only Lean's three may be there.

Then, for each theorem asked for, one line for each declaration under its statement, down to Lean's core, as the kernel holds it: its code, its name,
whether it is this repository's, its text, and the codes of what it names. Of a theorem only the statement counts, not the proof. Left out: names of bound
variables and the heights of definitions, which mean nothing. The last line is the number of theorems that the kernel took.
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

structure State where
  env : Kernel.Environment
  library : Std.HashMap Name ConstantInfo        -- Lean's own, read but not yet believed
  names : Array Name := #[.anonymous]
  levels : Array Level := #[]
  terms : Array Expr := #[]
  clean : Std.HashSet Name := {}
  theorems : Nat := 0
abbrev J := StateRefT State IO

def stop {α : Type} (s : String) : IO α := throw (IO.userError s)
def three := [``propext, ``Classical.choice, ``Quot.sound]

/-- These declarations of Lean's library and all under them, through the kernel like ours, unless they are there already. -/
def fetch (wanted : List Name) : J Unit := do
  let s ← get
  let mut new : Std.HashMap Name ConstantInfo := {}
  let mut below := wanted
  while true do
    let m :: rest := below | break
    below := rest
    if new.contains m || (s.env.find? m).isSome then continue
    let some i := s.library[m]? | continue
    new := new.insert m i
    below := (match i with | .inductInfo d => d.all ++ d.ctors ++ d.all.map (·.str "rec") | .ctorInfo d => [d.induct] | .quotInfo _ => [``Eq] | _ => []) ++ i.getUsedConstantsAsSet.toList ++ below
  unless new.isEmpty do
    let env ← s.env.replay new
    modify fun s => { s with env }

def named : Declaration → List Name
  | .inductDecl _ _ ts _ => ts.flatMap fun t => t.name :: t.ctors.map (·.name)
  | d => d.getNames
def parts : Declaration → List Expr
  | .defnDecl d => [d.type, d.value] | .thmDecl d => [d.type, d.value] | .opaqueDecl d => [d.type, d.value]
  | .inductDecl _ _ ts _ => ts.flatMap fun t => t.type :: t.ctors.map (·.type)
  | _ => []

/-- The kernel's yes to one declaration, and no axiom beyond Lean's three under it. -/
def put (d : Declaration) : J Unit := do
  let new := named d
  let some n := new.head? | stop "a declaration without a name"
  for m in new do if (← get).library.contains m then stop s!"{m} is the name of something in Lean's own library"
  fetch ((parts d).flatMap fun e => e.getUsedConstants.toList)
  match (← get).env.addDeclCore 0 0 d none with
    | .ok env => modify fun s => { s with env }
    | .error (.alreadyDeclared _ m) => stop s!"{m} is declared twice"
    | .error (.unknownConstant _ m) => stop s!"{n}: the kernel refuses it: nobody has proved or defined {m} before it"
    | .error e => stop s!"{n}: the kernel refuses it: {(← (e.toMessageData {}).toString).take 600}"
  let env := (← get).env
  let mut below := new
  while true do
    let m :: rest := below | break
    below := rest
    if (← get).clean.contains m then continue
    modify fun s => { s with clean := s.clean.insert m }
    let some i := env.find? m | stop s!"{n} names {m}, which isn't there"
    if i matches .axiomInfo _ && !three.contains m then stop s!"{n} rests on the axiom {m}"
    below := i.getUsedConstantsAsSet.toList ++ below

/-- A string, sent as the numbers of its letters. -/
def words (x : String) : IO String := do
  if x.isEmpty then return ""
  return String.ofList (← (x.splitOn ".").mapM fun k => match k.toNat? with | some k => pure (Char.ofNat k) | none => stop s!"no letter: {k}")

def nat (x : String) : IO Nat := match x.toNat? with | some k => pure k | none => stop s!"no number: {x}"
def part {α : Type} (what : String) (x : Option α) : IO α := match x with | some a => pure a | none => stop s!"the text names a {what} that it hasn't written yet"
def name (x : String) : J Name := do part "name" (← get).names[← nat x]?
def level (x : String) : J Level := do part "level" (← get).levels[← nat x]?
def term (x : String) : J Expr := do part "term" (← get).terms[← nat x]?
def list {α : Type} (f : String → J α) (x : String) : J (List α) := if x.isEmpty then pure [] else (x.splitOn ",").mapM f
def binderOf (x : String) : BinderInfo := match x with | "i" => .implicit | "s" => .strictImplicit | "c" => .instImplicit | _ => .default
def newName (n : Name) : J Unit := modify fun s => { s with names := s.names.push n }
def newLevel (u : Level) : J Unit := modify fun s => { s with levels := s.levels.push u }
/-- Lean notes in each term whether it has open variables and the like, and its kernel believes the note. Here the notes are always made anew. -/
def newTerm (e : Expr) : J Unit := modify fun s => { s with terms := s.terms.push e }

def line (l : String) : J Unit := do
  let split (c x : String) : IO (String × String) := match x.splitOn c with | [a, b] => pure (a, b) | _ => stop s!"no line of ours: {l.take 200}"
  match l.splitOn " " with
  | ["NS", p, x] => newName (.str (← name p) (← words x))
  | ["NI", p, i] => newName (.num (← name p) (← nat i))
  | ["UZ"] => newLevel .zero
  | ["US", a] => newLevel (.succ (← level a))
  | ["UM", a, b] => newLevel (.max (← level a) (← level b))
  | ["UI", a, b] => newLevel (.imax (← level a) (← level b))
  | ["UP", n] => newLevel (.param (← name n))
  | ["EV", k] => newTerm (.bvar (← nat k))
  | ["ES", u] => newTerm (.sort (← level u))
  | "EC" :: n :: us => newTerm (.const (← name n) (← us.mapM level))
  | ["EA", f, a] => newTerm (.app (← term f) (← term a))
  | ["EL", i, n, t, b] => newTerm (.lam (← name n) (← term t) (← term b) (binderOf i))
  | ["EP", i, n, t, b] => newTerm (.forallE (← name n) (← term t) (← term b) (binderOf i))
  | ["EZ", nd, n, t, v, b] => newTerm (.letE (← name n) (← term t) (← term v) (← term b) (nd == "true"))
  | ["EN", k] => newTerm (.lit (.natVal (← nat k)))
  | ["ET", x] => newTerm (.lit (.strVal (← words x)))
  | ["EJ", n, i, e] => newTerm (.proj (← name n) (← nat i) (← term e))
  | ["D", n, ps, t, v, a, h] =>
    let hints ← match h with | "o" => pure .opaque | "a" => pure .abbrev | h => pure (.regular (← nat h).toUInt32)
    let n ← name n
    put (.defnDecl { name := n, levelParams := ← list name ps, type := ← term t, value := ← term v, hints, safety := .safe, all := ← list name a })
  | ["T", n, ps, t, v, a] =>
    let d : TheoremVal := { name := ← name n, levelParams := ← list name ps, type := ← term t, value := ← term v, all := ← list name a }
    -- Two files may bring one theorem with two proofs: Lean writes some itself wherever they are needed. The kernel reads the second proof too.
    let k := (← get).theorems
    -- That may also be one that a file of Lean's library has.
    let again := match (← get).env.find? d.name <|> (← get).library[d.name]? with | some (.thmInfo e) => e.type == d.type && e.levelParams == d.levelParams | _ => false
    let d := if again then { d with name := .num (.str d.name "again") k } else d
    put (.thmDecl d)
    modify fun s => { s with theorems := k + 1 }
  | ["O", n, ps, t, v, a] =>
    let n ← name n
    put (.opaqueDecl { name := n, levelParams := ← list name ps, type := ← term t, value := ← term v, isUnsafe := false, all := ← list name a })
  | "I" :: ps :: k :: row =>
    let pair (x : String) : J (Name × Expr) := do let (a, b) ← split ":" x; return (← name a, ← term b)
    let sorts ← row.mapM fun x => do
      let (a, b) ← split "=" x
      let (n, t) ← pair a
      return { name := n, type := t, ctors := (← list pair b).map fun (n, t) => { name := n, type := t } : InductiveType }
    let k ← nat k
    put (.inductDecl (← list name ps) k sorts false)
    -- Lean's kernel cuts this number to 32 binary digits and says nothing.
    for s in sorts do if let some (.inductInfo i) := (← get).env.find? s.name then if i.numParams != k then stop s!"{s.name}: the kernel holds {i.numParams} parameters, the text has {k}"
  | ["A", n, _, _] => stop s!"the axiom {← name n} is none of Lean's three"
  | ["Q"] => stop "a second quotient: Lean's library has it"
  | ["F", _] => modify fun s => { s with names := #[.anonymous], levels := #[], terms := #[] }
  | _ => stop s!"no line of ours: {l.take 200}"

partial def judge (library : Std.HashMap Name ConstantInfo) (file answer : String) : IO Unit := do
  let input ← IO.FS.Handle.mk file .read
  let rec next : IO String := do
    let l ← input.getLine
    if l.endsWith "\n" then return (l.dropEnd 1).toString else stop "the text breaks off"
  let rec wanted (l : String) (found : List Name) : IO (String × List Name) := do
    if l.startsWith "W " then wanted (← next) ((l.drop 2).toString.toName :: found) else return (l, found)
  let rec all (l : String) : J Unit := do
    if l != "END" then line l; all (← next)
  let (l, roots) ← wanted (← next) []
  let first := [``Nat, ``Nat.add, ``Nat.sub, ``Nat.mul, ``Nat.div, ``Nat.mod, ``Nat.gcd, ``Nat.beq, ``Nat.ble, ``Nat.land, ``Nat.lor, ``Nat.xor, ``Nat.shiftLeft,
    ``Nat.shiftRight, ``Nat.pow, ``Nat.log2, ``String.ofList, ``Char.ofNat, ``List.cons, ``Quot.lift, ``Quot.ind, ``Quot.sound]      -- what the kernel knows by name
  let empty ← mkEmptyEnvironment
  let (_, s) ← (do fetch first; all l).run { env := empty.toKernelEnv, library }
  let own (n : Name) := !library.contains n
  for n in roots do
    let some (ConstantInfo.thmInfo _) := s.env.find? n | stop s!"no theorem {n}"
    unless own n do stop s!"{n} is Lean's own"
  let mut out ← IO.FS.Handle.mk answer .write
  let mut todo := roots
  let mut seen : Std.HashSet Name := {}
  while true do
    let n :: rest := todo | break
    todo := rest
    if seen.contains n then continue
    seen := seen.insert n
    let some i := s.env.find? n | stop s!"missing: {n}"
    let (text, under) ← IO.ofExcept ((record i).mapError fun e => s!"{n}: {e}")
    out.putStrLn (Json.arr #[nameCode n, n.toString, own n, text, toJson (under.map nameCode)]).compress
    todo := under ++ todo
  out.putStrLn (toString s.theorems)

run_cmd do
  let some text ← IO.getEnv "JUDGE_TEXT" | throwError "JUDGE_TEXT names the text, JUDGE_OUT the answer"
  let some out ← IO.getEnv "JUDGE_OUT" | throwError "JUDGE_TEXT names the text, JUDGE_OUT the answer"
  judge (← getEnv).constants.map₁ text out           -- the library is what `import Lean` brought; this file's own definitions aren't in it
