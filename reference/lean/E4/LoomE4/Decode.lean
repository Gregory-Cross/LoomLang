import Borrow
import LoomE4.Admission
import LoomE4.Names.Named

/-! In the text of edition 3 nine functions of the reader call themselves, and are `partial`: Lean runs them and knows nothing about them. Here their
text is borrowed as one *round*: the same words, but the name that the text calls stands for whatever does the rest. A function of the reader is
then a number of rounds that depends on the size of what it reads, and Lean sees that it ends. That the rounds are always enough, so that each function does
exactly what its text says, is proved in DecodeEnds.lean. -/

borrow "E3/LoomE3/Decode.lean" until skip
  reading "deriving Inhabited, BEq" as "deriving Inhabited"

/-! The comparison of two trees that Lean derives for edition 3 is hidden from its kernel (J contains lists of J): nothing can be proved of it, not even
that `null` is `null`. So it stands here in full. That the two agree can't be proved for the same reason: checks/Trees.lean tries them on nine million pairs. -/

mutual
def J.same : J → J → Bool
  | .null, .null => true
  | .num m, .num n => m == n
  | .str s, .str t => s == t
  | .arr l, .arr m => J.sameItems l m
  | .obj l, .obj m => J.sameMembers l m
  | _, _ => false
def J.sameItems : List J → List J → Bool
  | [], [] => true
  | a :: l, b :: m => J.same a b && J.sameItems l m
  | _, _ => false
def J.sameMembers : List (String × J) → List (String × J) → Bool
  | [], [] => true
  | (k, a) :: l, (n, b) :: m => k == n && J.same a b && J.sameMembers l m
  | _, _ => false
end

mutual
theorem J.same_iff : ∀ a b : J, a.same b = true ↔ a = b
  | .null, b => by cases b <;> simp [J.same]
  | .num _, b => by cases b <;> simp [J.same]
  | .str _, b => by cases b <;> simp [J.same]
  | .arr l, b => by cases b <;> simp [J.same, J.sameItems_iff l]
  | .obj l, b => by cases b <;> simp [J.same, J.sameMembers_iff l]
theorem J.sameItems_iff : ∀ a b : List J, J.sameItems a b = true ↔ a = b
  | [], b => by cases b <;> simp [J.sameItems]
  | a :: l, b => by cases b <;> simp [J.sameItems, J.same_iff a, J.sameItems_iff l]
theorem J.sameMembers_iff : ∀ a b : List (String × J), J.sameMembers a b = true ↔ a = b
  | [], b => by cases b <;> simp [J.sameMembers]
  | (k, a) :: l, b => by
    cases b with
    | nil => simp [J.sameMembers]
    | cons p m => obtain ⟨n, b⟩ := p; simp [J.sameMembers, J.same_iff a, J.sameMembers_iff l]
end

instance : BEq J := ⟨J.same⟩
instance : LawfulBEq J where
  eq_of_beq h := (J.same_iff _ _).1 h
  rfl := (J.same_iff _ _).2 rfl

borrow "E3/LoomE3/Decode.lean" from skip until readValue

abbrev Reads (α : Type) := Except String (α × List Char)

namespace Round
borrow "E3/LoomE3/Decode.lean" from readValue until read
  reading "partial def readValue (" as "@[inline] def readValue (readItems : Nat → List J → List Char → Reads J) (readMembers : Nat → List (String × J) → List Char → Reads J) ("
  reading "partial def readItems (" as "@[inline] def readItems (readValue : Nat → List Char → Reads J) (readItems : Nat → List J → List Char → Reads J) ("
  reading "partial def readMembers (" as "@[inline] def readMembers (readValue : Nat → List Char → Reads J) (readMembers : Nat → List (String × J) → List Char → Reads J) ("
end Round

/-- What a function of the reader would say if its rounds were not enough. No document gets this answer (DecodeEnds.lean). -/
def noRound : String := "internal: the reader has no round left"

mutual
def readValueIn : Nat → Nat → List Char → Reads J
  | 0 => fun _ _ => .error noRound
  | n + 1 => Round.readValue (readItemsIn n) (readMembersIn n)
def readItemsIn : Nat → Nat → List J → List Char → Reads J
  | 0 => fun _ _ _ => .error noRound
  | n + 1 => Round.readItems (readValueIn n) (readItemsIn n)
def readMembersIn : Nat → Nat → List (String × J) → List Char → Reads J
  | 0 => fun _ _ _ => .error noRound
  | n + 1 => Round.readMembers (readValueIn n) (readMembersIn n)
end

/-- One value; `room` more containers may be open. A value and the rest of an array or object take two rounds for each letter at most. -/
def readValue (room : Nat) (cs : List Char) : Reads J := readValueIn (2 * cs.length + 4) room cs
def readItems (room : Nat) (acc : List J) (cs : List Char) : Reads J := readItemsIn (2 * cs.length + 4) room acc cs
def readMembers (room : Nat) (acc : List (String × J)) (cs : List Char) : Reads J := readMembersIn (2 * cs.length + 4) room acc cs

borrow "E3/LoomE3/Decode.lean" from read until build

namespace Round
borrow "E3/LoomE3/Decode.lean" from build until repeated
  reading "partial def build (" as "@[inline] def build (build : Pool → List String → String → StateT (List (String × Value)) R Value) ("
end Round

def buildIn : Nat → Pool → List String → String → StateT (List (String × Value)) R Value
  | 0 => fun _ _ _ => bad noRound
  | n + 1 => Round.build (buildIn n)

/-- Each round puts one more label of the pool on the path. -/
def build (pool : Pool) : List String → String → StateT (List (String × Value)) R Value := buildIn (pool.length + 2) pool

borrow "E3/LoomE3/Decode.lean" from repeated until Ctx

structure Ctx where
  choices : List Choice
  pool : Pool
  values : List (String × Value)
  defs : List DefDoc
  rows : Bool -- analysis and rule-selection have rows
  later : Bool -- the names of the later operations may stand in a program

borrow "E3/LoomE3/Decode.lean" from Ctx.resolve until rootGrounds

namespace Round
borrow "E3/LoomE3/Decode.lean" from rootGrounds until reservedGrounds
  reading "partial def rootGrounds (" as "@[inline] def rootGrounds (rootGrounds : Ctx → String → M Unit) ("
end Round

def rootGroundsIn : Nat → Ctx → String → M Unit
  | 0 => fun _ _ => bad noRound
  | n + 1 => Round.rootGrounds (rootGroundsIn n)

/-- Each round is a visit, and the text stops above `walkBound` visits. -/
def rootGrounds : Ctx → String → M Unit := rootGroundsIn (walkBound + 2)

namespace Round
borrow "E3/LoomE3/Decode.lean" from reservedGrounds until tag
  reading "partial def reservedGrounds (" as "@[inline] def reservedGrounds (reservedGrounds : Ctx → String → StateT (List (String × List String)) R (List String)) ("
end Round

def reservedGroundsIn : Nat → Ctx → String → StateT (List (String × List String)) R (List String)
  | 0 => fun _ _ => bad noRound
  | n + 1 => Round.reservedGrounds (reservedGroundsIn n)

/-- Each round enters one more label, and the text stops at `walkBound` labels. -/
def reservedGrounds : Ctx → String → StateT (List (String × List String)) R (List String) := reservedGroundsIn (walkBound + 2)

borrow "E3/LoomE3/Decode.lean" from tag until expr

/-- The expression at a site. `scope` holds the written binders, the innermost first; the place of a
binder there is its position in the environment. -/
@[inline] def exprRound (expr : Ctx → DefDoc → List String → J → M Expr) (cx : Ctx) (d : DefDoc) (scope : List String) (at' : J) : M Expr := do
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
    let known := [("add", PrimOp.add), ("sub", .sub), ("compare", .compare)]
    -- SOURCE compiler/m2/editions/E4/EDITION.md: "| E3-a | "["prim",op,[left,right]] for add, sub and compare" | also for the seven. Left is the number to be shifted or the dividend, right is the amount or the divisor |"
    let later := [("and", PrimOp.band), ("or", .bor), ("xor", .bxor), ("shl", .shl), ("shr", .shr), ("mul", .mul), ("divmod", .divmod)]
    let some op := (if cx.later then known ++ later else known).lookup op
      | bad s!"operation {op}"
    let left ← expr cx d scope l
    -- only here may two positions name one child
    return .prim s op left (← if l == r then pure left else expr cx d scope r)
  | .arr [.str "length", t] => return .len s (← expr cx d scope t)
  | .arr [.str "get", t, i] =>
    let t ← expr cx d scope t
    return .get s t (← expr cx d scope i)
  | _ => bad s!"node at {own}"

def exprIn : Nat → Ctx → DefDoc → List String → J → M Expr
  | 0 => fun _ _ _ _ => bad noRound
  | n + 1 => exprRound (exprIn n)

/-- Each round enters one more site of the definition. -/
def expr (cx : Ctx) (d : DefDoc) : List String → J → M Expr := exprIn (d.sites.length + 2) cx d

/-- `String.contains` searches in a way that Lean's kernel can't follow; in the list of the letters it can. So "has a dot" is asked of that list below, and it
is the same question. -/
theorem dot_same (s : String) : s.toList.contains '.' = s.contains '.' := by rw [String.contains_char_eq, List.contains_eq_mem]

namespace Round
borrow "E3/LoomE3/Decode.lean" from pattern until rule
  reading "x.contains '.'" as "x.toList.contains '.'"
  reading "partial def pattern (" as "@[inline] def pattern (pattern : Ctx → J → M (Pattern × List String)) ("
end Round

def patternIn : Nat → Ctx → J → M (Pattern × List String)
  | 0 => fun _ _ => bad noRound
  | n + 1 => Round.pattern (patternIn n)

/-- How many constructors with one child stand inside each other, and one more. -/
def patternDepth : J → Nat
  | .arr [.str "con", .str _, .num _, .arr [p]] => patternDepth p + 1
  | _ => 1

def pattern (cx : Ctx) (p : J) : M (Pattern × List String) := patternIn (patternDepth p + 1) cx p

borrow "E3/LoomE3/Decode.lean" from rule until closure
  reading "name.contains '.'" as "name.toList.contains '.'"
  reading "x.contains '.'" as "x.toList.contains '.'"

namespace Round
borrow "E3/LoomE3/Decode.lean" from closure until catalogue
  reading "partial def closure (" as "@[inline] def closure (closure : Pool → List String → String → List String) ("
end Round

def closureIn : Nat → Pool → List String → String → List String
  | 0 => fun _ seen _ => seen
  | n + 1 => Round.closure (closureIn n)

/-- Each round enters one more label of the pool. -/
def closure (pool : Pool) : List String → String → List String := closureIn (pool.length + 2) pool

/-- SOURCE reference/ocaml/PROGRAM-INPUT.md: "Install every catalogue natural and only the rooted compounds."
SOURCE reference/ocaml/PROGRAM-INPUT.md: "This field names additional roots."
SOURCE compiler/m2/editions/E3/EDITION.md: "Use pool labels except that any catalogue zero has only ["canonical","natural-zero"], including inside compounds."
The roots are the offered value, every written literal and the labels of `builtin_pool`.
A program with a division may also select the standing zero (`Names.Catalogue.zero`), so that one is installed if the pool has none. -/
def catalogue (cx : Ctx) (offered : String) (reserved : List String) : Names.Catalogue :=
  let literals := cx.defs.flatMap fun d => d.sites.filterMap fun
    | (_, .arr [.str "literal", .str r]) => some r
    | _ => none
  let rooted := (offered :: reserved ++ literals).foldl (closure cx.pool) []
  let divides := cx.defs.any fun d => d.sites.any fun (_, s) => s matches .arr [.str "prim", .str "divmod", _]
  let found := cx.pool.filterMap fun (r, e) =>
    let natural := match e with | .nat _ => true | _ => false
    if natural || rooted.contains r then
      (cx.values.lookup r).map fun v => (v, if v = .nat 0 then Names.DocName.zero else .label r)
    else none
  ⟨if divides && !found.any (·.2 == .zero) then found ++ [(.nat 0, .zero)] else found⟩

/-! ## The whole document -/

borrow "E3/LoomE3/Decode.lean" from Start until Document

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
  /-- the profile has the later operations, so its records show digits as ranges -/
  later : Bool

borrow "E3/LoomE3/Decode.lean" from Target until document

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
  let (rows, later) ← match ← get "descriptors" ds "profile" with
    | .str "a3a-pair" => pure (false, false)
    | .str "a3b-pair" => pure (true, false)
    | .str "a4-pair" => pure (true, true)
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
  let cx : Ctx := ⟨builtins ++ declared, pool, values, defs, rows, later⟩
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
  return ⟨name, selection, st.grounds, linked, start, later⟩

/-- The document that these bytes write, if there are no more of them than the page of edition 4 allows (E4-a, *Text*). It reads the very bytes: what isn't the UTF-8 form of a
text is refused, and no byte is replaced or left out. So bytes must come here as they are in the file, not through a function that makes a `String` of any bytes. -/
def documentOfBytes (bytes : ByteArray) : R Document :=
  if 8000000 < bytes.size then bad "more than 8,000,000 bytes" else
  match String.fromUTF8? bytes with
  | some text => document text
  | none => bad "not UTF-8"

/-- What is read is a text whose UTF-8 form is these bytes. -/
theorem documentOfBytes_ok {bytes : ByteArray} {d : Document} (h : documentOfBytes bytes = .ok d) :
    ∃ text : String, text.toUTF8 = bytes ∧ document text = .ok d := by
  unfold documentOfBytes String.fromUTF8? at h
  split at h
  · cases h
  split at h
  · rename_i text ht
    split at ht
    · cases ht; exact ⟨_, rfl, h⟩
    · cases ht
  · cases h

/-- What is read has at most 8,000,000 bytes. -/
theorem documentOfBytes_size {bytes : ByteArray} {d : Document} (h : documentOfBytes bytes = .ok d) : bytes.size ≤ 8000000 := by
  unfold documentOfBytes at h
  split at h
  · cases h
  · omega

end LoomE4.Decode
