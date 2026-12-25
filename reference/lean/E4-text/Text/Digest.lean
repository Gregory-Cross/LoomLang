import Text.Begins
/-
The digest that a text carries: SHA-256 over the subject record of the start (compiler/m2/machine/a2_subject.py, form P2-3). `accepts` takes any digest,
so a text for one program could name another one, and then an image runs the starts of that other program. `carries` compares it.

The record keeps what `Source` forgets: the order in which definitions, sites and values are written, their labels, and the names of the build. So here is the
start as it is written, `Written`; `Written.source` gives its program and `Written.record` its bytes. What stands outside: the way from the
characters of the JSON text to `Written` (Check.lean, not proved), and that two records with one digest are one record, which nobody can prove.
-/
namespace LoomText4
open LoomE4

/-! ## SHA-256 (FIPS 180-4), on numbers below 2^32, so that the kernel can compute it -/

namespace Sha

def low (n : Nat) : Nat := n % 2 ^ 32
def rot (k n : Nat) : Nat := low (n >>> k ||| n <<< (32 - k))
def small0 (n : Nat) : Nat := rot 7 n ^^^ rot 18 n ^^^ n >>> 3
def small1 (n : Nat) : Nat := rot 17 n ^^^ rot 19 n ^^^ n >>> 10
def large0 (n : Nat) : Nat := rot 2 n ^^^ rot 13 n ^^^ rot 22 n
def large1 (n : Nat) : Nat := rot 6 n ^^^ rot 11 n ^^^ rot 25 n

def constants : List Nat :=
  [0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
   0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
   0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
   0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
   0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
   0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
   0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
   0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2]

/-- The eight words of the state. -/
structure State where
  (a b c d e f g h : Nat)

def begin : State := ⟨0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19⟩

/-- The rounds of one block. `w` has the next sixteen words of its schedule. -/
def rounds : List Nat → List Nat → State → State
  | k :: ks, w0 :: w, s =>
    let next := low (small1 (w.getD 13 0) + w.getD 8 0 + small0 (w.getD 0 0) + w0)
    let x := s.h + large1 s.e + ((s.e &&& s.f) ^^^ ((0xffffffff ^^^ s.e) &&& s.g)) + k + w0
    let y := large0 s.a + ((s.a &&& s.b) ^^^ (s.a &&& s.c) ^^^ (s.b &&& s.c))
    rounds ks (w ++ [next]) ⟨low (x + y), s.a, s.b, s.c, low (s.d + x), s.e, s.f, s.g⟩
  | _, _, s => s

def words : List Nat → List Nat
  | a :: b :: c :: d :: l => (((a * 256 + b) * 256 + c) * 256 + d) :: words l
  | _ => []

/-- All blocks of the padded message, as words. -/
def blocks : (fuel : Nat) → List Nat → State → State
  | 0, _, s => s
  | fuel + 1, w, s =>
    let t := rounds constants (w.take 16) s
    blocks fuel (w.drop 16) ⟨low (s.a + t.a), low (s.b + t.b), low (s.c + t.c), low (s.d + t.d), low (s.e + t.e), low (s.f + t.f), low (s.g + t.g), low (s.h + t.h)⟩

def hexDigit (n : Nat) : Char := Char.ofNat (if n < 10 then 48 + n else 87 + n)
def hex (n : Nat) : Chars := (List.range 8).reverse.map fun i => hexDigit (n >>> (4 * i) % 16)

/-- The digest of these bytes, as the emitter prints it. -/
def digest (bytes : List Nat) : Chars :=
  let n := bytes.length
  let zeros := (119 - n % 64) % 64
  let all := bytes ++ 128 :: (List.replicate zeros 0 ++ (List.range 8).reverse.map fun i => (8 * n) >>> (8 * i) % 256)
  let s := blocks (all.length / 64) (words all) begin
  [s.a, s.b, s.c, s.d, s.e, s.f, s.g, s.h].flatMap hex

end Sha

/-! ## The record's bytes (`encode`) -/

/-- A character in UTF-8. -/
def utf8 (c : Char) : List Nat :=
  let n := c.toNat
  if n < 0x80 then [n] else if n < 0x800 then [0xc0 + n / 64, 0x80 + n % 64]
  else if n < 0x10000 then [0xe0 + n / 4096, 0x80 + n / 64 % 64, 0x80 + n % 64]
  else [0xf0 + n / 262144, 0x80 + n / 4096 % 64, 0x80 + n / 64 % 64, 0x80 + n % 64]

/-- `encode` of an atom: `A`, its length, a colon, its bytes. -/
def atom (bytes : List Nat) : List Nat := (c!"A" ++ num bytes.length ++ c!":").flatMap utf8 ++ bytes
def text' (s : String) : List Nat := atom (s.toList.flatMap utf8)
def number (n : Nat) : List Nat := atom ((num n).flatMap utf8)
/-- `encode` of a list whose items are encoded. -/
def listed (items : List (List Nat)) : List Nat := (c!"L" ++ num items.length ++ c!":").flatMap utf8 ++ items.flatten
def numbers (l : List Nat) : List Nat := listed (l.map number)

/-! ## A start as it is written -/

/-- One site: the names in it are those of the document. A binder is the written name behind the definition's and the point. -/
inductive Item where
  | loc (binder : String)
  | lit (label : String)
  | letIn (init body : String)
  | call (target : String) (args : List String)
  | prim (word : String) (left right : String)
  | tup (parts : List String)
  | get (tuple index : String)
  | len (tuple : String)
  | cas (choice : String) (number : Nat) (payload : String)
  | caseOf (subject choice : String) (arms : List (Nat × String)) (other : Option String)
deriving DecidableEq, Repr

/-- A pattern as written. -/
inductive Written.Pat where
  | var (x : String)
  | con (choice : String) (number : Nat)
  | con1 (choice : String) (number : Nat) (below : Written.Pat)

structure WrittenDefn where
  name : String
  parameters : List String
  /-- the site of the one body, not looked at in a definition by rules -/
  root : String
  sites : List (String × Item)
  /-- each with its patterns and the site of its body -/
  rules : Option (List (List Written.Pat × String))

/-- A value of the pool, as written: its labels name other ones. -/
inductive Written.Entry where
  | natural (n : Nat)
  | binary (bits : String)
  | tuple (labels : List String)
  | case (choice : String) (count number : Nat) (payload : String)

structure Written where
  entry : String
  /-- in written order -/
  defs : List WrittenDefn
  declared : List (String × Nat)
  pool : List (String × Written.Entry)
  admissions : List (String × String)
  /-- of `context`: `program`, `build`, `admission`, `admission_map` -/
  program : String
  build : String
  admission : String
  map : String
  /-- `descriptors`, in written order -/
  descriptors : List (String × String)

def Item.children : Item → List String
  | .loc _ | .lit _ => []
  | .letIn a b | .prim _ a b | .get a b => [a, b]
  | .call _ l | .tup l => l
  | .len a | .cas _ _ a => [a]
  | .caseOf a _ arms other => a :: arms.map (·.2) ++ other.toList

/-- The binders in scope at a site, the innermost first: the written name, and what the record says for it. -/
abbrev Binders := List (String × List Nat)

/-- Where a site stands in the definition's list. -/
def WrittenDefn.at (d : WrittenDefn) (s : String) : Nat := d.sites.findIdx (·.1 = s)

def WrittenDefn.start (d : WrittenDefn) : Binders := d.parameters.zipIdx.map fun (x, i) => (x, listed [text' "param", number i])

/-- The binders of a child: those of its parent, and in the body of a `let` or of an arm one more. -/
def WrittenDefn.under (d : WrittenDefn) (sc : Binders) (s : String) : Item → List (Binders × String)
  | .letIn a b => [(sc, a), ((s, listed [text' "let", number (d.at s)]) :: sc, b)]
  | .caseOf a _ arms other => (sc, a) :: arms.zipIdx.map (fun ((_, b), k) =>
      ((s ++ ".b" ++ String.ofList (num k), listed [text' "arm", number (d.at s), number k]) :: sc, b)) ++ other.toList.map (sc, ·)
  | item => item.children.map (sc, ·)

def Written.Pat.variable : Written.Pat → Option String
  | .var x => some x
  | .con _ _ => none
  | .con1 _ _ p => p.variable
def Written.Pat.record : Written.Pat → List Nat
  | .var x => listed [text' "var", text' x]
  | .con c j => listed [text' "con", text' c, number j, listed []]
  | .con1 c j p => listed [text' "con", text' c, number j, listed [p.record]]
/-- The written names of the variables of rule r, and the place of each one's pattern. -/
def ruleBinders (r : Nat) (ps : List Written.Pat) : List (String × Nat) :=
  ps.zipIdx.filterMap fun (p, i) => p.variable.map ("r" ++ String.ofList (num r) ++ "." ++ ·, i)

/-- For each site that is reached from this one the binders that it sees. -/
def WrittenDefn.seen (d : WrittenDefn) : (fuel : Nat) → Binders → String → List (String × Binders)
  | 0, _, _ => []
  | fuel + 1, sc, s => match d.sites.lookup s with
    | none => []
    | some item => (s, sc) :: (d.under sc s item).flatMap fun (sc, s) => d.seen fuel sc s

/-- The form of a site in the record (`node`): children by their places. A local names its binder by kind and place, not by its written name. -/
def WrittenDefn.node (d : WrittenDefn) (fs : List String) (seen : List (String × Binders)) (s : String) : Item → Option (List Nat)
  | .loc x => do
    let b ← (← seen.lookup s).lookup x
    -- the binder's items stand in the list of the local, so its own head goes
    return (c!"L" ++ num (1 + (if (c!"L2:".flatMap utf8).isPrefixOf b then 2 else 3)) ++ c!":").flatMap utf8 ++ text' "local" ++ b.drop 3
  | .lit l => some (listed [text' "literal", text' l])
  | .letIn a b => some (listed [text' "let", number (d.at a), number (d.at b)])
  | .call g l => if fs.contains g then some (listed [text' "call", number (fs.idxOf g), numbers (l.map d.at)]) else none
  | .prim o a b => some (listed [text' o, number (d.at a), number (d.at b)])
  | .tup l => some (listed [text' "tuple", numbers (l.map d.at)])
  | .get a b => some (listed [text' "get", number (d.at a), number (d.at b)])
  | .len a => some (listed [text' "length", number (d.at a)])
  | .cas c j a => some (listed [text' "case", text' c, number j, number (d.at a)])
  | .caseOf a c arms other => some (listed [text' "case_of", number (d.at a), text' c, listed (arms.map fun (j, b) => numbers [j, d.at b]), numbers (other.toList.map d.at)])

/-- One definition in the record: its name, its parameters, its form, its sites. For a definition by rules the third is `["rules", ..]`. -/
def WrittenDefn.record (d : WrittenDefn) (fs : List String) : Option (List Nat) := do
  let seen := match d.rules with
    | none => d.seen (d.sites.length + 1) d.start d.root
    | some rs => rs.zipIdx.flatMap fun ((ps, b), r) =>
      d.seen (d.sites.length + 1) ((ruleBinders r ps).map fun (x, i) => (x, listed [text' "rule", number r, number i])) b
  let sites ← d.sites.mapM fun (s, item) => return listed [text' s, ← d.node fs seen s item]
  let form := match d.rules with
    | none => listed [text' "root", number (d.at d.root)]
    | some rs => listed [text' "rules", listed (rs.map fun (ps, b) => listed [listed (ps.map (·.record)), number (d.at b)])]
  return listed [text' d.name, listed (d.parameters.map text'), form, listed sites]

def Written.Entry.below : Written.Entry → List String
  | .natural _ | .binary _ => []
  | .tuple l => l
  | .case _ _ _ l => [l]
def Written.Entry.record : Written.Entry → List Nat
  | .natural n => listed [text' "natural", number n]
  | .binary b => listed [text' "binary", text' b]
  | .tuple l => listed [text' "tuple", listed (l.map text')]
  | .case c k j l => listed [text' "case", text' c, number k, number j, text' l]

/-- The labels that these reach through tuples and cases (`closure`). -/
def Written.reach (w : Written) : (fuel : Nat) → List String → List String
  | 0, l => l
  | fuel + 1, l =>
    let more := ((l.flatMap fun x => ((w.pool.lookup x).map (·.below)).getD []) ++ l).eraseDups
    if more.length = l.length then l else w.reach fuel more

/-- The bytes of the subject record. None if a name in it has no meaning. -/
def Written.record (w : Written) : Option (List Nat) := do
  let fs := w.defs.map (·.name)
  let defs ← w.defs.mapM (·.record fs)
  let literals := w.defs.zipIdx.flatMap fun (d, f) => d.sites.zipIdx.filterMap fun ((_, item), s) => match item with | .lit l => some (f, s, l) | _ => none
  let labels := w.reach w.pool.length (literals.map (·.2.2)).eraseDups
  return listed [text' "P2-3", atom (listed [text' w.program, number (fs.idxOf w.entry), listed defs]),
    listed (w.declared.map fun (n, k) => listed [text' n, number k]), listed (literals.map fun (f, s, l) => listed [number f, number s, text' l]),
    listed ((w.pool.filter fun x => labels.contains x.1).map fun (l, e) => listed [text' l, e.record]), text' ((w.descriptors.lookup "profile").getD ""), text' w.build,
    listed (w.descriptors.map fun (a, b) => listed [text' a, text' b]), listed [text' w.admission, text' w.map],
    listed (w.admissions.map fun (a, b) => listed [text' a, text' b])]

/-! ## Its program -/

def primOf : String → Option PrimOp
  | "add" => some .add | "sub" => some .sub | "compare" => some .compare | "mul" => some .mul | "divmod" => some .divmod
  | "shl" => some .shl | "shr" => some .shr | "and" => some .band | "or" => some .bor | "xor" => some .bxor | _ => none

/-- The form at a site. `fs`: the definitions by their numbers in the text. `scope`: the names in scope, the innermost first. -/
def WrittenDefn.form (d : WrittenDefn) (fs : List String) (choices : List (String × Nat)) : (fuel : Nat) → (scope : List String) → String → Option Form
  | 0, _, _ => none
  | fuel + 1, sc, s => do
    let child := d.form fs choices fuel
    let choice (c : String) : Option Choice := (choices.lookup c).map (⟨c, ·⟩)
    match ← d.sites.lookup s with
    | .loc x => if sc.contains x then return .loc s (sc.idxOf x) else none
    | .lit l => return .lit s l
    | .letIn a b => return .letIn s (← child sc a) (← child (s :: sc) b)
    | .call g l => if fs.contains g then return .op s (.call (fs.idxOf g)) ((← l.mapM (child sc)).foldr .cons .nil) else none
    | .prim o a b => return .op s (.prim (← primOf o)) (.cons (← child sc a) (.cons (← child sc b) .nil))
    | .tup l => return .op s .tup ((← l.mapM (child sc)).foldr .cons .nil)
    | .get a b => return .op s .get (.cons (← child sc a) (.cons (← child sc b) .nil))
    | .len a => return .op s .len (.cons (← child sc a) .nil)
    | .cas c j a => return .op s (.cas (← choice c) j) (.cons (← child sc a) .nil)
    | .caseOf a c arms other =>
      let last ← match other with | none => some Paths.nil | some e => (child sc e).map .els
      let arms ← arms.zipIdx.mapM fun ((j, e), k) => return (j, ← child ((s ++ ".b" ++ String.ofList (num k)) :: sc) e)
      return .caseOf s (← child sc a) (← choice c) (arms.foldr (fun (j, e) ps => .arm j e ps) last)

def Written.Pat.shape (choices : List (String × Nat)) : Written.Pat → Option Shape
  | .var x => some (.var x)
  | .con c j => (choices.lookup c).map fun k => .con0 ⟨c, k⟩ j
  | .con1 c j p => do return .con1 ⟨c, ← choices.lookup c⟩ j (← p.shape choices)

def WrittenDefn.doing (d : WrittenDefn) (fs : List String) (choices : List (String × Nat)) : Option Doing :=
  match d.rules with
  | none => (d.form fs choices (d.sites.length + 1) d.parameters d.root).map .plain
  | some rs => do
    let rs ← rs.zipIdx.mapM fun ((ps, b), r) =>
      return ⟨← ps.mapM (·.shape choices), ← d.form fs choices (d.sites.length + 1) ((ruleBinders r ps).map (·.1)) b⟩
    return .ruled rs

/-- The program: the entry first, the others in the order of their names (L1). -/
def Written.source (w : Written) : Option Source := do
  let first ← w.defs.find? (·.name = w.entry)
  let others := (w.defs.filter (·.name ≠ w.entry)).foldr (fun d l => placed d l) []
  let fs := w.entry :: others.map (·.name)
  let choices := [("option", 2), ("order", 3), ("truth", 2)] ++ w.declared
  return ⟨w.declared, ← (first :: others).mapM fun d => return ⟨d.name, d.parameters, ← d.doing fs choices⟩⟩
where
  placed (d : WrittenDefn) : List WrittenDefn → List WrittenDefn
    | [] => [d]
    | x :: l => if before d.name.toList x.name.toList then d :: x :: l else x :: placed d l

/-! ## The comparison -/

/-- The digest of the start's record. -/
def Written.digest (w : Written) : Option Chars := w.record.map Sha.digest

/-- Does the text name the digest of this start's record? -/
def carries (text : String) (w : Written) : Bool :=
  match read text, w.digest with
  | some t, some h => t.subject = h
  | _, _ => false

/-- For the kernel, as `accepts_chars` is: the digest that these characters name. -/
def subjectOf (l : Chars) : Option Chars := ((guess l).filter fun t => t.plain && t.print = l).map CText.subject

theorem carries_chars {text : String} {l h : Chars} (e : text.toList = l) (a : subjectOf l = some h) (w : Written) :
    carries text w = decide (w.digest = some h) := by
  unfold subjectOf at a; subst e
  obtain ⟨t, h1, h2⟩ := Option.map_eq_some_iff.1 a
  unfold carries
  rw [show read text = some t from h1]
  cases w.digest with
  | none => simp
  | some d => simp [h2, eq_comm]

/-- Is it the text of this start's program, with its digest? -/
def belongs (text : String) (w : Written) : Bool :=
  match w.source with
  | some p => accepts text p && carries text w
  | none => false

theorem belongs_iff {text : String} {w : Written} (h : belongs text w = true) :
    ∃ p t d, w.source = some p ∧ accepts text p = true ∧ read text = some t ∧ w.digest = some d ∧ t.subject = d := by
  unfold belongs at h
  split at h
  · next p hp =>
    simp only [Bool.and_eq_true] at h
    obtain ⟨ok, h⟩ := h
    unfold carries at h
    split at h
    · next t d ht hd => exact ⟨p, t, d, hp, ok, ht, hd, by simpa using h⟩
    · cases h
  · cases h

/-- **A text that belongs to a start runs the starts with the digest of its record, and no others.** If a run closes with exit 0, the start has this digest, and the
record is the one that the language prescribes for the start's program. -/
theorem belongs_right (text : String) (w : Written) (ok : belongs text w = true) : ∃ p, w.source = some p ∧
    ∀ (C : Computer), Starts C → ∀ s : Start, ((p.program s.pool).admitted && (p.program s.pool).screened) = true → C.exit text s = 0 →
      C.last text s = some .report ∨ C.last text s = some .projection ∧ some s.rest.subject.toList = w.digest ∧
        ∃ o, s.offer = some o ∧ C.record text s = some (outcome (p.program s.pool) s.schedule o.input o.allowance) := by
  obtain ⟨p, t, d, hp, acc, ht, hd, same⟩ := belongs_iff ok
  refine ⟨p, hp, fun C A s program done => (start_right text p acc C A s program done).imp id fun ⟨last, r⟩ => ⟨last, ?_, r⟩⟩
  obtain ⟨t', ht', laid⟩ := accepts_iff acc
  rw [ht] at ht'; cases ht'
  have := (A.s_run ht ⟨p, laid⟩ done last).1
  simp only [CText.orderly, Bool.and_eq_true, decide_eq_true_eq] at this
  rw [hd, this.1.1.1, same]

/-- And a text that carries another digest never closes a run of a start with this one. -/
theorem foreign (text : String) (p : Source) (ok : accepts text p = true) (w : Written) (other : carries text w = false) (C : Computer) (A : Starts C) (s : Start)
    (mine : some s.rest.subject.toList = w.digest) (done : C.exit text s = 0) : C.last text s = some .report := by
  obtain ⟨t, ht, laid⟩ := accepts_iff ok
  refine (A.s_last ht ⟨p, laid⟩ done).resolve_right fun last => ?_
  have := (A.s_run ht ⟨p, laid⟩ done last).1
  simp only [CText.orderly, Bool.and_eq_true, decide_eq_true_eq] at this
  rw [carries, ht, ← mine] at other
  simp [this.1.1.1] at other

end LoomText4
