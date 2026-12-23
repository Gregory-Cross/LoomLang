import LoomE3.Admission
import LoomE3.Names.Named
/-
From a start document (JSON text) to a program, its input, the allowance, the schedule, the selection and the
names of its values. The format is in compiler/m2/editions/E3/EDITION.md (E3-a, E3-d) and
reference/ocaml/PROGRAM-INPUT.md. This file is compared with the reference evaluator; of it only `documentOfBytes_ok` is proved.

A document error ends the reading with a text that says what was wrong; the place in the text is not given. The
grounds of a refusal before entry are collected by their causes, without category, locus and extras (CHOICE 5).
-/
namespace LoomE3.Decode

/-! ## Reader: objects, arrays, strings without escapes, naturals and null -/

inductive J where
  | null
  | num (n : Nat)
  | str (s : String)
  | arr (l : List J)
  | obj (l : List (String × J))
deriving Inhabited, BEq

def skip : List Char → List Char
  | c :: cs => if c = ' ' ∨ c = '\t' ∨ c = '\n' ∨ c = '\r' then skip cs else c :: cs
  | [] => []

def readString (acc : List Char) : List Char → Except String (String × List Char)
  | '"' :: cs => .ok (String.ofList acc.reverse, cs)
  | '\\' :: _ => .error "document: escape in a string"
  | c :: cs => if c.toNat < 0x20 then .error "document: control byte in a string"
               else readString (c :: acc) cs
  | [] => .error "document: open string"

mutual
/-- One value; `room` more containers may be open. -/
partial def readValue (room : Nat) (cs : List Char) : Except String (J × List Char) :=
  match skip cs with
  | 'n' :: 'u' :: 'l' :: 'l' :: cs => .ok (.null, cs)
  | '"' :: cs => do let (s, cs) ← readString [] cs; .ok (.str s, cs)
  | '[' :: cs =>
    if room = 0 then .error "document: more than 64 open containers"
    else match skip cs with
      | ']' :: cs => .ok (.arr [], cs)
      | cs => readItems (room - 1) [] cs
  | '{' :: cs =>
    if room = 0 then .error "document: more than 64 open containers"
    else match skip cs with
      | '}' :: cs => .ok (.obj [], cs)
      | cs => readMembers (room - 1) [] cs
  | c :: cs =>
    let digits := (c :: cs).takeWhile Char.isDigit
    if digits = [] ∨ (c = '0' ∧ digits.length > 1) then .error "document: not a value"
    else .ok (.num (digits.foldl (fun n d => 10 * n + (d.toNat - '0'.toNat)) 0),
              (c :: cs).drop digits.length)
  | [] => .error "document: ends too soon"

partial def readItems (room : Nat) (acc : List J) (cs : List Char) : Except String (J × List Char) := do
  let (v, cs) ← readValue room cs
  match skip cs with
  | ',' :: cs => readItems room (v :: acc) cs
  | ']' :: cs => .ok (.arr (v :: acc).reverse, cs)
  | _ => .error "document: bad array"

partial def readMembers (room : Nat) (acc : List (String × J)) (cs : List Char) :
    Except String (J × List Char) := do
  let '"' :: cs := skip cs | .error "document: member name expected"
  let (k, cs) ← readString [] cs
  if acc.any (·.1 == k) then .error s!"document: member {k} twice"
  let ':' :: cs := skip cs | .error "document: colon expected"
  let (v, cs) ← readValue room cs
  match skip cs with
  | ',' :: cs => readMembers room ((k, v) :: acc) cs
  | '}' :: cs => .ok (.obj ((k, v) :: acc).reverse, cs)
  | _ => .error "document: bad object"
end

def read (text : String) : Except String J := do
  let (v, rest) ← readValue 64 text.toList
  if skip rest = [] then .ok v else .error "document: trailing input"

/-! ## Access to members -/

abbrev R := Except String

def bad {α} (what : String) : R α := .error s!"document: {what}"

def J.string (what : String) : J → R String
  | .str s => .ok s
  | _ => bad s!"{what} is not a string"
def J.nat (what : String) : J → R Nat
  | .num n => .ok n
  | _ => bad s!"{what} is not a natural"
def J.list (what : String) : J → R (List J)
  | .arr l => .ok l
  | _ => bad s!"{what} is not an array"
def J.members (what : String) : J → R (List (String × J))
  | .obj l => .ok l
  | _ => bad s!"{what} is not an object"

/-- The members of an object that may have only the names `allowed`. -/
def J.closed (what : String) (allowed : List String) (j : J) : R (List (String × J)) := do
  let l ← j.members what
  match l.find? (fun m => !allowed.contains m.1) with
  | some m => bad s!"{what} has the member {m.1}"
  | none => .ok l

def get (what : String) (l : List (String × J)) (k : String) : R J :=
  match l.lookup k with
  | some v => .ok v
  | none => bad s!"{what} has no {k}"

/-- [definition, occurrence, visit] -/
def triple (what : String) : J → R (Site × Nat)
  | .arr [.str d, .str o, .num v] => .ok (⟨d, o⟩, v)
  | _ => bad s!"{what} is not [definition, occurrence, visit]"

/-! ## The pool -/

inductive Entry where
  | nat (n : Nat)
  | tuple (refs : List String)
  | case (c : Choice) (j : Nat) (ref : String)
deriving BEq

def entry : J → R Entry
  | .num n => .ok (.nat n)
  | .arr [.str "natural", .num w, .str s] =>
    let ds := s.toList
    if ds.length ≠ w ∨ w = 0 ∨ ds.any (fun c => c ≠ '0' ∧ c ≠ '1') ∨ (w > 1 ∧ ds.getLast? ≠ some '1')
    then bad "digits of a natural"
    else .ok (.nat (ds.foldr (fun c n => 2 * n + (if c = '1' then 1 else 0)) 0))
  | .arr [.str "tuple", .arr rs] => do .ok (.tuple (← rs.mapM (J.string "tuple field")))
  | .arr [.str "case", .str n, .num k, .num j, .str r] => .ok (.case ⟨n, k⟩ j r)
  | _ => bad "pool entry"

abbrev Pool := List (String × Entry)

/-- The value of a label, with the values already built. `path` holds the labels being built. -/
partial def build (pool : Pool) (path : List String) (r : String) :
    StateT (List (String × Value)) R Value := do
  if let some v := (← MonadState.get).lookup r then return v
  if path.contains r then bad "cyclic pool"
  let some e := pool.lookup r | bad s!"no pool entry {r}"
  let v ← match e with
    | .nat n => pure (Value.nat n)
    | .tuple rs => do pure (Value.tuple (← rs.mapM (build pool (r :: path))))
    | .case c j p => do pure (Value.case c j (← build pool (r :: path) p))
  modify ((r, v) :: ·)
  return v

/-- Equal content has equal entries, since the labels below are already known to be unique. -/
def repeated : Pool → Bool
  | [] => false
  | (_, e) :: rest => rest.any (·.2 == e) || repeated rest

/-! ## Definitions

The grounds of a refusal before entry are collected, the faults of the document end the reading. -/

structure St where
  /-- the sites of this definition that were reached -/
  seen : List String := []
  /-- the causes, the latest first -/
  grounds : List String := []
  /-- visits of the walk over the offered value and the literals -/
  walked : Nat := 0

abbrev M := StateT St R

def ground (cause : String) : M Unit := modify fun s => { s with grounds := cause :: s.grounds }

structure DefDoc where
  name : String
  params : List String
  sites : List (String × J)
  body : J ⊕ List J

structure Ctx where
  choices : List Choice
  pool : Pool
  values : List (String × Value)
  defs : List DefDoc
  rows : Bool -- analysis and rule-selection have rows

/-- `none`: not declared. `some none`: declared more than once, so nothing that needs a count is said. -/
def Ctx.resolve (cx : Ctx) (name : String) : Option (Option Choice) :=
  match cx.choices.filter (·.name == name) with
  | [] => none
  | [c] => some (some c)
  | _ => some none

/-- The grounds that one stored case gives by itself.
SOURCE compiler/m2/editions/E3/EDITION.md: "For each root path, a missing declaration or unequal resolved count gives one descriptor ground. Independently test the ordinal against the stored count." -/
def caseGrounds (cx : Ctx) (c : Choice) (j : Nat) : List String :=
  (match cx.resolve c.name with
    | none => ["choice-descriptor-outside-program"]
    | some (some c') => if c' ≠ c then ["choice-descriptor-outside-program"] else []
    | some none => []) ++
  if c.count ≤ j then ["root-case-number-out-of-range"] else []

/-- The bound of each of the three walks.
SOURCE compiler/m2/editions/E3/EDITION.md: "The bounds stand in contract 36: 100,000 visits for the offered and literal roots together, with repetitions, and for the reserved roots 100,000 labels, each counted once, and separately 100,000 grounds." -/
def walkBound : Nat := 100000

/-- Grounds of an offered or literal root, one for each path to a faulty case. -/
partial def rootGrounds (cx : Ctx) (r : String) : M Unit := do
  modify fun s => { s with walked := s.walked + 1 }
  if (← MonadState.get).walked > walkBound then bad "walk over the offered and literal roots too long"
  match cx.pool.lookup r with
  | some (.tuple rs) => rs.forM (rootGrounds cx)
  | some (.case c j p) => do
    (caseGrounds cx c j).forM ground
    rootGrounds cx p
  | _ => pure ()

/-- Grounds below a reserved root. Each label is looked at once and its grounds are kept, but they count for each
path to it. A list is cut off one above the bound, which is all that matters then. -/
partial def reservedGrounds (cx : Ctx) (r : String) : StateT (List (String × List String)) R (List String) := do
  if let some known := (← MonadState.get).lookup r then return known
  if (← MonadState.get).length ≥ walkBound then bad "more reserved labels than the bound"
  -- counted when first reached, as the reference does
  modify ((r, []) :: ·)
  let found ← match cx.pool.lookup r with
    | some (.tuple rs) => do
      let mut all := []
      for r in rs do all := (all ++ (← reservedGrounds cx r)).take (walkBound + 1)
      pure all
    | some (.case c j p) => do pure ((caseGrounds cx c j ++ (← reservedGrounds cx p)).take (walkBound + 1))
    | _ => pure []
  modify ((r, found) :: ·.filter (·.1 != r))
  return found

/-- The choice of a written tag, with its grounds. A refused tag gives a placeholder. -/
def tag (cx : Ctx) (name : String) (j : Nat) (undeclared range : String) : M Choice := do
  match cx.resolve name with
  | none => ground undeclared; return ⟨name, 0⟩
  | some none => return ⟨name, 0⟩
  | some (some c) => if c.count ≤ j then ground range
                     return c

/-- The expression at a site. `scope` holds the written binders, the innermost first; the place of a
binder there is its position in the environment. -/
partial def expr (cx : Ctx) (d : DefDoc) (scope : List String) (at' : J) : M Expr := do
  let o ← at'.string "child"
  let s : Site := ⟨d.name, o⟩
  let own := s!"{d.name}.{o}"
  let some node := d.sites.lookup o | bad s!"no site {own}"
  if (← MonadState.get).seen.contains o then bad s!"site {own} reached twice"
  modify fun st => { st with seen := o :: st.seen }
  match node with
  | .arr [.str "local", .str b] =>
    match (scope.zipIdx.filter (·.1 == b)).map (·.2) with
    | [i] => return .loc s i
    | [] => bad s!"no binder {b} in scope at {own}"
    | _ => bad s!"two binders {b} in scope at {own}"
  | .arr [.str "literal", .str r] =>
    let some v := cx.values.lookup r | bad s!"no pool entry {r}"
    rootGrounds cx r
    return .lit s v
  | .arr [.str "let", a, b] =>
    let a ← expr cx d scope a
    return .letIn s a (← expr cx d (own :: scope) b)
  | .arr [.str "call", .str f, .arr es] =>
    let some i := cx.defs.findIdx? (·.name == f) | bad s!"no definition {f}"
    if es.isEmpty ∨ (cx.defs[i]?.map (·.params.length)) ≠ some es.length then bad s!"arity at {own}"
    return .call s i (← es.mapM (expr cx d scope))
  | .arr [.str "tuple", .arr es] => return .tup s (← es.mapM (expr cx d scope))
  | .arr [.str "case", .str name, .num j, p] =>
    let c ← tag cx name j "undeclared-choice" "case-number-out-of-range"
    return .cas s c j (← expr cx d scope p)
  | .arr [.str "case_of", subject, .str name, .arr arms, els] =>
    if !cx.rows then ground "missing-operation-row"
    let numbers ← arms.mapM fun
      | .arr [.num j, _] => pure j
      | _ => bad s!"branch at {own}"
    let mut before := []
    for j in numbers do
      if before.contains j then ground "duplicate-branch-number"
      before := j :: before
    let c ← match cx.resolve name with
      | some (some c) => do
        for j in numbers do if c.count ≤ j then ground "branch-number-out-of-range"
        if els == .null ∧ (numbers.eraseDups.filter (· < c.count)).length < c.count then
          ground "incomplete-case-coverage"
        pure c
      | some none => pure ⟨name, 0⟩
      | none => do ground "undeclared-analysis-choice"; pure ⟨name, 0⟩
    let subject ← expr cx d scope subject
    let bodies ← arms.zipIdx.mapM fun
      | (.arr [.num j, b], i) => do return (j, ← expr cx d (s!"{own}.b{i}" :: scope) b)
      | _ => bad s!"branch at {own}"
    let els ← if els == .null then pure none else some <$> expr cx d scope els
    return .caseOf s subject c bodies els
  | .arr [.str "prim", .str op, .arr [l, r]] =>
    let some op := [("add", PrimOp.add), ("sub", .sub), ("compare", .compare)].lookup op
      | bad s!"operation {op}"
    let left ← expr cx d scope l
    -- only here may two positions name one child
    return .prim s op left (← if l == r then pure left else expr cx d scope r)
  | .arr [.str "length", t] => return .len s (← expr cx d scope t)
  | .arr [.str "get", t, i] =>
    let t ← expr cx d scope t
    return .get s t (← expr cx d scope i)
  | _ => bad s!"node at {own}"

/-- A pattern and the variables that it binds. -/
partial def pattern (cx : Ctx) : J → M (Pattern × List String)
  | .arr [.str "var", .str x] => do
    if x = "" ∨ x.contains '.' then bad "pattern variable name"
    return (.var, [x])
  | .arr [.str "con", .str name, .num j, .arr ps] => do
    let c ← tag cx name j "undeclared-pattern-choice" "pattern-alternative-out-of-range"
    match ps with
    | [] => return (.con0 c j, [])
    | [p] => let (p, xs) ← pattern cx p; return (.con1 c j p, xs)
    | _ => bad "constructor pattern with more than one child"
  | _ => bad "pattern"

def rule (cx : Ctx) (d : DefDoc) (i : Nat) (j : J) : M Rule := do
  let l ← j.closed "rule" ["patterns", "body"]
  let ps ← (← (← get "rule" l "patterns").list "patterns").mapM (pattern cx)
  if ps.length ≠ d.params.length then ground "rule-head-arity"
  let xs := (ps.map (·.2)).flatten
  for _ in [xs.eraseDups.length : xs.length] do ground "duplicate-pattern-variable"
  let body ← expr cx d (xs.eraseDups.map fun x => s!"{d.name}.r{i}.{x}") (← get "rule" l "body")
  return ⟨ps.map (·.1), body⟩

def defDoc (name : String) (j : J) : R DefDoc := do
  let l ← j.closed "definition" ["parameters", "sites", "root", "rules"]
  let params ← (← (← get "definition" l "parameters").list "parameters").mapM (J.string "parameter")
  let sites ← (← get "definition" l "sites").members "sites"
  if name = "" ∨ name.contains '.' then bad "definition name"
  for x in params ++ sites.map (·.1) do
    if x = "" ∨ x.contains '.' ∨ x = "entry" then bad s!"name in definition {name}"
  if params.eraseDups.length ≠ params.length then bad s!"parameter twice in {name}"
  if params.any (sites.map (·.1)).contains then bad s!"parameter named as a site in {name}"
  let body ← match l.lookup "root", l.lookup "rules" with
    | some r, none => pure (.inl r)
    | none, some rs => do pure (.inr (← rs.list "rules"))
    | _, _ => bad "definition needs either root or rules"
  return ⟨name, params, sites, body⟩

def definition (cx : Ctx) (d : DefDoc) : M Def := do
  modify fun s => { s with seen := [] }
  let body ← match d.body with
    | .inl root => do pure (Body.plain (← expr cx d (d.params.map fun p => s!"{d.name}.{p}") root))
    | .inr rs => do
      if !cx.rows then ground "missing-operation-row"
      if rs.isEmpty then ground "empty-rule-definition"
      pure (Body.ruled (← rs.zipIdx.mapM fun (r, i) => rule cx d i r))
  if (← MonadState.get).seen.length ≠ d.sites.length then bad s!"site of {d.name} not reached"
  return ⟨d.name, d.params.length, body⟩

/-! ## The names of the values -/

/-- The labels in a pool entry and in the entries below it. -/
partial def closure (pool : Pool) (seen : List String) (r : String) : List String :=
  if seen.contains r then seen
  else match pool.lookup r with
    | some (.tuple rs) => rs.foldl (closure pool) (r :: seen)
    | some (.case _ _ p) => closure pool (r :: seen) p
    | _ => r :: seen

/-- SOURCE reference/ocaml/PROGRAM-INPUT.md: "Install every catalogue natural and only the rooted compounds."
SOURCE reference/ocaml/PROGRAM-INPUT.md: "This field names additional roots."
SOURCE compiler/m2/editions/E3/EDITION.md: "Use pool labels except that any catalogue zero has only ["canonical","natural-zero"], including inside compounds."
The roots are the offered value, every written literal and the labels of `builtin_pool`. -/
def catalogue (cx : Ctx) (offered : String) (reserved : List String) : Names.Catalogue :=
  let literals := cx.defs.flatMap fun d => d.sites.filterMap fun
    | (_, .arr [.str "literal", .str r]) => some r
    | _ => none
  let rooted := (offered :: reserved ++ literals).foldl (closure cx.pool) []
  ⟨cx.pool.filterMap fun (r, e) =>
    let natural := match e with | .nat _ => true | _ => false
    if natural || rooted.contains r then
      (cx.values.lookup r).map fun v => (v, if v = .nat 0 then Names.DocName.zero else .label r)
    else none⟩

/-! ## The whole document -/

/-- A start that may run. -/
structure Start where
  program : Program
  input : Value
  allowance : Pair
  schedule : Schedule
  names : Names.Catalogue

/-- A document without a document error. -/
structure Document where
  name : String
  selection : Site × Nat
  /-- the causes for which both observers refuse -/
  grounds : List String
  /-- the further causes for linked-exact, which reads the selection.
  SOURCE compiler/m2/editions/E3/EDITION.md: "Ordinary ignores selection faults after syntax. Linked-exact counts a zero visit independently of the occurrence." -/
  linkedGrounds : List String
  /-- the start, or why there is none; it is asked for only if there is no ground -/
  start : R Start

/-- How a target stands: unknown, structural or priced. -/
inductive Target where
  | unknown | structural | priced
deriving BEq

def target (defs : List DefDoc) (top : String) (s : Site) : Target :=
  match defs.find? (·.name == s.definition) with
  | none => .unknown
  | some d =>
    if s.occurrence = "entry" then (if d.name = top then .priced else .structural)
    else match d.sites.lookup s.occurrence with
      | none => .unknown
      | some (.arr (.str "let" :: _)) | some (.arr (.str "case_of" :: _)) => .structural
      | some _ => .priced

def schedule (defs : List DefDoc) (top : String) : J → R Schedule
  | .str "no-external-interruption" => .ok none
  | j => do
    let l ← j.closed "schedule" ["selection", "after", "cause"]
    let (s, v) ← triple "schedule selection" (← get "schedule" l "selection")
    let after ← (← get "schedule" l "after").string "after"
    let some a := [("before-quote", After.beforeQuote), ("hold", .hold), ("commit", .commit)].lookup after
      | bad s!"schedule phase {after}"
    if v = 0 then bad "schedule visit zero"
    if target defs top s != .priced then bad "schedule target without a price"
    return some ⟨s, v, a, ← (← get "schedule" l "cause").string "cause"⟩

def declarations : J → R (List Choice)
  | .obj l => l.mapM fun (n, k) => do return ⟨n, ← k.nat "count"⟩
  | j => do (← j.list "declarations").mapM fun
      | .arr [.str n, .num k] => .ok ⟨n, k⟩
      | _ => bad "declaration"

def document (text : String) : R Document := do
  let top ← (← read text).closed "document" ["batch", "start", "context", "pool", "admissions",
    "offered", "grant", "declarations", "program", "selection", "builtin_pool"]
  let m := get "document" top
  let _ ← (← m "batch").string "batch"
  let name ← (← m "start").string "start"
  -- context
  let labels := ["admission", "admission_map", "build", "export", "program", "scope"]
  let context ← (← m "context").closed "context" ("descriptors" :: "schedule" :: labels)
  for k in labels do let _ ← (← get "context" context k).string k
  if context.lookup "export" != some (.str "b") then bad "export"
  if context.lookup "scope" != some (.str "serial-root") then bad "scope"
  let ds ← (← get "context" context "descriptors").closed "descriptors" ["canonical", "hash", "profile"]
  -- SOURCE compiler/m2/editions/E3/EDITION.md: "The label `canonical` is K0 and the label `hash` is H0. Any other text there is a document error."
  for (k, label) in [("canonical", "K0"), ("hash", "H0")] do
    if (← get "descriptors" ds k) != .str label then bad s!"{k} is not {label}"
  let rows ← match ← get "descriptors" ds "profile" with
    | .str "a3a-pair" => pure false
    | .str "a3b-pair" => pure true
    | _ => bad "profile"
  -- pool
  let pool ← (← (← m "pool").members "pool").mapM fun (r, e) => do return (r, ← entry e)
  let (_, values) ← (pool.forM fun (r, _) => discard (build pool [] r)).run []
  if repeated pool then bad "two pool labels with one content"
  -- program
  let program ← (← m "program").closed "program" ["entry", "definitions"]
  let entryName ← (← get "program" program "entry").string "entry"
  let defs ← (← (← get "program" program "definitions").members "definitions").mapM fun (n, d) => defDoc n d
  let some e := defs.findIdx? (·.name == entryName) | bad "no entry definition"
  if (defs[e]?.map fun d => d.params.length == 1 && d.body.isLeft) != some true then
    bad "the entry is not plain and unary"
  let declared ← declarations (← m "declarations")
  if declared.any (·.name.toList.any (".(),⟨⟩".toList.contains ·)) then bad "mark in a choice name"
  let builtins := [option, order, truth]
  let cx : Ctx := ⟨builtins ++ declared, pool, values, defs, rows⟩
  -- offer
  let admissions ← (← m "admissions").members "admissions"
  for (_, r) in admissions do
    if (values.lookup (← r.string "admission")).isNone then bad "admission of an unknown label"
  let .arr [.str handle] ← m "offered" | bad "offered is not one handle"
  let reserved ← (← (← m "builtin_pool").list "builtin_pool").mapM (J.string "builtin_pool")
  if reserved.any fun r => (values.lookup r).isNone then bad "unknown label in builtin_pool"
  let grant ← (← m "grant").closed "grant" ["W", "C"]
  for (k, v) in grant do let _ ← v.nat k
  let selection ← triple "selection" (← m "selection")
  let σ ← schedule defs entryName (← get "context" context "schedule")
  -- grounds
  let offered := match admissions.lookup handle with | some (.str r) => some r | _ => none
  let check : M (List Def) := do
    if grant.length < 2 then ground "missing-required-grant"
    -- SOURCE compiler/m2/editions/E3/EDITION.md: "Count each built-in redeclaration and each declaration repeating an earlier name separately. A declaration that does both gives two grounds, so option/2 declared twice gives three."
    let mut before := []
    for c in declared do
      if builtins.any (·.name == c.name) then ground "built-in-choice-redeclared"
      if before.contains c.name then ground "duplicate-choice-declaration"
      before := c.name :: before
    match offered with
    | some r => rootGrounds cx r
    | none => ground "unadmitted-handle"
    let mut below := []
    let mut known := []
    for r in reserved do
      let (found, k) ← (reservedGrounds cx r).run known
      known := k
      below := (below ++ found).take (walkBound + 1)
    if below.length > walkBound then bad "more grounds below the reserved roots than the bound"
    below.forM ground
    defs.mapM (definition cx)
  let (defs', st) ← check.run {}
  let linked := (if selection.2 = 0 then ["visit-zero"] else []) ++
    match target defs entryName selection.1 with
    | .unknown => ["unknown-occurrence"]
    | .structural => ["structural-selection"]
    | .priced => []
  let start : R Start := do
    let P : Program := ⟨declared, defs', e⟩
    if !P.screened then bad "a live operand is an analysis"
    let (some label, some (.num W), some (.num C)) := (offered, grant.lookup "W", grant.lookup "C") | bad "offer"
    let some input := values.lookup label | bad "offer"
    -- the reader above and the checks of Admission.lean are separate texts, and must agree
    if !P.enters σ input || !(rows || P.inA3a) then .error "internal: Admission.lean refuses this program"
    return ⟨P, input, ⟨W, C⟩, σ, catalogue cx label reserved⟩
  return ⟨name, selection, st.grounds, linked, start⟩

/-- The document that these bytes write. What the reader promises: it reads the very bytes of the document. If they are not
the UTF-8 form of a text, they are refused as a document error, wherever the fault stands: a form longer than needed, a
surrogate, a number above U+10FFFF, a byte that begins nothing or continues nothing, a character cut short. No byte is replaced
or left out. So bytes must come here as they are in the file, not through a function that makes a `String` of any bytes.
SOURCE reference/ocaml/PROGRAM-INPUT.md: "Each must be strict UTF-8 encoding Unicode scalar values. Valid bytes are preserved exactly, including distinct spellings with different normalization." -/
def documentOfBytes (bytes : ByteArray) : R Document :=
  match String.fromUTF8? bytes with
  | some text => document text
  | none => bad "not UTF-8"

/-- What is read is a text whose UTF-8 form is these bytes. -/
theorem documentOfBytes_ok {bytes : ByteArray} {d : Document} (h : documentOfBytes bytes = .ok d) :
    ∃ text : String, text.toUTF8 = bytes ∧ document text = .ok d := by
  unfold documentOfBytes String.fromUTF8? at h
  split at h
  · rename_i text ht
    split at ht
    · cases ht; exact ⟨_, rfl, h⟩
    · cases ht
  · cases h

end LoomE3.Decode
