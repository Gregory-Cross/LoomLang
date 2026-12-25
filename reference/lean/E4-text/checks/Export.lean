import Lean
/-
`lean --run Export.lean MODULE...` writes every declaration in these compiled files, and in all of ours under them, as plain text; Judge.lean reads it.
Nothing here has to be trusted. Whatever is left out, changed or made up, the judge takes nothing from this text that Lean's kernel doesn't prove.

One line for each part, its fields between blanks; parts are numbered from 0 in each table of a file:
F file of ours · NS/NI name · US/UM/UI/UP level · EV ES EC EA EL EP EZ EN ET EJ term · D definition · T theorem · O opaque · A axiom · I inductive sorts · Q quotient
-/
open Lean

structure Tables where
  names : Std.HashMap Name Nat := {}
  levels : Std.HashMap Level Nat := {}
  terms : Std.HashMap ExprStructEq Nat := {}
  sent : NameSet := {}
abbrev X := StateT Tables IO

def text (s : String) : String := ".".intercalate (s.toList.map fun c => toString c.toNat)
def out (xs : List String) : IO Unit := IO.println (" ".intercalate xs)

partial def name (n : Name) : X Nat := do
  if n.isAnonymous then return 0
  if let some k := (← get).names[n]? then return k
  match n with
    | .str p s => let p ← name p; out ["NS", toString p, text s]
    | .num p i => let p ← name p; out ["NI", toString p, toString i]
    | .anonymous => pure ()
  modifyGet fun t => (t.names.size + 1, { t with names := t.names.insert n (t.names.size + 1) })

partial def level (u : Level) : X Nat := do
  if let some k := (← get).levels[u]? then return k
  match u with
    | .zero => out ["UZ"]
    | .succ a => let a ← level a; out ["US", toString a]
    | .max a b => let a ← level a; let b ← level b; out ["UM", toString a, toString b]
    | .imax a b => let a ← level a; let b ← level b; out ["UI", toString a, toString b]
    | .param n => let n ← name n; out ["UP", toString n]
    | .mvar _ => throw (IO.userError "universe metavariable")
  modifyGet fun t => (t.levels.size, { t with levels := t.levels.insert u t.levels.size })

def binder : BinderInfo → String
  | .default => "d" | .implicit => "i" | .strictImplicit => "s" | .instImplicit => "c"

partial def term (e : Expr) : X Nat := do
  if let .mdata _ e := e then return ← term e
  if let some k := (← get).terms[(⟨e⟩ : ExprStructEq)]? then return k
  match e with
    | .bvar k => out ["EV", toString k]
    | .sort u => let u ← level u; out ["ES", toString u]
    | .const n us => let n ← name n; let us ← us.mapM level; out ("EC" :: toString n :: us.map toString)
    | .app f a => let f ← term f; let a ← term a; out ["EA", toString f, toString a]
    | .lam n t b i => let n ← name n; let t ← term t; let b ← term b; out ["EL", binder i, toString n, toString t, toString b]
    | .forallE n t b i => let n ← name n; let t ← term t; let b ← term b; out ["EP", binder i, toString n, toString t, toString b]
    | .letE n t v b nd => let n ← name n; let t ← term t; let v ← term v; let b ← term b; out ["EZ", toString nd, toString n, toString t, toString v, toString b]
    | .lit (.natVal n) => out ["EN", toString n]
    | .lit (.strVal s) => out ["ET", text s]
    | .proj n i e => let n ← name n; let e ← term e; out ["EJ", toString n, toString i, toString e]
    | .fvar _ | .mvar _ | .mdata .. => throw (IO.userError "a term with a hole")
  -- a term that was only wrapped in notes of the elaborator got no line, so the number is that of the lines
  modifyGet fun t => (t.terms.size, { t with terms := t.terms.insert ⟨e⟩ t.terms.size })

def list (xs : List Name) : X String := return ",".intercalate ((← xs.mapM name).map toString)

/-- What a declaration names goes before it. Unsafe and partial ones aren't sent: no proof may use them, and the judge would say that nobody has defined them. -/
partial def send (all : Std.HashMap Name ConstantInfo) (n : Name) : X Unit := do
  let some i := all[n]? | return
  if (← get).sent.contains n || i.isUnsafe || i.isPartial then return
  match i with                                   -- the kernel makes these two itself, out of the sort
  | .ctorInfo d => send all d.induct
  | .recInfo d => d.all.forM (send all)
  | _ =>
    let block := match i with | .inductInfo d => d.all | _ => [n]
    modify fun t => { t with sent := block.foldl .insert t.sent }
    let sorts := block.filterMap (all[·]?)
    for s in sorts do
      for m in s.getUsedConstantsAsSet do send all m
      if let .inductInfo d := s then for c in d.ctors do if let some c := all[c]? then for m in c.type.getUsedConstantsAsSet do send all m
    let head (tag : String) (rest : List String) : X Unit := do
      let k ← name n; let ps ← list i.levelParams; let t ← term i.type
      out (tag :: toString k :: ps :: toString t :: rest)
    match i with
      | .defnInfo d =>
        let v ← term d.value; let a ← list d.all
        head "D" [toString v, a, match d.hints with | .opaque => "o" | .abbrev => "a" | .regular h => toString h]
      | .thmInfo d => let v ← term d.value; let a ← list d.all; head "T" [toString v, a]
      | .opaqueInfo d => let v ← term d.value; let a ← list d.all; head "O" [toString v, a]
      | .axiomInfo _ => head "A" []
      | .quotInfo _ => out ["Q"]
      | .inductInfo d =>
        let mut row := []
        for s in sorts do if let .inductInfo d := s then
          let mut own := []
          for c in d.ctors do if let some c := all[c]? then own := own ++ [s!"{← name c.name}:{← term c.type}"]
          row := row ++ [s!"{← name d.name}:{← term d.type}={",".intercalate own}"]
        let ps ← list d.levelParams
        out ("I" :: ps :: toString d.numParams :: row)
      | _ => pure ()

unsafe def main (args : List String) : IO Unit := do
  let root ← findSysroot
  initSearchPath root
  let lean ← IO.FS.realPath (root / "lib" / "lean")
  let mut stack : List (Name × Bool) := args.map (·.toName, false)
  let mut seen : NameSet := {}
  let mut order : Array Name := #[]
  let mut files : Std.HashMap Name (Array ConstantInfo) := {}
  while true do
    let (m, done) :: rest := stack | break
    stack := rest
    if done then order := order.push m
    else if !seen.contains m then
      seen := seen.insert m
      let file ← findOLean m
      unless ← file.pathExists do throw (IO.userError s!"no compiled file {m}")
      unless (← IO.FS.realPath file).toString.startsWith lean.toString do       -- Lean's own: the judge has them
        let mut parts := #[file]
        for l in [OLeanLevel.server, .private] do
          if ← (l.adjustFileName file).pathExists then parts := parts.push (l.adjustFileName file)
        let some (data, _) := (← readModuleDataParts parts).back? | throw (IO.userError s!"nothing in {file}")      -- the last part holds all of the others
        files := files.insert m data.constants
        stack := (← readModuleData file).1.imports.toList.map (·.module, false) ++ (m, true) :: stack
  for m in order do
    out ["F", text m.toString]
    let own := files[m]!
    let all : Std.HashMap Name ConstantInfo := own.foldl (fun a i => a.insert i.name i) {}
    if all.size != own.size then throw (IO.userError s!"the file {m} has a name twice")      -- the later one would hide the first
    discard <| (own.forM fun i => send all i.name).run {}
  out ["END"]
