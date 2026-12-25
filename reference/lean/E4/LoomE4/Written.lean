import LoomE4.Decode
/-
What a start document says, in rules that don't mention the reader. Four steps: bytes, letters, a tree, a start. Nothing here can fail, has a state or
goes through the document in an order: each rule says "if this stands there, it means that". WrittenRight.lean proves that a start which the reader
(Decode.lean) hands over is one that the file says by these rules, and that no file says two.

Left out, since no run depends on it: the labels (batch, start, build, …), the selection, `builtin_pool`, and the names that a record gives to values.

**These rules say what a document means, not whether it is allowed.** They give a start to documents that the page of edition 4 forbids (E4-a, "What the reader takes") or
that have grounds against them (E3-d). Such a document has no run: the reader refuses it. The rules don't ask
- of the file: at most 8,000,000 bytes. **Here the reader doesn't ask either**, the evaluator does;
- of the members: that all are there, and no others, such as `guard_mode` or, beside a root, `rules`; the fixed words of `export`, `scope`, `canonical` and `hash`; that the
  profile is a known one, and that it has a row for an analysis and for rules;
- of names: that they aren't empty, have no dot and aren't `entry` where that is forbidden, and that a declared choice has none of the marks;
- of the pool: that no two labels hold one content, and that what nobody uses is right too;
- of sites: that each stands at one place, and that each is on a path from a root;
- of calls: as many arguments as parameters, and at least one. Of the entry: a root and one parameter. Of a rule: one pattern for each parameter;
- of numbers of cases: that they are below the count, that none is written twice, and that all are covered. Of a planned interruption: that its place is there and has an event;
- that no choice is declared twice, unless a site or a pattern uses it.
-/
namespace LoomE4.Written
open Decode (J)

/-! ## A tree as text -/

/-- Spaces, tabs and ends of line, any number of them. -/
def Blank (cs : List Char) : Prop := ∀ c ∈ cs, c = ' ' ∨ c = '\t' ∨ c = '\n' ∨ c = '\r'

/-- A string stands between quotes as it is: no quote, no backslash, no control character is in it. -/
def Plain (s : String) : Prop := ∀ c ∈ s.toList, c ≠ '"' ∧ c ≠ '\\' ∧ 0x20 ≤ c.toNat

mutual
/-- `Text k t cs`: the letters cs write the tree t, and at most k brackets stand inside each other. -/
inductive Text : Nat → J → List Char → Prop
  | null {k} : Text k .null ['n', 'u', 'l', 'l']
  /-- a number is written with its decimal digits -/
  | num {k} (n : Nat) : Text k (.num n) (Nat.toDigits 10 n)
  | str {k s} (h : Plain s) : Text k (.str s) ('"' :: s.toList ++ ['"'])
  | arrEmpty {k b} (h : Blank b) : Text (k + 1) (.arr []) ('[' :: b ++ [']'])
  | arr {k l cs} (h : Items k l cs) : Text (k + 1) (.arr l) ('[' :: cs ++ [']'])
  | objEmpty {k b} (h : Blank b) : Text (k + 1) (.obj []) ('{' :: b ++ ['}'])
  | obj {k l cs} (h : Members k l cs) (once : (l.map (·.1)).Nodup) : Text (k + 1) (.obj l) ('{' :: cs ++ ['}'])
/-- One or more trees, with a comma between two. -/
inductive Items : Nat → List J → List Char → Prop
  | one {k t a cs b} (ha : Blank a) (h : Text k t cs) (hb : Blank b) : Items k [t] (a ++ cs ++ b)
  | more {k t a cs b l ds} (ha : Blank a) (h : Text k t cs) (hb : Blank b) (rest : Items k l ds) : Items k (t :: l) (a ++ cs ++ b ++ ',' :: ds)
/-- One or more members `"name": tree`, with a comma between two. -/
inductive Members : Nat → List (String × J) → List Char → Prop
  | one {k n t a b c cs d} (ha : Blank a) (hn : Plain n) (hb : Blank b) (hc : Blank c) (h : Text k t cs) (hd : Blank d) :
      Members k [(n, t)] (a ++ '"' :: n.toList ++ '"' :: b ++ ':' :: c ++ cs ++ d)
  | more {k n t a b c cs d l ds} (ha : Blank a) (hn : Plain n) (hb : Blank b) (hc : Blank c) (h : Text k t cs) (hd : Blank d) (rest : Members k l ds) :
      Members k ((n, t) :: l) (a ++ '"' :: n.toList ++ '"' :: b ++ ':' :: c ++ cs ++ d ++ ',' :: ds)
end

/-- The bytes are the UTF-8 form of a text that writes the tree t. -/
def File (bytes : ByteArray) (t : J) : Prop :=
  ∃ (text : String) (a cs b : List Char), text.toUTF8 = bytes ∧ text.toList = a ++ cs ++ b ∧ Blank a ∧ Text 64 t cs ∧ Blank b

/-! ## What the parts of a tree mean -/

/-- t is an object, and v its member k. No object has two members with one name. -/
def Has (t : J) (k : String) (v : J) : Prop := ∃ l, t = .obj l ∧ l.lookup k = some v

/-- `Stands pool r x`: the label r stands for the value x. -/
inductive Stands (pool : J) : String → Value → Prop
  | number {r n} (h : Has pool r (.num n)) : Stands pool r (.nat n)
  /-- the binary digits, the lowest first, and how many there are -/
  | digits {r w s n} (h : Has pool r (.arr [.str "natural", .num w, .str s])) (hw : s.toList.length = w)
      (hs : s.toList = (Nat.toDigits 2 n).reverse) : Stands pool r (.nat n)
  | tuple {r} {part : List (String × Value)} (h : Has pool r (.arr [.str "tuple", .arr (part.map fun p => .str p.1)])) (each : ∀ p ∈ part, Stands pool p.1 p.2) :
      Stands pool r (.tuple (part.map (·.2)))
  | case {r name count j r' x} (h : Has pool r (.arr [.str "case", .str name, .num count, .num j, .str r'])) (hx : Stands pool r' x) :
      Stands pool r (.case ⟨name, count⟩ j x)

/-- What a document has names for. -/
structure Names where
  choices : List Choice
  pool : J
  definitions : List (String × J)
  /-- the seven operations of edition 4 may be used -/
  later : Bool

/-- c is the only choice with this name. -/
def Names.Choice (N : Names) (name : String) (c : Choice) : Prop := N.choices.filter (·.name == name) = [c]

/-- The binder b is written in one place of the scope, the i-th counted from 0. -/
def Binds (scope : List String) (b : String) (i : Nat) : Prop := ∀ k, scope[k]? = some b ↔ k = i

def operations : List (String × PrimOp) := [("add", .add), ("sub", .sub), ("compare", .compare)]
def laterOperations : List (String × PrimOp) :=
  [("and", .band), ("or", .bor), ("xor", .bxor), ("shl", .shl), ("shr", .shr), ("mul", .mul), ("divmod", .divmod)]

mutual
/-- `Says N f sites scope t e`: in the definition f, the name of a site t writes the expression e. The scope has the names of the binders, the innermost first. -/
inductive Says (N : Names) (f : String) (sites : J) : List String → J → Expr → Prop
  | loc {scope o b i} (h : Has sites o (.arr [.str "local", .str b])) (hb : Binds scope b i) : Says N f sites scope (.str o) (.loc ⟨f, o⟩ i)
  | lit {scope o r x} (h : Has sites o (.arr [.str "literal", .str r])) (hx : Stands N.pool r x) : Says N f sites scope (.str o) (.lit ⟨f, o⟩ x)
  /-- the binder of a `let` has the name of its site -/
  | letIn {scope o a b a' b'} (h : Has sites o (.arr [.str "let", a, b])) (ha : Says N f sites scope a a') (hb : Says N f sites (s!"{f}.{o}" :: scope) b b') :
      Says N f sites scope (.str o) (.letIn ⟨f, o⟩ a' b')
  | call {scope o g i es es'} (h : Has sites o (.arr [.str "call", .str g, .arr es])) (hg : N.definitions.findIdx? (·.1 == g) = some i)
      (hs : SaysAll N f sites scope es es') : Says N f sites scope (.str o) (.call ⟨f, o⟩ i es')
  | tup {scope o es es'} (h : Has sites o (.arr [.str "tuple", .arr es])) (hs : SaysAll N f sites scope es es') : Says N f sites scope (.str o) (.tup ⟨f, o⟩ es')
  | cas {scope o name j c a a'} (h : Has sites o (.arr [.str "case", .str name, .num j, a])) (hc : N.Choice name c) (ha : Says N f sites scope a a') :
      Says N f sites scope (.str o) (.cas ⟨f, o⟩ c j a')
  | caseOf {scope o a name c arms a' arms'} (h : Has sites o (.arr [.str "case_of", a, .str name, .arr arms, .null])) (hc : N.Choice name c)
      (ha : Says N f sites scope a a') (hs : SaysArms N f sites scope s!"{f}.{o}" 0 arms arms') : Says N f sites scope (.str o) (.caseOf ⟨f, o⟩ a' c arms' none)
  | caseElse {scope o a name c arms els a' arms' els'} (h : Has sites o (.arr [.str "case_of", a, .str name, .arr arms, els])) (hc : N.Choice name c)
      (ha : Says N f sites scope a a') (hs : SaysArms N f sites scope s!"{f}.{o}" 0 arms arms') (he : Says N f sites scope els els') :
      Says N f sites scope (.str o) (.caseOf ⟨f, o⟩ a' c arms' (some els'))
  | prim {scope o name op l r l' r'} (h : Has sites o (.arr [.str "prim", .str name, .arr [l, r]]))
      (ho : (operations ++ if N.later then laterOperations else []).lookup name = some op) (hl : Says N f sites scope l l') (hr : Says N f sites scope r r') :
      Says N f sites scope (.str o) (.prim ⟨f, o⟩ op l' r')
  | len {scope o a a'} (h : Has sites o (.arr [.str "length", a])) (ha : Says N f sites scope a a') : Says N f sites scope (.str o) (.len ⟨f, o⟩ a')
  | get {scope o a b a' b'} (h : Has sites o (.arr [.str "get", a, b])) (ha : Says N f sites scope a a') (hb : Says N f sites scope b b') :
      Says N f sites scope (.str o) (.get ⟨f, o⟩ a' b')
/-- One expression for each site, in this order. -/
inductive SaysAll (N : Names) (f : String) (sites : J) : List String → List J → List Expr → Prop
  | nil {scope} : SaysAll N f sites scope [] []
  | cons {scope t e ts es} (h : Says N f sites scope t e) (rest : SaysAll N f sites scope ts es) : SaysAll N f sites scope (t :: ts) (e :: es)
/-- The branches of a case analysis from the i-th on. The binder of branch i has the name of the site with `.b` and i. -/
inductive SaysArms (N : Names) (f : String) (sites : J) : List String → String → Nat → List J → List (Nat × Expr) → Prop
  | nil {scope own i} : SaysArms N f sites scope own i [] []
  | cons {scope own i j t e ts es} (h : Says N f sites (s!"{own}.b{i}" :: scope) t e) (rest : SaysArms N f sites scope own (i + 1) ts es) :
      SaysArms N f sites scope own i (.arr [.num j, t] :: ts) ((j, e) :: es)
end

/-- `SaysPattern N t p xs`: t writes the pattern p, and xs are its variables from left to right. -/
inductive SaysPattern (N : Names) : J → Pattern → List String → Prop
  | var {x} : SaysPattern N (.arr [.str "var", .str x]) .var [x]
  | con0 {name j c} (hc : N.Choice name c) : SaysPattern N (.arr [.str "con", .str name, .num j, .arr []]) (.con0 c j) []
  | con1 {name j c t p xs} (hc : N.Choice name c) (h : SaysPattern N t p xs) : SaysPattern N (.arr [.str "con", .str name, .num j, .arr [t]]) (.con1 c j p) xs

inductive SaysPatterns (N : Names) : List J → List Pattern → List String → Prop
  | nil : SaysPatterns N [] [] []
  | cons {t p xs ts ps ys} (h : SaysPattern N t p xs) (rest : SaysPatterns N ts ps ys) : SaysPatterns N (t :: ts) (p :: ps) (xs ++ ys)

/-- The i-th rule of the definition f. Its variable x is a binder with the name f.r‹i›.x. -/
def SaysRule (N : Names) (f : String) (sites : J) (i : Nat) (t : J) (r : Rule) : Prop :=
  ∃ ps xs body, Has t "patterns" (.arr ps) ∧ Has t "body" body ∧ SaysPatterns N ps r.patterns xs ∧ xs.Nodup ∧
    Says N f sites (xs.map fun x => s!"{f}.r{i}.{x}") body r.body

inductive SaysRules (N : Names) (f : String) (sites : J) : Nat → List J → List Rule → Prop
  | nil {i} : SaysRules N f sites i [] []
  | cons {i t r ts rs} (h : SaysRule N f sites i t r) (rest : SaysRules N f sites (i + 1) ts rs) : SaysRules N f sites i (t :: ts) (r :: rs)

/-- The member f of `definitions`, whose content is t, writes the definition D. A parameter p is a binder with the name f.p. -/
inductive SaysDefinition (N : Names) (f : String) (t : J) : Def → Prop
  | plain {ps : List String} {sites root e} (hp : Has t "parameters" (.arr (ps.map .str))) (hs : Has t "sites" sites) (hr : Has t "root" root)
      (h : Says N f sites (ps.map fun p => s!"{f}.{p}") root e) : SaysDefinition N f t ⟨f, ps.length, .plain e⟩
  | ruled {ps : List String} {sites rs rules} (hp : Has t "parameters" (.arr (ps.map .str))) (hs : Has t "sites" sites) (hr : Has t "rules" (.arr rs))
      (no : ∀ v, ¬ Has t "root" v) (h : SaysRules N f sites 0 rs rules) : SaysDefinition N f t ⟨f, ps.length, .ruled rules⟩

inductive SaysDefinitions (N : Names) : List (String × J) → List Def → Prop
  | nil : SaysDefinitions N [] []
  | cons {f t D ts Ds} (h : SaysDefinition N f t D) (rest : SaysDefinitions N ts Ds) : SaysDefinitions N ((f, t) :: ts) (D :: Ds)

/-- Choices are declared as {"name": count, …} or as [["name", count], …]. -/
inductive SaysChoices : J → List Choice → Prop
  | object (cs : List Choice) : SaysChoices (.obj (cs.map fun c => (c.name, .num c.count))) cs
  | list (cs : List Choice) : SaysChoices (.arr (cs.map fun c => .arr [.str c.name, .num c.count])) cs

/-- When the run is to be interrupted. -/
inductive SaysSchedule : J → Schedule → Prop
  | never : SaysSchedule (.str "no-external-interruption") none
  | at {t f o visit after a cause} (hs : Has t "selection" (.arr [.str f, .str o, .num visit])) (ha : Has t "after" (.str after))
      (h : [("before-quote", After.beforeQuote), ("hold", .hold), ("commit", .commit)].lookup after = some a) (hc : Has t "cause" (.str cause)) :
      SaysSchedule t (some ⟨⟨f, o⟩, visit, a, cause⟩)

/-- What a run is made of. -/
structure Start where
  program : Program
  input : Value
  allowance : Pair
  schedule : Schedule

/-- The tree writes this start. -/
structure SaysStart (t : J) (s : Start) : Prop where
  names : ∃ N : Names, ∃ program declarations main context descriptors profile,
    Has t "program" program ∧ Has program "definitions" (.obj N.definitions) ∧ SaysDefinitions N N.definitions s.program.defs ∧
    Has program "entry" (.str main) ∧ N.definitions.findIdx? (·.1 == main) = some s.program.entry ∧
    Has t "declarations" declarations ∧ SaysChoices declarations s.program.declared ∧ N.choices = [option, order, truth] ++ s.program.declared ∧
    Has t "pool" N.pool ∧
    Has t "context" context ∧ Has context "descriptors" descriptors ∧ Has descriptors "profile" (.str profile) ∧ N.later = (profile == "a4-pair")
  /-- the input is the value of the label that is admitted under the offered handle -/
  input : ∃ pool handle admissions r, Has t "pool" pool ∧ Has t "offered" (.arr [.str handle]) ∧ Has t "admissions" admissions ∧ Has admissions handle (.str r) ∧
    Stands pool r s.input
  allowance : ∃ grant, Has t "grant" grant ∧ Has grant "W" (.num s.allowance.W) ∧ Has grant "C" (.num s.allowance.C)
  schedule : ∃ context schedule, Has t "context" context ∧ Has context "schedule" schedule ∧ SaysSchedule schedule s.schedule

/-- **The file writes this start.** -/
def FileSays (bytes : ByteArray) (s : Start) : Prop := ∃ t, File bytes t ∧ SaysStart t s

end LoomE4.Written
