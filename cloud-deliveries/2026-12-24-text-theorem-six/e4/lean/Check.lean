import Text.Model
import LoomE4.Decode
/-
`textcheck4 LIST`: each line of LIST names a start document and a C text. Says for each whether `accepts` takes the text for the
document's program. `textcheck4 --machine LIST`: the example machine without a limit runs the texts, beside `LoomE4`. `textcheck4 --changes DOC TEXT`: how many of all small changes of this text it still takes: each line left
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

def verdict (doc text : String) : String :=
  match sourceOf doc with
  | .error e => "not of this kind: " ++ e
  | .ok p => if accepts text p then "accepted" else if (LoomText4.read text).isNone then "not read" else "read, but another program's"

/-- The values of the document's pool. -/
def poolOf (doc : String) : Option (String → Option Value) := (do
  let top ← (← Decode.read doc).members "the document"
  let entries ← (← (← get "the document" top "pool").members "pool").mapM fun (l, e) => return (l, ← entry e)
  let (_, l) ← (entries.forM fun (r, _) => discard (build entries [] r)).run []
  return fun s => l.lookup s : Except String _).toOption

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
    let mut all := 0
    for line in ← IO.FS.lines list do
      let [doc, text] := (line.splitOn " ") | IO.eprintln "two files in each line"; return 1
      let v := verdict (← IO.FS.readFile doc) (← IO.FS.readFile text)
      IO.println s!"{v} {text}"; if v = "accepted" then all := all + 1
    IO.println s!"accepted: {all}"
    return 0
  | _ => do IO.eprintln "textcheck4 LIST | textcheck4 --machine LIST | textcheck4 --changes DOC TEXT"; return 2
