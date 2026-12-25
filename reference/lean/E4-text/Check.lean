import Text.Model
import Text.Digest
import LoomE4.Decode
/-
`textcheck4 LIST`: each line of LIST names a start document and a C text. Says for each whether `belongs` takes the text for the
document: its program, and the digest of its record; and whether edition 4's own reader admits the document and finds the same program (`objection`). Exit 1 unless all are taken. `textcheck4 --begins LIST`: for offers and texts, whether a run or a report is due (Begins.lean). `textcheck4 --machine LIST`: the example machine without a limit runs the texts, beside `LoomE4`. `textcheck4 --changes DOC TEXT`: how many of all small changes of this text it still takes: each line left
out, doubled, or exchanged with the next, and each character replaced by another.
Compiled Lean, not the kernel: a tool for trials, no part of a proof. The way from the document to the `Source` isn't proved.
-/
open LoomE4 LoomE4.Decode LoomText4

def choiceOf (declared : List (String × Nat)) (name : String) : Except String Choice :=
  match ([("option", 2), ("order", 3), ("truth", 2)] ++ declared).lookup name with
  | some k => pure ⟨name, k⟩
  | none => throw "an undeclared choice"

/-- `scope`: the names of the variables, the innermost first. -/
partial def form (d : String) (declared : List (String × Nat)) (fs : List String) (sites : List (String × J)) (scope : List String) (occ : String) : Except String Form := do
  let child := form d declared fs sites scope
  let some site := sites.lookup occ | throw "no such site"
  match site with
  | .arr (.str kind :: l) =>
    match kind, l with
    | "local", [.str x] =>
      if scope.contains x then return .loc occ (scope.idxOf x) else throw "form: another variable"
    | "literal", [.str l] => return .lit occ l
    | "let", [.str a, .str b] => return .letIn occ (← child a) (← form d declared fs sites ((d ++ "." ++ occ) :: scope) b)
    | "prim", [.str op, .arr [.str a, .str b]] =>
      let op ← match op with
        | "add" => pure PrimOp.add | "sub" => pure PrimOp.sub | "compare" => pure PrimOp.compare
        | "mul" => pure PrimOp.mul | "divmod" => pure PrimOp.divmod | "shl" => pure PrimOp.shl | "shr" => pure PrimOp.shr
        | "and" => pure PrimOp.band | "or" => pure PrimOp.bor | "xor" => pure PrimOp.bxor
        | _ => throw "form: another operation"
      return .op occ (.prim op) (.cons (← child a) (.cons (← child b) .nil))
    | "call", [.str g, .arr l] =>
      let es ← l.mapM fun x => match x with | .str s => child s | _ => throw "an argument"
      if fs.contains g then return .op occ (.call (fs.idxOf g)) (es.foldr .cons .nil) else throw "form: another definition"
    | "tuple", [.arr l] =>
      let es ← l.mapM fun x => match x with | .str s => child s | _ => throw "a tuple's part"
      return .op occ .tup (es.foldr .cons .nil)
    | "get", [.str a, .str b] => return .op occ .get (.cons (← child a) (.cons (← child b) .nil))
    | "length", [.str a] => return .op occ .len (.cons (← child a) .nil)
    | "case", [.str n, .num j, .str a] => return .op occ (.cas (← choiceOf declared n) j) (.cons (← child a) .nil)
    | "case_of", [.str a, .str c, .arr arms, other] =>
      let c ← choiceOf declared c
      let other ← match other with | .null => pure Paths.nil | .str e => .els <$> child e | _ => throw "an else"
      let arms ← arms.zipIdx.mapM fun (x, k) => match x with
        | .arr [.num j, .str e] => return (j, ← form d declared fs sites ((d ++ "." ++ occ ++ ".b" ++ toString k) :: scope) e)
        | _ => throw "an arm"
      return .caseOf occ (← child a) c (arms.foldr (fun (j, e) ps => .arm j e ps) other)
    | k, _ => throw s!"form: {k}"
  | _ => throw "not a form"

partial def shape (declared : List (String × Nat)) : J → Except String Shape
  | .arr [.str "var", .str x] => return .var x
  | .arr [.str "con", .str c, .num j, .arr []] => return .con0 (← choiceOf declared c) j
  | .arr [.str "con", .str c, .num j, .arr [p]] => return .con1 (← choiceOf declared c) j (← shape declared p)
  | _ => throw "a pattern"

def sourceOf (doc : String) : Except String Source := do
  let top ← (← read doc).members "the document"
  let program ← (← get "the document" top "program").members "program"
  let entry ← (← get "program" program "entry").string "entry"
  let declared ← match ← get "the document" top "declarations" with
    | .obj l => l.mapM fun (n, k) => do match k with | .num k => pure (n, k) | _ => throw "a declaration"
    | .arr l => l.mapM fun x => do match x with | .arr [.str n, .num k] => pure (n, k) | _ => throw "a declaration"
    | _ => throw "the declarations"
  let all ← (← get "program" program "definitions").members "definitions"
  let some first := all.lookup entry | throw "no entry"
  let others := (all.filter (·.1 ≠ entry)).mergeSort fun x y => before x.1.toList y.1.toList
  let fs := entry :: others.map (·.1)
  let defs ← ((entry, first) :: others).mapM fun (n, d) => do
    let d ← d.members "definition"
    let .arr l ← get "definition" d "parameters" | throw "the parameters"
    let xs ← l.mapM fun x => match x with | .str x => pure x | _ => throw "a parameter"
    let sites ← (← get "definition" d "sites").members "sites"
    match d.lookup "rules" with
    | some (.arr rules) =>
      let rules ← rules.zipIdx.mapM fun (r, k) => do
        let r ← r.members "rule"
        let .arr head ← get "rule" r "patterns" | throw "the patterns"
        let head ← head.mapM (shape declared)
        let body ← form n declared fs sites ((head.filterMap Shape.variable).map fun x => s!"{n}.r{k}.{x}") (← (← get "rule" r "body").string "body")
        return ⟨head, body⟩
      return ⟨n, xs, .ruled rules⟩
    | some _ => throw "the rules"
    | none => return ⟨n, xs, .plain (← form n declared fs sites (xs.map fun x => n ++ "." ++ x) (← (← get "definition" d "root").string "root"))⟩
  return ⟨declared, defs⟩

partial def pattern : J → Except String Written.Pat
  | .arr [.str "var", .str x] => pure (.var x)
  | .arr [.str "con", .str c, .num j, .arr []] => pure (.con c j)
  | .arr [.str "con", .str c, .num j, .arr [p]] => return .con1 c j (← pattern p)
  | _ => throw "a pattern"

/-- The start as it is written, for its digest. -/
def writtenOf (doc : String) : Except String Written := do
  let top ← (← read doc).members "the document"
  let program ← (← get "the document" top "program").members "program"
  let strings : List J → Except String (List String) := (·.mapM fun x => match x with | .str x => pure x | _ => throw "a name")
  let items (d : String) : J → Except String Item := fun
    | .arr [.str "local", .str x] => if (d ++ ".").toList.isPrefixOf x.toList then pure (.loc (String.ofList (x.toList.drop (d.length + 1)))) else throw "a local"
    | .arr [.str "literal", .str l] => pure (.lit l)
    | .arr [.str "let", .str a, .str b] => pure (.letIn a b)
    | .arr [.str "call", .str g, .arr l] => return .call g (← strings l)
    | .arr [.str "prim", .str o, .arr [.str a, .str b]] => pure (.prim o a b)
    | .arr [.str "tuple", .arr l] => return .tup (← strings l)
    | .arr [.str "get", .str a, .str b] => pure (.get a b)
    | .arr [.str "length", .str a] => pure (.len a)
    | .arr [.str "case", .str c, .num j, .str a] => pure (.cas c j a)
    | .arr [.str "case_of", .str a, .str c, .arr arms, other] => do
      let arms ← arms.mapM fun x => match x with | .arr [.num j, .str e] => pure (j, e) | _ => throw "an arm"
      return .caseOf a c arms (← match other with | .null => pure none | .str e => pure (some e) | _ => throw "an else")
    | _ => throw "not a form"
  let pairs (at_ : String) (l : List (String × J)) : Except String (List (String × String)) := l.mapM fun (n, x) => match x with
    | .num k => pure (n, toString k) | x => return (n, ← x.string at_)
  let defs ← (← (← get "program" program "definitions").members "definitions").mapM fun (n, d) => do
    let d ← d.members "definition"
    let .arr l ← get "definition" d "parameters" | throw "the parameters"
    let sites ← (← (← get "definition" d "sites").members "sites").mapM fun (s, x) => return (s, ← items n x)
    let rules ← match d.lookup "rules" with
      | none => pure none
      | some (.arr l) => some <$> l.mapM fun r => do
        let r ← r.members "rule"
        let .arr ps ← get "rule" r "patterns" | throw "the patterns"
        return (← ps.mapM pattern, ← (← get "rule" r "body").string "body")
      | some _ => throw "the rules"
    let root ← if rules.isSome then pure "" else (← get "definition" d "root").string "root"
    return ({ name := n, parameters := ← strings l, root, sites, rules } : WrittenDefn)
  let declared ← match ← get "the document" top "declarations" with
    | .obj l => l.mapM fun (n, k) => do match k with | .num k => pure (n, k) | _ => throw "a declaration"
    | .arr l => l.mapM fun x => do match x with | .arr [.str n, .num k] => pure (n, k) | _ => throw "a declaration"
    | _ => throw "the declarations"
  let pool ← (← (← get "the document" top "pool").members "pool").mapM fun (l, x) => do
    let e ← match x with
      | .num n => pure (Written.Entry.natural n)
      | .arr [.str "natural", .num _, .str b] => pure (.binary b)
      | .arr [.str "tuple", .arr l] => (strings l).map .tuple
      | .arr [.str "case", .str c, .num k, .num j, .str l] => pure (.case c k j l)
      | _ => throw "a value of the pool"
    return (l, e)
  let context ← (← get "the document" top "context").members "context"
  -- a number stands in the record by its digits
  let word (w : String) : Except String String := do match ← get "context" context w with | .num n => pure (toString n) | x => x.string w
  let entry ← (← get "program" program "entry").string "entry"
  let admissions ← pairs "admissions" (← (← get "the document" top "admissions").members "admissions")
  let descriptors ← pairs "descriptors" (← (← get "context" context "descriptors").members "descriptors")
  return ⟨entry, defs, declared, pool, admissions, ← word "program", ← word "build", ← word "admission", ← word "admission_map", descriptors⟩

/-- The values of the document's pool. -/
def poolOf (doc : String) : Option (String → Option Value) := (do
  let top ← (← Decode.read doc).members "the document"
  let entries ← (← (← get "the document" top "pool").members "pool").mapM fun (l, e) => return (l, ← entry e)
  let (_, l) ← (entries.forM fun (r, _) => discard (build entries [] r)).run []
  return fun s => l.lookup s : Except String _).toOption

/-- The definitions' numbers in the calls, by `π`. -/
partial def renumbered (π : Nat → Nat) : Expr → Expr
  | .call s f es => .call s (π f) (es.map (renumbered π))
  | .letIn s a b => .letIn s (renumbered π a) (renumbered π b)
  | .tup s es => .tup s (es.map (renumbered π))
  | .cas s c j e => .cas s c j (renumbered π e)
  | .caseOf s e c arms els => .caseOf s (renumbered π e) c (arms.map fun (j, e) => (j, renumbered π e)) (els.map (renumbered π))
  | .prim s o a b => .prim s o (renumbered π a) (renumbered π b)
  | .len s t => .len s (renumbered π t)
  | .get s t i => .get s (renumbered π t) (renumbered π i)
  | e => e

/-- The same program with its definitions in the order of these names. -/
def inOrder (names : List String) (P : Program) : Program :=
  let own := P.defs.map (·.name)
  let e := renumbered fun f => names.idxOf (own.getD f "")
  let body : Body → Body := fun | .plain b => .plain (e b) | .ruled rs => .ruled (rs.map fun r => { r with body := e r.body })
  ⟨P.declared, (names.filterMap fun n => P.defs.find? (·.name == n)).map fun d => { d with body := body d.body }, names.idxOf (own.getD P.entry "")⟩

/-- What the readers of this file don't ask, or nothing: that the language admits the start (its own reader says so, that of `LoomE4/Decode.lean`) and the program p with
the start's literals (the premise of `start_right`), and that p is the program which that reader finds. -/
def objection (doc : String) (p : Source) : Option String :=
  match documentOfBytes doc.toUTF8 with
  | .error e => some s!"the language refuses the document: {e}"
  | .ok d => if !d.grounds.isEmpty then some s!"the language gives no run, but a report: {d.grounds}" else match d.start, poolOf doc with
    | .error e, _ => some s!"the language refuses the start: {e}"
    | _, none => some "no pool"
    | .ok s, some pool =>
      let P := p.program pool
      if !(P.admitted && P.screened) then some "the language doesn't admit the program"
      else if s.program.defs.length ≠ P.defs.length || (repr (inOrder (P.defs.map (·.name)) s.program)).pretty ≠ (repr P).pretty then some "ANOTHER PROGRAM THAN EDITION 4'S READER FINDS"
      else none

/-- `belongs` in its parts, so that one sees which of them says no, and then `objection`. (`accepts` on the program of `sourceOf`, which is compared with `Written.source`.) -/
def verdict (doc text : String) : String :=
  match sourceOf doc, writtenOf doc with
  | .error e, _ | _, .error e => "not of this kind: " ++ e
  | .ok p, .ok w =>
    if ¬ (w.source.any fun q => accepts text q == accepts text p) then "THE TWO READERS DIFFER"
    else if belongs text w then ((w.source.bind (objection doc)).map ("refused: " ++ ·)).getD "accepted" else if accepts text p then "another start's digest"
    else if (LoomText4.read text).isNone then "not read" else "read, but another program's"

/-- The start in an offer, that is in the document that an image reads: `Start` of Begins.lean, for trials beside the runtime. -/
def startOf (offer : String) : Except String LoomText4.Start := do
  let top ← (← Decode.read offer).members "the offer"
  let entries ← (← (← get "the offer" top "pool").members "pool").mapM fun (l, e) => return (l, ← entry e)
  let values := entries.filterMap fun (r, _) => match (build entries [] r).run [] with | .ok (v, _) => some (r, v) | .error _ => none
  let strings : J → Except String (List String) := fun | .arr l => l.mapM (·.string "a label") | _ => throw "a list"
  let place : J → Except String (String × String × Nat) := fun | .arr [.str d, .str o, .num v] => pure (d, o, v) | _ => throw "a selection"
  let grant ← (← get "the offer" top "grant").members "grant"
  let part (k : String) : Except String (Option Nat) := match grant.lookup k with | none => pure none | some (.num n) => pure (some n) | _ => throw "a grant"
  let plan ← match ← get "context" (← (← get "the offer" top "context").members "context") "schedule" with
    | .str "no-external-interruption" => pure none
    | x => do
      let l ← x.members "schedule"
      let (d, o, v) ← place (← get "schedule" l "selection")
      let after ← match ← (← get "schedule" l "after").string "after" with
        | "before-quote" => pure After.beforeQuote | "hold" => pure .hold | "commit" => pure .commit | _ => throw "after"
      pure (some ⟨⟨d, o⟩, v, after, ← (← get "schedule" l "cause").string "cause"⟩)
  let declared ← match ← get "the offer" top "declarations" with
    | .obj l => l.mapM fun (n, k) => do match k with | .num k => pure (n, k) | _ => throw "a declaration"
    | .arr l => l.mapM fun x => do match x with | .arr [.str n, .num k] => pure (n, k) | _ => throw "a declaration"
    | _ => throw "the declarations"
  let [handle] ← strings (← get "the offer" top "offered") | throw "one handle"
  let rest : Rest := { subject := ← (← get "the offer" top "subject").string "subject", declared := declared
                       linked := (← (← get "the offer" top "observer").string "observer") == "linked-exact", selection := ← place (← get "the offer" top "selection")
                       admissions := ← (← (← get "the offer" top "admissions").members "admissions").mapM fun (h, l) => return (h, ← l.string "a label")
                       offered := handle, work := ← part "W", construction := ← part "C", reserved := ← strings (← get "the offer" top "builtin_pool") }
  return ⟨rest, fun l => values.lookup l, plan⟩

/-- What `Starts` says of a start on this text, if the exit is 0; and that otherwise it isn't 0. -/
def answer (offer text : String) : String :=
  match startOf offer, LoomText4.read text with
  | .error e, _ => "?" ++ e
  | _, none => "?not read"
  | .ok s, some t => if t.orderly s then (match t.grounds s with | 0 => "run" | 1 => "report" | n => s!"none, {n} grounds") else "none, document"

/-- A number that depends on n. -/
def dice (n : Nat) : Nat := (n * 6364136223846793005 + 1442695040888963407) % 2 ^ 64

/-- The machine of `Model.lean` that meets no limit, on the text, beside `LoomE4`: the document's own start, with several allowances and plans. Says how many
runs, how many of them differ, and how the runs ended. -/
def machine (doc text : String) : String := Id.run do
  let .ok d := documentOfBytes doc.toUTF8 | return "the document can't be read"
  let .ok st := d.start | return "no start"
  let .ok p := sourceOf doc | return "not of this kind"
  let some t := LoomText4.read text | return "not read"
  let some g := t.root | return "no root"
  let some pool := poolOf doc | return "no pool"
  let mut (runs, wrong, ends) := (0, 0, "")
  let go (k : Pair) (σ : Schedule) : Option Outcome := (exec {} text ⟨pool, st.input, k, σ⟩ t 1000000 [(g, g.body)] (modelStart ⟨pool, st.input, k, σ⟩)).bind (·.1.m.record)
  let all := outcome (p.program pool) st.schedule st.input st.allowance
  let some last := all.trace.head? | return "nothing paid"
  let used : Pair := ⟨st.allowance.W - all.bal.W, st.allowance.C - all.bal.C⟩
  for (k, σ) in [(st.allowance, st.schedule), (used, none), (⟨used.W - 1, used.C⟩, none), (⟨used.W, used.C - 1⟩, none), (⟨used.W / 2, used.C⟩, none), (⟨used.W * 3 / 4, used.C⟩, none)] ++
      (List.range 6).map (fun i => (st.allowance, all.trace[dice (i + used.W) % all.trace.length]?.map fun e => ⟨e.site, e.visit, [After.beforeQuote, .hold, .commit].getD (i % 3) .hold, "plan"⟩)) ++
      [(st.allowance, some ⟨last.site, last.visit, .commit, "plan"⟩)] do
    let want := outcome (p.program pool) σ st.input k
    runs := runs + 1
    ends := ends ++ (match want.result with | .returned _ => "v" | .cut _ => "c" | .interrupted .. => "p" | .failed .. => "f" | .malformed => "m")
    unless ((go k σ).map fun x => (repr x).pretty) = some (repr want).pretty do wrong := wrong + 1
  return s!"runs {runs} different {wrong} ends {ends} events {all.trace.length} jumps {t.funs.countP (·.body.contains .goBody)} functions {t.funs.length}"

def changes (l : List Char) : List (String × List Char) := Id.run do
  let lines := (cut '\n' l []).toArray
  let join (a : Array Chars) : List Char := (a.toList.intersperse ['\n']).flatten
  let mut out := #[]
  for i in [0:lines.size] do
    out := out.push (s!"line {i + 1} left out", join (lines.extract 0 i ++ lines.extract (i + 1) lines.size))
    out := out.push (s!"line {i + 1} doubled", join (lines.extract 0 i ++ #[lines[i]!] ++ lines.extract i lines.size))
    if i + 1 < lines.size then
      out := out.push (s!"line {i + 1} after the next", join (lines.extract 0 i ++ #[lines[i + 1]!, lines[i]!] ++ lines.extract (i + 2) lines.size))
  let chars := l.toArray
  for i in [0:chars.size] do
    for c in ['0', '7', 'b'] do
      if chars[i]! ≠ c then out := out.push (s!"character {i + 1}, {chars[i]!}, is {c}", (chars.set! i c).toList)
  return out.toList

partial def pieces {α} (n : Nat) (l : List α) : List (List α) := if l.isEmpty then [] else l.take n :: pieces n (l.drop n)

def main : List String → IO UInt32
  | ["--begins", list] => do
    for line in ← IO.FS.lines list do
      let [offer, text] := (line.splitOn " ") | throw (IO.userError "two files in each line")
      IO.println (answer (← IO.FS.readFile offer) (← IO.FS.readFile text))
    return 0
  | ["--digest"] => do   -- of the standard input, to try SHA-256 beside another program
    let bytes ← (← IO.getStdin).readToEnd
    IO.println (String.ofList (Sha.digest (bytes.toUTF8.toList.map UInt8.toNat)))
    return 0
  | ["--changes", doc, text] => do
    let (doc, text) := (← IO.FS.readFile doc, ← IO.FS.readFile text)
    let .ok p := sourceOf doc | IO.eprintln "not of this kind"; return 1
    unless accepts text p do IO.eprintln "the text itself isn't accepted"; return 1
    let tried := (changes text.toList).filter fun (_, l) => l ≠ text.toList
    let tasks := (pieces 400 tried).map fun part => Task.spawn fun _ => part.filterMap fun (what, l) => if accepts (String.ofList l) p then some what else none
    let taken := tasks.flatMap Task.get
    IO.println s!"{tried.length} changed texts, {taken.length} still accepted"
    for w in taken do IO.println ("  " ++ w)
    return 0
  | ["--machine", list] => do
    let tasks ← (← IO.FS.lines list).toList.mapM fun line => do
      let [doc, text] := (line.splitOn " ") | throw (IO.userError "two files in each line")
      let (d, c) := (← IO.FS.readFile doc, ← IO.FS.readFile text)
      return (text, Task.spawn fun _ => machine d c)
    for (text, r) in tasks do IO.println s!"{r.get} {text}"
    return 0
  | [list] => do
    let mut (all, lines) := (0, 0)
    for line in ← IO.FS.lines list do
      let [doc, text] := (line.splitOn " ") | IO.eprintln "two files in each line"; return 1
      lines := lines + 1
      let v := verdict (← IO.FS.readFile doc) (← IO.FS.readFile text)
      IO.println s!"{v} {text}"; if v = "accepted" then all := all + 1
    IO.println s!"accepted: {all} of {lines}"
    return if all == lines && 0 < lines then 0 else 1
  | _ => do IO.eprintln "textcheck4 LIST | textcheck4 --machine LIST | textcheck4 --changes DOC TEXT"; return 2
