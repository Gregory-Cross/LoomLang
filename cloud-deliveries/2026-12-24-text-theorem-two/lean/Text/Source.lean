import Text.CText
import LoomE3.Total
/-
The programs of this kind: one definition with one parameter and a body of locals, literals, `let`, `prim`, `tuple`, `get`,
`length` and `case`, one inside the other to any depth; a site that stands at both places of a `prim` is written here twice, as in
`LoomE3`. And the tree that a text of such a program must have, by the rules L2 to L4, L8 to L11, L13 to L15 of
compiler/m2/machine/LAYOUT.md, for this kind.
-/
namespace LoomText
open LoomE3

mutual
/-- A body as the document writes it: occurrences, and the labels of the literals. A local is the place of its binder, the innermost
`let` first and the parameter last. `op` has the forms that obtain their children and then make one event. -/
inductive Form where
  | loc (occ : String) (i : Nat)
  | lit (occ label : String)
  | letIn (occ : String) (init body : Form)
  | op (occ : String) (what : LoomE3.Op) (args : Forms)
/-- A list of them. -/
inductive Forms where
  | nil
  | cons (e : Form) (es : Forms)
end

structure Source where
  /-- as the document writes them: name and count -/
  declared : List (String × Nat)
  name : String
  parameter : String
  body : Form

/-! ## Its meaning: the program of `LoomE3` -/

/-- The form of the document. With another number of children than it takes there is none (`Form.Fits` excludes it). -/
def exprOf (s : Site) : LoomE3.Op → List Expr → Expr
  | .prim o, [a, b] => .prim s o a b
  | .tup, es => .tup s es
  | .cas c j, [a] => .cas s c j a
  | .len, [a] => .len s a
  | .get, [a, b] => .get s a b
  | _, _ => .lit s .empty

/-- How many children an operation takes. -/
def takes : LoomE3.Op → Nat → Bool
  | .prim _, n | .get, n => n = 2
  | .cas _ _, n | .len, n => n = 1
  | .tup, _ => true
  | .call _, _ => false

mutual
def Form.expr (d : String) (pool : String → Option Value) : Form → Expr
  | .loc s i => .loc ⟨d, s⟩ i
  | .lit s l => .lit ⟨d, s⟩ ((pool l).getD .empty)
  | .letIn s a e => .letIn ⟨d, s⟩ (a.expr d pool) (e.expr d pool)
  | .op s o es => exprOf ⟨d, s⟩ o (es.exprs d pool)
def Forms.exprs (d : String) (pool : String → Option Value) : Forms → List Expr
  | .nil => []
  | .cons e es => e.expr d pool :: es.exprs d pool
end

def Source.program (p : Source) (pool : String → Option Value) : Program :=
  ⟨p.declared.map fun (n, k) => ⟨n, k⟩, [⟨p.name, 1, .plain (p.body.expr p.name pool)⟩], 0⟩

mutual
/-- The offer has a value for each literal of the body. -/
def Form.Has (pool : String → Option Value) : Form → Prop
  | .loc _ _ => True
  | .lit _ l => ∃ v, pool l = some v
  | .letIn _ a e => a.Has pool ∧ e.Has pool
  | .op _ _ es => es.Has pool
def Forms.Has (pool : String → Option Value) : Forms → Prop
  | .nil => True
  | .cons e es => e.Has pool ∧ es.Has pool
end

/-! ## The tree of its text: numbers

The sites are numbered operands first, from 1; row 0 is the entry. Cell 0 is the parameter's; then come the variables, then the
temporaries. A form gets three numbers: n for its first row, v for its first variable, b for its first temporary. -/

mutual
/-- How many rows. -/
def Form.size : Form → Nat
  | .loc _ _ | .lit _ _ => 1
  | .letIn _ a e => a.size + e.size + 1
  | .op _ _ es => es.size + 1
def Forms.size : Forms → Nat
  | .nil => 0
  | .cons e es => e.size + es.size
end
mutual
/-- How many variables. -/
def Form.lets : Form → Nat
  | .loc _ _ | .lit _ _ => 0
  | .letIn _ a e => a.lets + 1 + e.lets
  | .op _ _ es => es.lets
def Forms.lets : Forms → Nat
  | .nil => 0
  | .cons e es => e.lets + es.lets
end
mutual
/-- How many temporaries: one for each site but the bodies of lets, which use that of the `let`. -/
def Form.temps : Form → Nat
  | .loc _ _ | .lit _ _ => 1
  | .letIn _ a e => a.temps + e.temps
  | .op _ _ es => es.temps + 1
def Forms.temps : Forms → Nat
  | .nil => 0
  | .cons e es => e.temps + es.temps
end
def Forms.count : Forms → Nat
  | .nil => 0
  | .cons _ es => es.count + 1

/-- The rows of the forms themselves, and the cells of their values. -/
def Forms.roots : Forms → Nat → List Nat
  | .nil, _ => []
  | .cons e es, n => (n + e.size - 1) :: es.roots (n + e.size)
def Forms.dests : Forms → Nat → List Nat
  | .nil, _ => []
  | .cons e es, b => (b + e.temps - 1) :: es.dests (b + e.temps)

/-! ## The tree of its text: rows, arrays, calls -/

def opOf : LoomE3.Op → Op
  | .prim .add => .add | .prim .sub => .sub | .prim .compare => .compare
  | .tup => .tuple | .cas _ _ => .cas | .len => .length | .get => .get
  | .call _ => .entry

/-- The two columns of a case. -/
def tagOf (choices : List (Chars × Nat)) : LoomE3.Op → Nat × Nat
  | .cas c j => (choices.findIdx (· == (c.name.toList, c.count)), j)
  | _ => (0, 0)

def rowOf (d s : String) (label : Option Chars) (op : Op) (up k arity binding dest : Nat) (args : Option Nat) (binder : Nat) (tag : Nat × Nat) : Row :=
  ⟨s.toList, d.toList ++ '.' :: s.toList, label, op, up, k, d.toList, arity, binding, dest, args, binder, tag.1, tag.2⟩

/-- Where the variables that can be read here lie: for each its cell and the row of its `let`, the innermost first. The last is the
parameter, with row 0. -/
abbrev Scope := List (Nat × Nat)

mutual
/-- The rows of a form; its root is operand k of row `up`. -/
def Form.rows (d : String) (ch : List (Chars × Nat)) : Form → (sc : Scope) → (n v b up k : Nat) → List Row
  | .loc s i, sc, _, _, b, up, k => [rowOf d s none .loc up k 0 (sc.getD i (0, 0)).1 b none (sc.getD i (0, 0)).2 (0, 0)]
  | .lit s l, _, _, _, b, up, k => [rowOf d s (some l.toList) .lit up k 0 0 b none 0 (0, 0)]
  | .letIn s a e, sc, n, v, b, up, k =>
    let i := n + a.size + e.size
    a.rows d ch sc n v b i 1 ++ (e.rows d ch ((v + a.lets, i) :: sc) (n + a.size) (v + a.lets + 1) (b + a.temps) i 2 ++
      [rowOf d s none .letIn up k 2 (v + a.lets) (b + a.temps + e.temps - 1) (some i) 0 (0, 0)])
  | .op s o es, sc, n, v, b, up, k =>
    let i := n + es.size
    es.rows d ch sc n v b i 1 ++ [rowOf d s none (opOf o) up k es.count 0 (b + es.temps) (if es.count = 0 then none else some i) 0 (tagOf ch o)]
def Forms.rows (d : String) (ch : List (Chars × Nat)) : Forms → (sc : Scope) → (n v b up k : Nat) → List Row
  | .nil, _, _, _, _, _, _ => []
  | .cons e es, sc, n, v, b, up, k => e.rows d ch sc n v b up k ++ es.rows d ch sc (n + e.size) (v + e.lets) (b + e.temps) up (k + 1)
end

mutual
/-- The arrays `args_i`: the rows of the operands. -/
def Form.tables : Form → Nat → List (Nat × List Nat)
  | .loc _ _, _ | .lit _ _, _ => []
  | .letIn _ a e, n =>
    a.tables n ++ (e.tables (n + a.size) ++ [(n + a.size + e.size, [n + a.size - 1, n + a.size + e.size - 1])])
  | .op _ _ es, n => es.tables n ++ (if es.count = 0 then [] else [(n + es.size, es.roots n)])
def Forms.tables : Forms → Nat → List (Nat × List Nat)
  | .nil, _ => []
  | .cons e es, n => e.tables n ++ es.tables (n + e.size)
end

mutual
/-- The names of the variables, in the order of their cells. -/
def Form.names (d : String) : Form → List Chars
  | .loc _ _ | .lit _ _ => []
  | .letIn s a e => a.names d ++ (d.toList ++ '.' :: s.toList) :: e.names d
  | .op _ _ es => es.names d
def Forms.names (d : String) : Forms → List Chars
  | .nil => []
  | .cons e es => e.names d ++ es.names d
end

/-- The cells are emptied, the last first. -/
def releases (l : List Nat) : List Stmt := l.reverse.map fun i => .orInvalid (.release i)

mutual
/-- The calls: the operands, the event, then the operands' cells are emptied. Of a `let`: the first part, the move into the variable, the
body, then the variable is emptied. -/
def Form.code : Form → (n v b : Nat) → List Stmt
  | .loc _ _, n, _, _ | .lit _ _, n, _, _ => [.orStop (.step n)]
  | .letIn _ a e, n, v, b =>
    a.code n v b ++ (.orStop (.bind (n + a.size + e.size)) ::
      (e.code (n + a.size) (v + a.lets + 1) (b + a.temps) ++ [.orInvalid (.release (v + a.lets))]))
  | .op _ _ es, n, v, b => es.code n v b ++ (.orStop (.step (n + es.size)) :: releases (es.dests b))
def Forms.code : Forms → (n v b : Nat) → List Stmt
  | .nil, _, _, _ => []
  | .cons e es, n, v, b => e.code n v b ++ es.code (n + e.size) (v + e.lets) (b + e.temps)
end

/-- What stands behind the label. -/
def ending (n : Nat) : List Stmt := [.ifFault, .sweep n, .abandon, .ifShort, .returnProject]

/-- Smaller by the code points, which for the names that `read` takes is by the bytes. -/
def before : Chars → Chars → Bool
  | [], _ => true
  | _ :: _, [] => false
  | a :: as, b :: bs => a.toNat < b.toNat || (a = b && before as bs)
def insert (x : Chars × Nat) : List (Chars × Nat) → List (Chars × Nat)
  | [] => [x]
  | y :: l => if before x.1 y.1 then x :: y :: l else y :: insert x l
/-- The built-in choices, then the program's own by their names. -/
def Source.choices (p : Source) : List (Chars × Nat) :=
  [(c!"option", 2), (c!"order", 3), (c!"truth", 2)] ++ (p.declared.map fun (n, k) => (n.toList, k)).foldr insert []

/-- For each row the first with the same place. -/
def firsts (rows : List Row) : List Nat := rows.map fun r => rows.findIdx (·.place = r.place)

/-- The tree, for the digest, the profile and the list of literals that the text has. -/
def Source.tree (p : Source) (subject : Chars) (profile : Profile) (written : List Nat) : CText :=
  let e := p.body
  let root := e.lets + e.temps
  let rows := rowOf p.name "entry" none .entry 0 0 0 0 0 none 0 (0, 0) :: e.rows p.name p.choices [(0, 0)] 1 1 (1 + e.lets) 0 0
  { tickets := root + 2, frame := root + 1, subject, profile, written, tables := e.tables 1
    declared := p.declared.map fun (n, k) => (n.toList, k), choices := p.choices
    first := if firsts rows = List.range rows.length then none else some (firsts rows)
    entry := p.name.toList, binder := p.name.toList ++ '.' :: p.parameter.toList
    variables := e.names p.name
    rows
    body := .orStop (.step 0) :: (e.code 1 1 (1 + e.lets) ++
      ([.orStop (.move root), .orInvalid (.release 0), .projectOrStop, .orInvalid .releaseResult, .returnDone, .label] ++ ending (root + 1))) }

/-! ## What else is asked of a program and its text -/

mutual
/-- Each local has its binder, each form its number of children, and each written case a choice of the table with this alternative. -/
def Form.fits (ch : List (Chars × Nat)) : Form → (scope : Nat) → Bool
  | .loc _ i, m => i < m
  | .lit _ _, _ => true
  | .letIn _ a e, m => a.fits ch m && e.fits ch (m + 1)
  | .op _ o es, m => takes o es.count && es.fits ch m &&
    match o with
    | .cas c j => ch.contains (c.name.toList, c.count) && j < c.count
    | _ => true
def Forms.fits (ch : List (Chars × Nat)) : Forms → (scope : Nat) → Bool
  | .nil, _ => true
  | .cons e es, m => e.fits ch m && es.fits ch m
end

/-- The list `written` has the row of each literal's first copy once. -/
def CText.writtenRight (t : CText) : Bool :=
  let first := t.first.getD (List.range t.rows.length)
  let literals := (List.range t.rows.length).filter fun i => (t.rows[i]?.map Row.op) = some .lit && first[i]? = some i
  t.written.length = literals.length && literals.all (t.written.contains ·)

/-- The numbers of a text stay inside its arrays, and there are tickets enough. -/
def Call.inside (t : CText) : Call → Bool
  | .step i | .bind i => i < t.rows.length
  | .release i | .clean i | .move i => i < t.frame
  | _ => true
def Stmt.inside (t : CText) : Stmt → Bool
  | .orStop c | .orInvalid c => c.inside t
  | .sweep n => n ≤ t.frame
  | _ => true
def CText.sound (t : CText) : Bool :=
  t.frame < t.tickets && t.rows.all (fun r => r.dest < t.frame && r.binding < t.frame && r.binder < t.rows.length) &&
  t.tables.all (fun (_, l) => l.all (· < t.rows.length)) && t.body.all (·.inside t)

/-- `t` is the tree of the text of p. -/
def Source.laid (p : Source) (t : CText) : Bool :=
  t = p.tree t.subject t.profile t.written && p.body.fits p.choices 1 && t.writtenRight && t.sound

/-- Is this the text of this program? A computation on the characters. -/
def accepts (text : String) (p : Source) : Bool :=
  match read text with
  | some t => p.laid t
  | none => false

theorem accepts_iff {text : String} {p : Source} (h : accepts text p = true) : ∃ t, read text = some t ∧ p.laid t = true := by
  unfold accepts at h
  split at h
  · next t ht => exact ⟨t, ht, h⟩
  · contradiction

end LoomText
