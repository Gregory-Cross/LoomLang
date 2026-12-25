/- judge.lean: what gen.py puts behind Check.lean (whose `main` it renames), so that the readers of offers and documents there can be used.
`accepts` asks for one program; here the program is found from the tree of the text itself. So `laid` says: some program has this text.
   judge laid BASE PATCHES   for each line of PATCHES, "at length hex,at length hex,..", the text BASE with these places replaced: one word
        N  `read` gives no tree              R  a tree, but `laid` holds of no program that this finds
        O  `laid` holds without the two clauses of `sound` (one name for one choice, `room` below 2^63), and not with them
        L  `laid` holds; LB: and a choice has more than 10,000 alternatives (then `admitted` isn't asked, it counts them); LA: and the language admits and screens the program (its literals taken as the empty tuple)
   judge wild TEXT FOLDER SEED TRIES   changes the PROGRAM of the text (one to three changes: names, places, choices, arms, rules, definitions, new forms),
        lays it out again with `Source.tree`, with new tables, drivers and orders, and writes each new text that `laid` takes, or took without the two clauses, to FOLDER; one word and its number
   judge doc TEXT            the program of the text as JSON, or ?why
   judge exec TEXT OFFER..   for each offer what `Starts` and `Assumed` say of an exit 0: the example machine of Model.lean on the text -/
namespace Judge
open LoomE4 LoomText4

def str (c : Chars) : String := String.ofList c
/-- What stands behind this beginning. -/
def behind? (pre c : Chars) : Option Chars := if pre.isPrefixOf c then some (c.drop pre.length) else none

partial def formOf (t : CText) (rows : Array LoomText4.Row) (sc : Scope) (i : Nat) : Option Form := do
  let r ← rows[i]?
  let s := str r.occ
  let kids ← match r.args with | none => some [] | some k => t.tables.lookup k
  if kids.any (i ≤ ·) then none   -- operands come first; so this ends
  let all (l : List Nat) : Option Forms := do return (← l.mapM (formOf t rows sc)).foldr .cons .nil
  let choice : Option Choice := (t.choices[r.choice]?).map fun (n, k) => ⟨str n, k⟩
  match r.op with
  | .loc => return .loc s (← sc.findIdx? (· == (r.binding, r.binder)))
  | .lit => return .lit s (str (← r.label))
  | .letIn => match kids with
    | [a, b] => return .letIn s (← formOf t rows sc a) (← formOf t rows ((r.binding, i) :: sc) b)
    | _ => none
  | .call => return .op s (.call (← r.callee).2) (← all kids)
  | .cas => return .op s (.cas (← choice) r.alternative) (← all kids)
  | .analysis => match kids with
    | a :: l =>
      let arms ← match r.arms with | none => some [] | some k => t.arms.lookup k
      let armed ← (arms.zip l).mapM fun ((j, v, _), e) => return (j, ← formOf t rows ((v, i) :: sc) e)
      let other ← match l.drop arms.length with | [] => some Paths.nil | [e] => (formOf t rows sc e).map .els | _ => none
      return .caseOf s (← formOf t rows sc a) (← choice) (armed.foldr (fun (j, e) ps => .arm j e ps) other)
    | _ => none
  | _ => return .op s (← t.what r) (← all kids)

def shapeOf (t : CText) (pre : Chars) (p : Place) : Option Shape := do
  let c (n : Nat) : Option Choice := (t.choices[n]?).map fun (n, k) => ⟨str n, k⟩
  match p.name, p.tags.reverse with
  | some x, l => l.foldlM (fun s (n, j) => return .con1 (← c n) j s) (.var (str (← behind? pre x)))
  | none, (n, j) :: l => l.foldlM (fun s (n, j) => return .con1 (← c n) j s) (.con0 (← c n) j)
  | none, [] => none

/-- The program of a tree. Of a definition that nothing calls the text doesn't name the parameters: they get names here. -/
def sourceOfTree (t : CText) : Option Source := do
  let rows := t.rows.toArray
  let roots := (List.range rows.size).filter fun i => 0 < i && (rows[i]?.map Row.parent) = some 0
  let defs ← roots.zipIdx.mapM fun (i, f) => do
    let r ← rows[i]?
    let d := r.definition
    let own (x : Chars) : Option String := (behind? (d ++ ['.']) x).map str
    if 5000 < r.choice || 5000 < r.dest then none   -- numbers that no frame here has
    if r.op = .rules then
      let heads ← t.heads.lookup (← r.heads)
      let kids ← match r.args with | none => some [] | some k => t.tables.lookup k
      let rules ← (heads.zip kids).zipIdx.mapM fun ((h, e), k) => do
        let vars := (h.filterMap (·.name)).length
        return (⟨← h.mapM (shapeOf t (d ++ c!".r" ++ num k ++ ['.'])), ← formOf t rows ((List.range vars).map fun j => (r.choice + j, i)) e⟩ : Ruling)
      let xs ← match t.formals.lookup f with
        | some l => l.mapM own
        | none => some ((List.range r.choice).map fun j => s!"x{j}")
      return (⟨str d, xs, .ruled rules⟩ : Defn)
    else
      let a := (t.formals.lookup f).map List.length
      -- the root's cell is the number of parameters, variables and temporaries
      let e ← formOf t rows (scopeOf (a.getD rows.size)) i
      let a := a.getD (r.dest - e.lets - e.temps)
      let xs ← match t.formals.lookup f with
        | some l => l.mapM own
        | none => if f = 0 then return ⟨str d, [← own t.binder], .plain e⟩ else some ((List.range a).map fun j => s!"x{j}")
      return ⟨str d, xs, .plain e⟩
  return ⟨t.declared.map fun (n, k) => (str n, k), defs⟩

/-- `CText.sound` without the two clauses that came last. -/
def oldSound (t : CText) : Bool :=
  [t.tickets, t.sets, t.positions, t.subjects].all (· < 2 ^ 63) && t.rows.all (fun r => r.binder < t.rows.length && r.alternative < 2 ^ 63) &&
  t.tables.all (fun (_, l) => l.all (· < t.rows.length)) && t.arms.all (fun (_, l) => l.all fun (j, _, _) => j < 2 ^ 63) &&
  t.heads.all (fun (_, l) => l.all fun h => h.all fun p => p.tags.all fun (_, j) => j < 2 ^ 63) &&
  t.funs.all fun g => g.body.all (·.inside t g)

def oldLaid (p : Source) (t : CText) : Bool := t = p.tree t.open && p.fits && t.open.ordered p.defs.length && t.writtenRight && oldSound t && p.driven t

def word (text : String) : String :=
  match LoomText4.read text with
  | none => "N"
  | some t => match sourceOfTree t with
    | none => "R:no-program"
    | some p =>
      if accepts text p then
        let P := p.program fun _ => some .empty
        if p.declared.any (10000 < ·.2) then "LB" else if P.admitted && P.screened then "LA" else "L"
      else if ¬ (t = p.tree t.open) then "R:tree" else if !p.fits then "R:fits" else if !t.open.ordered p.defs.length then "R:order"
      else if !t.writtenRight then "R:written" else if !p.driven t then "R:driven" else if oldSound t then "O" else "R:sound"

def hexed (s : String) : List Char :=
  let v (c : Char) := if c.isDigit then c.toNat - 48 else c.toNat - 87
  let rec go : List Char → List Char | a :: b :: l => Char.ofNat (16 * v a + v b) :: go l | _ => []
  go s.toList

def patched (base : Array Char) (line : String) : String := Id.run do
  let mut out : Array Char := #[]
  let mut at_ := 0
  for w in line.splitOn "," do
    match w.splitOn " " with
    | [a, n, h] =>
      out := out ++ base.extract at_ a.toNat! ++ (hexed h).toArray
      at_ := a.toNat! + n.toNat!
    | _ => pure ()
  return String.ofList (out ++ base.extract at_ base.size).toList

/-! ## The program as JSON -/

def q (s : String) : String := "\"" ++ s ++ "\""
def arr (l : List String) : String := "[" ++ ",".intercalate l ++ "]"
def primName : PrimOp → String
  | .add => "add" | .sub => "sub" | .compare => "compare" | .mul => "mul" | .divmod => "divmod" | .shl => "shl" | .shr => "shr" | .band => "and" | .bor => "or" | .bxor => "xor"
def top : Form → String
  | .loc s _ | .lit s _ | .letIn s _ _ | .op s _ _ | .caseOf s _ _ _ => s
def forms : Forms → List Form | .nil => [] | .cons e es => e :: forms es
def paths : Paths → List (Option Nat × Form) | .nil => [] | .els e => [(none, e)] | .arm j e ps => (some j, e) :: paths ps

partial def sites (fs : List String) (d : String) (sc : List String) : Form → List (String × String)
  | .loc s i => [(s, arr [q "local", q (sc.getD i "?")])]
  | .lit s l => [(s, arr [q "literal", q l])]
  | .letIn s a e => (s, arr [q "let", q (top a), q (top e)]) :: sites fs d sc a ++ sites fs d (s!"{d}.{s}" :: sc) e
  | .op s o es =>
    let l := forms es
    let r := l.map (q ∘ top)
    (s, arr (match o with
      | .prim p => [q "prim", q (primName p), arr r] | .tup => [q "tuple", arr r] | .len => q "length" :: r | .get => q "get" :: r
      | .cas c j => [q "case", q c.name, toString j] ++ r | .call g => [q "call", q (fs.getD g "?"), arr r])) :: l.flatMap (sites fs d sc)
  | .caseOf s e c ps =>
    let l := paths ps
    let arms := l.filterMap fun (j, e) => j.map fun j => arr [toString j, q (top e)]
    let other := ((l.find? (·.1.isNone)).map (q ∘ top ∘ Prod.snd)).getD "null"
    (s, arr [q "case_of", q (top e), q c.name, arr arms, other]) :: sites fs d sc e ++
      l.zipIdx.flatMap fun ((j, e), k) => sites fs d (if j.isSome then s!"{d}.{s}.b{k}" :: sc else sc) e

def shapeJson : Shape → String
  | .var x => arr [q "var", q x]
  | .con0 c j => arr [q "con", q c.name, toString j, "[]"]
  | .con1 c j p => arr [q "con", q c.name, toString j, arr [shapeJson p]]

def obj (l : List (String × String)) : String := "{" ++ ",".intercalate (l.map fun (k, v) => q k ++ ":" ++ v) ++ "}"

def json (p : Source) : String := Id.run do
  let fs := p.defs.map (·.name)
  if fs.eraseDups.length ≠ fs.length then return "?two definitions of one name"
  let mut defs : List (String × String) := []
  for d in p.defs do
    let (l, more) := match d.body with
      | .plain e => (sites fs d.name (d.parameters.map (s!"{d.name}.{·}")) e, [("root", q (top e))])
      | .ruled rs => (rs.zipIdx.flatMap fun ((r, k) : Ruling × Nat) => sites fs d.name (r.bound.map (s!"{d.name}.r{k}.{·}")) r.body,
          [("rules", arr (rs.map fun (r : Ruling) => obj [("patterns", arr (r.head.map shapeJson)), ("body", q (top r.body))]))])
    let l := l.eraseDups
    if (l.map (·.1)).eraseDups.length ≠ l.length then return "?two sites of one name"
    defs := defs ++ [(d.name, obj ([("parameters", arr (d.parameters.map q)), ("sites", obj l)] ++ more))]
  return obj [("declarations", arr (p.declared.map fun (n, k) => arr [q n, toString k])), ("program", obj [("entry", q (fs.headD "")), ("definitions", obj defs)])]

/-! ## What the suppositions say of a run -/

initialize last : IO.Ref (String × Option CText) ← IO.mkRef ("", none)
unsafe def cachedNow (text : String) : Option CText := unsafeBaseIO do
  let (s, t) ← last.get
  if ptrEq s text then return t
  let t := LoomText4.read text
  last.set (text, t)
  return t
/-- `read`, that remembers its last text: the example machine reads the text again for each line. -/
@[implemented_by cachedNow] def cached (text : String) : Option CText := LoomText4.read text

-- MODEL: here gen.py puts the definitions of the example machine from Text/Model.lean, word for word but `cached` for `read`

partial def shown : Value → String
  | .nat n => toString n
  | .tuple l => "⟨" ++ ",".intercalate (l.map shown) ++ "⟩"
  | .case c j v => s!"{c.name}.{j}({shown v})"

def ended : End → String
  | .returned v => "result " ++ shown v
  | .cut r => s!"cut {r.site.definition}|{r.site.occurrence}|{r.visit}|{if r.axis = .work then "work" else "construction"}"
  | .interrupted i _ => s!"stop {i.site.definition}|{i.site.occurrence}|{i.visit}|{match i.after with | .beforeQuote => "before-quote" | .hold => "hold" | .commit => "commit"}|{i.cause}"
  | .failed .. => "failed" | .malformed => "malformed"

def said (text offer : String) : String :=
  match startOf offer, LoomText4.read text with
  | .error e, _ => "?" ++ e
  | _, none => "?not read"
  | .ok s, some t => if !t.orderly s then "refused document" else match t.grounds s, s.offer, t.root with
    | 0, some o, some g => match (exec {} text o t 200000 [(g, g.body)] (modelStart o)).bind (·.1.m.record) with
      | none => "?no record"
      | some r => "run;" ++ ended r.result ++ ";" ++ ";".intercalate (r.trace.reverse.map fun e => s!"{e.site.definition}|{e.site.occurrence}|{e.visit}|{e.work}|{e.cons}")
    | 0, _, _ => "?no offer"
    | 1, _, _ => "report"
    | n, _, _ => s!"refused {n} grounds"

/-! ## Other programs, and other choices of what a program leaves open -/

/-- g changes the form with number n, counted from the inside. -/
partial def every (g : Nat → Form → Form) (e : Form) : StateM Nat Form := do
  let rec forms : Forms → StateM Nat Forms | .nil => pure .nil | .cons e es => return .cons (← every g e) (← forms es)
  let rec paths : Paths → StateM Nat Paths | .nil => pure .nil | .els e => return .els (← every g e) | .arm j e ps => return .arm j (← every g e) (← paths ps)
  let e ← match e with
    | .letIn s a b => pure (.letIn s (← every g a) (← every g b))
    | .op s o es => pure (.op s o (← forms es))
    | .caseOf s e c ps => pure (.caseOf s (← every g e) c (← paths ps))
    | e => pure e
  modifyGet fun n => (g n e, n + 1)
def everyBody (g : Nat → Form → Form) (d : Defn) : StateM Nat Defn := do
  match d.body with
  | .plain e => return ⟨d.name, d.parameters, .plain (← every g e)⟩
  | .ruled rs => return ⟨d.name, d.parameters, .ruled (← rs.mapM fun (r : Ruling) => do return ⟨r.head, ← every g r.body⟩)⟩
def everywhere (g : Nat → Form → Form) (p : Source) : Source × Nat :=
  let (defs, n) := (p.defs.mapM (everyBody g)).run 0
  (⟨p.declared, defs⟩, n)

def pick {α} (x : Nat) (l : List α) (d : α) : α := l.getD (x / 64 % l.length) d
def armsRev (ps : List (Option Nat × Form)) : Paths := ps.foldr (fun (j, e) r => match j with | some j => .arm j e r | none => .els e) .nil
def renamed (s : String) : Form → Form
  | .loc _ i => .loc s i | .lit _ l => .lit s l | .letIn _ a b => .letIn s a b | .op _ o es => .op s o es | .caseOf _ e c ps => .caseOf s e c ps

/-- One other form at this place. -/
def twist (x : Nat) (occs labels : List String) (choices : List Choice) (n : Nat) (e : Form) : Form :=
  let y := dice x; let z := dice y
  let c := pick y choices option
  let new := pick z occs "w"
  let again := renamed new e
  match x / 16 % 8 with
  | 0 => again
  | 1 => .op "w1" .tup (.cons e .nil)
  | 2 => .op "w2" (.cas c (y / 7 % (c.count + 1))) (.cons e .nil)
  | 3 => .caseOf "w3" e c (pick z [.nil, .els (.loc "w4" 0), .arm 0 (.loc "w4" 0) .nil, .arm 0 (.loc "w4" 0) (.arm 0 (.loc "w5" 1) (.els (.loc "w6" 0))), .arm 1 (.loc "w4" 0) (.els (.loc "w5" 0)),
      .arm (2 ^ 63 - 1) (.loc "w4" 0) (.els (.loc "w5" 0)), .arm (2 ^ 40) (.loc "w4" 0) (.arm 0 (.loc "w5" 0) .nil)] .nil)
  | 4 => .op "w7" (.call (y / 7 % n)) (pick z [.cons e .nil, .cons e (.cons (.loc "w8" 0) .nil)] .nil)
  | 5 => .letIn new e (.loc "w9" 0)
  | _ => match e with
    | .loc s i => pick z [.loc s (i + 1), .loc s (i - 1), .loc s 0, .lit s (pick y labels "")] e
    | .lit s l => pick z [.lit s (pick y labels l), .loc s 0] e
    | .letIn s a b => pick z [.letIn s b a, .letIn s a (.loc s 0), b] e
    | .op s o es =>
      let l := forms es
      let o' : LoomE4.Op := pick y [.tup, .get, .len, .prim .add, .prim .sub, .prim .compare, .prim .divmod, .prim .shl, .prim .shr, .prim .bxor, .cas c 0, .cas c 1, .call (z % n)] o
      pick z [.op s o' es, .op s o (l.reverse.foldr .cons .nil), .op s .tup ((l ++ l.take 1).foldr .cons .nil), .op s o' es] e
    | .caseOf s a c' ps =>
      let l := paths ps
      pick z [.caseOf s a c ps, .caseOf s a c' (armsRev (l.filter (·.1.isSome)).reverse), .caseOf s a c' (armsRev (l.take 1 ++ l)), .caseOf s a c' (armsRev (l.drop 1)),
        .caseOf s a c' (armsRev (l.map fun (j, e) => (j.map (· + 1), e))), .caseOf s a c' (armsRev ((l.filter (·.1.isSome)) ++ [(none, .loc "wa" 0)]))] e

def choiceMap (f : Choice → Choice) (p : Source) : Source :=
  let rec shape : Shape → Shape | .var x => .var x | .con0 c j => .con0 (f c) j | .con1 c j p => .con1 (f c) j (shape p)
  let p := (everywhere (fun _ e => match e with | .op s (.cas c j) es => .op s (.cas (f c) j) es | .caseOf s e c ps => .caseOf s e (f c) ps | e => e) p).1
  { p with defs := p.defs.map fun (d : Defn) => match d.body with | .ruled rs => { d with body := .ruled (rs.map fun r => { r with head := r.head.map shape }) } | _ => d }

def swapped {α} (l : List α) (k : Nat) : List α := l.take k ++ (l.drop k).take 2 |>.reverse |> fun r => (r.drop 2).reverse ++ r.take 2 ++ l.drop (k + 2)

/-- One change of the program. -/
def change (x : Nat) (p : Source) : Source := Id.run do
  let y := dice x; let z := dice y
  let (_, n) := everywhere (fun _ e => e) p
  let all : List Form := Id.run do     -- the names of all forms, by a walk that writes them down
    let rec go (fuel : Nat) (l : List Form) (out : List Form) : List Form := match fuel, l with
      | 0, _ | _, [] => out
      | f + 1, e :: l => go f ((match e with | .letIn _ a b => [a, b] | .op _ _ es => forms es | .caseOf _ e _ ps => e :: (paths ps).map (·.2) | _ => []) ++ l) (e :: out)
    go 5000 (p.defs.flatMap fun (d : Defn) => match d.body with | .plain e => [e] | .ruled rs => rs.map (·.body)) []
  let occs := all.map top ++ ["entry", "", "rules.", "k.b0", "a b-c_.d"]
  let labels := all.filterMap fun | .lit _ l => some l | _ => none
  let choices : List Choice := [option, order, truth] ++ p.declared.map fun (n, k) => ⟨n, k⟩
  let at_ := y / 5 % n
  let k := z / 5 % p.defs.length
  let own := (p.defs.map (·.name))
  let odd := ["", "main", "a b", "main.x", "d.p", "B", "a", "Z", "0", "-", "option ", "Option", "zz", "a.0", "t1", "body"]
  match x / 16 % 16 with
  | 0 => -- another name of a definition, perhaps that of another one
    return { p with defs := p.defs.zipIdx.map fun (d, f) => if f = k then { d with name := pick y (own ++ odd) "" } else d }
  | 1 => return { p with defs := p.defs.zipIdx.map fun (d, f) => if f = k then { d with parameters := d.parameters.map fun q => if y % 2 = 0 then (d.parameters.headD "") else q ++ pick z odd "" } else d }
  | 2 => return { p with declared := p.declared ++ (if y % 7 = 0 then [("p", 2), ("p", 3)] else []) ++ [(pick y (odd ++ p.declared.map (·.1)) "", pick z [0, 1, 2, 2 ^ 31, 2 ^ 63, 2 ^ 64, 2 ^ 64 + 1, 10 ^ 30] 7)] }
  | 3 => return { p with declared := p.declared.reverse }
  | 4 => -- a choice with another name or another count, wherever it stands
    match pick y (p.declared.map some) none with
    | some (a, k) =>
      let b : String × Nat := if z % 3 = 0 then (a, pick z [k + 1, k - 1, 2 ^ 63, 2 ^ 64 + k, 10 ^ 25] k) else (pick z odd "", k)
      return choiceMap (fun c => if c = ⟨a, k⟩ then ⟨b.1, b.2⟩ else c) { p with declared := p.declared.map fun d => if d = (a, k) then b else d }
    | none => return { p with declared := [("a", 2), ("b", 3)] }
  | 5 => return { p with defs := swapped p.defs (1 + z / 5 % p.defs.length) }
  | 6 => match p.defs[k]? with     -- the same definition again, for a call of its own
    | some d => return { p with defs := p.defs ++ [{ d with name := pick y (own ++ odd) "" }] }
    | none => return p
  | 7 => return { p with defs := p.defs.map fun (d : Defn) => match d.body with
      | .ruled rs => { d with body := .ruled (pick z [rs.reverse, rs ++ rs.take 1, rs.take 1 ++ rs, swapped rs 0, rs.map fun r => { r with head := r.head.reverse },
          rs.map fun r => { r with head := r.head.map fun | .var x => .var (x ++ ".") | s => s }] rs) }
      | _ => d }
  | 8 => return { p with defs := p.defs.map fun (d : Defn) => match d.body with
      | .plain e => if y % 2 = 0 && d.name ≠ own.headD "" then { d with body := .ruled [⟨d.parameters.mapIdx fun i _ => .con0 (pick y choices option) i, e⟩,
          ⟨d.parameters.mapIdx fun i a => .con1 (pick z choices option) i (.var a), e⟩, ⟨d.parameters.map .var, e⟩] } else d
      | _ => d }
  | _ => return (everywhere (fun i e => if i = at_ then twist z occs labels choices p.defs.length e else e) p).1

/-- What a program leaves open, so that `driven`, `ordered` and `writtenRight` hold: one driver for all that is handed over, or two of the same ways; the other
numbers by chance. -/
def opened (x : Nat) (subject : Chars) (p : Source) : Open :=
  let y := dice x
  let given := p.given
  let waits := (p.defs.zipIdx.zip (firstRows p.defs 1)).flatMap fun ((d, f), n) => (d.body.waits (some (f, true)) n)
  let ways := (waits.filter (fun (_, g) => given.getD g [] ≠ []) ++ given.flatten).eraseDups
  let rows := p.rows
  let room := (ways.map fun (i, _) => ((rows[i]?).map (·.arity)).getD 0).foldl max 0
  let first := firsts rows
  let written := (List.range rows.length).filter fun i => (rows[i]?.map (·.op)) = some .lit && first[i]? = some i
  let n := p.defs.length
  let subjects := p.defs.foldl (fun a d => a + d.body.subjects) 0
  let calls := rows.any fun r => r.op = .call
  let ds : List Driver := if (waits.filter fun (_, g) => given.getD g [] ≠ []) = [] then [] else
    pick y ((List.replicate 3 [[⟨1, room, ways⟩], [⟨n + 7, room + y / 9 % 3, ways.reverse⟩], [⟨0, room, ways⟩, ⟨10 ^ 20, room + 1, ways⟩], [⟨1, room, ways ++ ways.take 1⟩]]).flatten ++
      [[⟨1, 2 ^ 64 + room - 1, ways⟩], [⟨1, 2 ^ 20, ways⟩]]) []
  { subject, written := if y / 3 % 2 = 0 then written else written.reverse, tickets := 3000, sets := if calls then 600 else 0, positions := if calls then 2000 else 0
    subjects := if subjects = 0 then 0 else 600, drivers := ds, order := if y / 5 % 2 = 0 then List.range n else (List.range n).reverse }

def wild (text dir : String) (seed tries : Nat) : IO Unit := do
  let some t := LoomText4.read text | IO.println "?not read"
  let some p := sourceOfTree t | IO.println "?no program"
  let mut (x, k, seen) := (dice (seed + 1), 0, [hash text])
  for i in [0:tries] do
    let mut p' := p
    x := dice x
    for _ in [0:1 + i % 3] do
      x := dice (x / 3 + i)
      p' := change (dice x) p'
    if !p'.fits then IO.println "no: fits"; continue
    let t' := p'.tree (opened x t.subject p')
    if t'.rows.length > 400 then IO.println "no: long"; continue
    if !p'.laid t' && !oldLaid p' t' then
      IO.println ("no: " ++ if !t'.writtenRight then "written" else if !p'.driven t' then "driven" else if !t'.sound then "sound" else "tree"); continue
    let s := String.ofList t'.print
    if seen.contains (hash s) then IO.println "no: again"; continue
    seen := hash s :: seen
    let w := word s
    if w.startsWith "L" || w = "O" then
      k := k + 1
      IO.FS.writeFile s!"{dir}/{k}.text" s
    IO.println s!"{w} {k}"
end Judge

def main : List String → IO UInt32
  | ["laid", base, patches] => do
    let b := (← IO.FS.readFile base).toList.toArray
    for l in ← IO.FS.lines patches do IO.println (Judge.word (Judge.patched b l))
    return 0
  | ["wild", text, dir, seed, tries] => do
    Judge.wild (← IO.FS.readFile text) dir seed.toNat! tries.toNat!
    return 0
  | ["doc", text] => do
    match (LoomText4.read (← IO.FS.readFile text)).bind Judge.sourceOfTree with
    | none => IO.println "?no program"
    | some p => IO.println (Judge.json p)
    return 0
  | "exec" :: text :: offers => do
    let t ← IO.FS.readFile text
    for o in offers do IO.println (Judge.said t (← IO.FS.readFile o))
    return 0
  | _ => do IO.eprintln "judge laid BASE PATCHES | judge wild TEXT FOLDER SEED TRIES | judge doc TEXT | judge exec TEXT OFFER.."; return 2
