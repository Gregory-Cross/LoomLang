import Text.Assumed
/-
The programs of this kind: one definition with one parameter, whose body is made of the parameter, literals and the three
operations of `prim`, one inside the other to any depth. And the tree that a text of such a program must have, by the rules
L3, L8, L10, L13, L14 of the page on the layout (LAYOUT.md of the branch guard-and-writer), for this kind.
-/
namespace LoomText
open LoomE3

/-- A body as the document writes it: occurrences, and the labels of the literals. -/
inductive Form where
  | input (occ : String)
  | lit (occ label : String)
  | prim (occ : String) (op : PrimOp) (left right : Form)
deriving Repr, DecidableEq

structure Source where
  name : String
  parameter : String
  body : Form
deriving Repr, DecidableEq

/-! ## Its meaning: the program of `LoomE3` -/

def Form.expr (d : String) (pool : String → Option Value) : Form → Expr
  | .input s => .loc ⟨d, s⟩ 0
  | .lit s l => .lit ⟨d, s⟩ ((pool l).getD .empty)
  | .prim s op a b => .prim ⟨d, s⟩ op (a.expr d pool) (b.expr d pool)

def Source.program (p : Source) (pool : String → Option Value) : Program :=
  ⟨[], [⟨p.name, 1, .plain (p.body.expr p.name pool)⟩], 0⟩

/-- The offer has a value for each literal of the body. -/
def Form.Has (pool : String → Option Value) : Form → Prop
  | .input _ => True
  | .lit _ l => ∃ v, pool l = some v
  | .prim _ _ a b => a.Has pool ∧ b.Has pool

/-! ## The tree of its text

The sites are numbered operands first, from 1; row 0 is the entry. Row i has cell i, and cell 0 is the parameter's. -/

/-- How many sites stand below the root. -/
def Form.under : Form → Nat
  | .input _ | .lit _ _ => 0
  | .prim _ _ a b => (a.under + 1) + (b.under + 1)

def opOf : PrimOp → Op
  | .add => .add | .sub => .sub | .compare => .compare

/-- The rows of a body whose first site has number n; its root is operand `position` of row `parent`. -/
def Form.rows (d : String) : Form → (n parent position : Nat) → List Row
  | .input s, n, up, k => [⟨s.toList, d.toList ++ '.' :: s.toList, none, .loc, up, k, d.toList, 0, 0, n, none⟩]
  | .lit s l, n, up, k => [⟨s.toList, d.toList ++ '.' :: s.toList, some l.toList, .lit, up, k, d.toList, 0, 0, n, none⟩]
  | .prim s op a b, n, up, k =>
    let i := n + (a.under + 1) + (b.under + 1)
    a.rows d n i 1 ++ (b.rows d (n + (a.under + 1)) i 2 ++
      [⟨s.toList, d.toList ++ '.' :: s.toList, none, opOf op, up, k, d.toList, 2, 0, i, some i⟩])

/-- The arrays `args_i`: the numbers of the two operands. -/
def Form.tables : Form → Nat → List (Nat × List Nat)
  | .input _, _ | .lit _ _, _ => []
  | .prim _ _ a b, n =>
    a.tables n ++ (b.tables (n + (a.under + 1)) ++
      [(n + (a.under + 1) + (b.under + 1), [n + a.under, n + (a.under + 1) + b.under])])

/-- The calls: the operands, the event, then the operands' cells are emptied, the last first. -/
def Form.code : Form → Nat → List Stmt
  | .input _, n | .lit _ _, n => [.orStop (.step n)]
  | .prim _ _ a b, n =>
    a.code n ++ (b.code (n + (a.under + 1)) ++
      [.orStop (.step (n + (a.under + 1) + (b.under + 1))), .orInvalid (.release (n + (a.under + 1) + b.under)),
       .orInvalid (.release (n + a.under))])

/-- What stands behind the label. -/
def ending (n : Nat) : List Stmt := [.ifFault, .sweep n, .abandon, .ifShort, .returnProject]

/-- The tree, for the digest and the list of literals that the text has. -/
def Source.tree (p : Source) (subject : Chars) (written : List Nat) : CText :=
  let root := 1 + p.body.under
  { tickets := root + 2, frame := root + 1, subject, written, tables := p.body.tables 1
    entry := p.name.toList, binder := p.name.toList ++ '.' :: p.parameter.toList
    rows := ⟨c!"entry", p.name.toList ++ '.' :: c!"entry", none, .entry, 0, 0, p.name.toList, 0, 0, 0, none⟩ :: p.body.rows p.name 1 0 0
    body := .orStop (.step 0) :: (p.body.code 1 ++
      ([.orStop (.move root), .orInvalid (.release 0), .projectOrStop, .orInvalid .releaseResult, .returnDone, .label] ++ ending (root + 1))) }

/-- The list `written` has each literal's row once. -/
def CText.writtenRight (t : CText) : Bool :=
  let literals := (List.range t.rows.length).filter fun i => (t.rows[i]?.map Row.op) = some .lit
  t.written.length = literals.length && literals.all (t.written.contains ·)

/-- Is this the text of this program? A computation on the characters. -/
def accepts (text : String) (p : Source) : Bool :=
  match read text with
  | some t => t = p.tree t.subject t.written && t.sound && t.writtenRight
  | none => false

theorem accepts_iff {text : String} {p : Source} (h : accepts text p = true) :
    ∃ t, read text = some t ∧ t = p.tree t.subject t.written ∧ t.sound = true := by
  unfold accepts at h
  split at h
  · next t ht =>
    simp only [Bool.and_eq_true, decide_eq_true_eq] at h
    exact ⟨t, ht, h.1.1, h.1.2⟩
  · contradiction

end LoomText
