import Text.CText
import LoomE3.Admission
/-
The programs of this kind: one definition with one parameter and a body of locals, literals, `let`, `prim`, `tuple`, `get`,
`length`, `case` and `case_of`, one inside the other to any depth; a site that stands at both places of a `prim` is written here
twice, as in `LoomE3`. And the tree that a text of such a program must have, by the rules L2 to L4, L8 to L11, L13 to L15 of
compiler/m2/machine/LAYOUT.md, for this kind.
-/
namespace LoomText
open LoomE3

mutual
/-- A body as the document writes it: occurrences, and the labels of the literals. A local is the place of its binder, the innermost
`let` or arm first and the parameter last. `op` has the forms that obtain their children and then make one event. -/
inductive Form where
  | loc (occ : String) (i : Nat)
  | lit (occ label : String)
  | letIn (occ : String) (init body : Form)
  | op (occ : String) (what : LoomE3.Op) (args : Forms)
  | caseOf (occ : String) (subject : Form) (c : Choice) (paths : Paths)
/-- A list of them. -/
inductive Forms where
  | nil
  | cons (e : Form) (es : Forms)
/-- The paths of a choice: the arms in written order, each with its alternative, and then perhaps an else. -/
inductive Paths where
  | nil
  | els (e : Form)
  | arm (j : Nat) (e : Form) (ps : Paths)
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
  | .caseOf s e c ps => .caseOf ⟨d, s⟩ (e.expr d pool) c (ps.arms d pool) (ps.other d pool)
def Forms.exprs (d : String) (pool : String → Option Value) : Forms → List Expr
  | .nil => []
  | .cons e es => e.expr d pool :: es.exprs d pool
def Paths.arms (d : String) (pool : String → Option Value) : Paths → List (Nat × Expr)
  | .nil | .els _ => []
  | .arm j e ps => (j, e.expr d pool) :: ps.arms d pool
def Paths.other (d : String) (pool : String → Option Value) : Paths → Option Expr
  | .nil => none
  | .els e => some (e.expr d pool)
  | .arm _ _ ps => ps.other d pool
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
  | .caseOf _ e _ ps => e.Has pool ∧ ps.Has pool
def Forms.Has (pool : String → Option Value) : Forms → Prop
  | .nil => True
  | .cons e es => e.Has pool ∧ es.Has pool
def Paths.Has (pool : String → Option Value) : Paths → Prop
  | .nil => True
  | .els e => e.Has pool
  | .arm _ e ps => e.Has pool ∧ ps.Has pool
end

/-! ## The tree of its text: numbers

The sites are numbered operands first, from 1; row 0 is the entry. Cell 0 is the parameter's; then come the variables, then the
temporaries. A form gets four numbers: n for its first row, v for its first variable, b for its first temporary, and w for the cell
of its value. The form around it gives w: of the body of a `let` it is that of the `let`, of a path that of the choice (L10); of any
other form it is the cell behind its own temporaries. -/

mutual
/-- How many rows. -/
def Form.size : Form → Nat
  | .loc _ _ | .lit _ _ => 1
  | .letIn _ a e => a.size + e.size + 1
  | .op _ _ es => es.size + 1
  | .caseOf _ e _ ps => e.size + ps.size + 1
def Forms.size : Forms → Nat
  | .nil => 0
  | .cons e es => e.size + es.size
def Paths.size : Paths → Nat
  | .nil => 0
  | .els e => e.size
  | .arm _ e ps => e.size + ps.size
end
mutual
/-- How many cells for variables. The paths of a choice use the same ones; an arm's own comes before those in its body (L9). -/
def Form.lets : Form → Nat
  | .loc _ _ | .lit _ _ => 0
  | .letIn _ a e => a.lets + 1 + e.lets
  | .op _ _ es => es.lets
  | .caseOf _ e _ ps => e.lets + ps.lets
def Forms.lets : Forms → Nat
  | .nil => 0
  | .cons e es => e.lets + es.lets
def Paths.lets : Paths → Nat
  | .nil => 0
  | .els e => e.lets
  | .arm _ e ps => max (1 + e.lets) ps.lets
end
mutual
/-- How many temporaries, without the cell of its value. The subject of a choice and each of its paths begin with the same one (L10). -/
def Form.temps : Form → Nat
  | .loc _ _ | .lit _ _ => 0
  | .letIn _ a e => a.temps + 1 + e.temps
  | .op _ _ es => es.temps
  | .caseOf _ e _ ps => max (e.temps + 1) ps.temps
/-- Those of operands, with the cells of their values. -/
def Forms.temps : Forms → Nat
  | .nil => 0
  | .cons e es => e.temps + 1 + es.temps
def Paths.temps : Paths → Nat
  | .nil => 0
  | .els e => e.temps
  | .arm _ e ps => max e.temps ps.temps
end
mutual
/-- How many choices can have a running subject at once (L14). -/
def Form.subjects : Form → Nat
  | .loc _ _ | .lit _ _ => 0
  | .letIn _ a e => max a.subjects e.subjects
  | .op _ _ es => es.subjects
  | .caseOf _ e _ ps => max (e.subjects + 1) ps.subjects
def Forms.subjects : Forms → Nat
  | .nil => 0
  | .cons e es => max e.subjects es.subjects
def Paths.subjects : Paths → Nat
  | .nil => 0
  | .els e => e.subjects
  | .arm _ e ps => max e.subjects ps.subjects
end
def Forms.count : Forms → Nat
  | .nil => 0
  | .cons _ es => es.count + 1
def Paths.count : Paths → Nat
  | .nil => 0
  | .els _ => 1
  | .arm _ _ ps => ps.count + 1
/-- How many arms. -/
def Paths.armed : Paths → Nat
  | .nil | .els _ => 0
  | .arm _ _ ps => ps.armed + 1

/-- The rows of the forms themselves, and the cells of their values. -/
def Forms.roots : Forms → Nat → List Nat
  | .nil, _ => []
  | .cons e es, n => (n + e.size - 1) :: es.roots (n + e.size)
def Forms.dests : Forms → Nat → List Nat
  | .nil, _ => []
  | .cons e es, b => (b + e.temps) :: es.dests (b + e.temps + 1)
def Paths.roots : Paths → Nat → List Nat
  | .nil, _ => []
  | .els e, n => [n + e.size - 1]
  | .arm _ e ps, n => (n + e.size - 1) :: ps.roots (n + e.size)

/-! ## The tree of its text: rows, arrays, calls -/

def opOf : LoomE3.Op → Op
  | .prim .add => .add | .prim .sub => .sub | .prim .compare => .compare
  | .tup => .tuple | .cas _ _ => .cas | .len => .length | .get => .get
  | .call _ => .entry

/-- The number of a choice in the array `choices`. -/
def numberOf (choices : List (Chars × Nat)) (c : Choice) : Nat := choices.findIdx (· == (c.name.toList, c.count))

/-- The two columns of a case. -/
def tagOf (choices : List (Chars × Nat)) : LoomE3.Op → Nat × Nat
  | .cas c j => (numberOf choices c, j)
  | _ => (0, 0)

def rowOf (d s : String) (label : Option Chars) (op : Op) (up k arity binding dest : Nat) (args : Option Nat) (binder : Nat) (tag : Nat × Nat)
    (arms : Option Nat) : Row :=
  ⟨s.toList, d.toList ++ '.' :: s.toList, label, op, up, k, d.toList, arity, binding, dest, args, binder, tag.1, tag.2, arms⟩

/-- Where the variables that can be read here lie: for each its cell and the row of its `let` or `case_of`, the innermost first. The last
is the parameter, with row 0. -/
abbrev Scope := List (Nat × Nat)

mutual
/-- The rows of a form; its root is operand k of row `up`. -/
def Form.rows (d : String) (ch : List (Chars × Nat)) : Form → (sc : Scope) → (n v b w up k : Nat) → List Row
  | .loc s i, sc, _, _, _, w, up, k => [rowOf d s none .loc up k 0 (sc.getD i (0, 0)).1 w none (sc.getD i (0, 0)).2 (0, 0) none]
  | .lit s l, _, _, _, _, w, up, k => [rowOf d s (some l.toList) .lit up k 0 0 w none 0 (0, 0) none]
  | .letIn s a e, sc, n, v, b, w, up, k =>
    let i := n + a.size + e.size
    a.rows d ch sc n v b (b + a.temps) i 1 ++ (e.rows d ch ((v + a.lets, i) :: sc) (n + a.size) (v + a.lets + 1) (b + a.temps + 1) w i 2 ++
      [rowOf d s none .letIn up k 2 (v + a.lets) w (some i) 0 (0, 0) none])
  | .op s o es, sc, n, v, b, w, up, k =>
    let i := n + es.size
    es.rows d ch sc n v b i 1 ++ [rowOf d s none (opOf o) up k es.count 0 w (if es.count = 0 then none else some i) 0 (tagOf ch o) none]
  | .caseOf s e c ps, sc, n, v, b, w, up, k =>
    let i := n + e.size + ps.size
    e.rows d ch sc n v b (b + e.temps) i 1 ++ (ps.rows d ch i sc (n + e.size) (v + e.lets) b w 2 ++
      [rowOf d s none .analysis up k (ps.count + 1) 0 w (some i) 0 (numberOf ch c, ps.armed) (if ps.armed = 0 then none else some i)])
def Forms.rows (d : String) (ch : List (Chars × Nat)) : Forms → (sc : Scope) → (n v b up k : Nat) → List Row
  | .nil, _, _, _, _, _, _ => []
  | .cons e es, sc, n, v, b, up, k =>
    e.rows d ch sc n v b (b + e.temps) up k ++ es.rows d ch sc (n + e.size) (v + e.lets) (b + e.temps + 1) up (k + 1)
/-- i is the row of the choice, k the place of the first of the paths among its operands. -/
def Paths.rows (d : String) (ch : List (Chars × Nat)) (i : Nat) : Paths → (sc : Scope) → (n v b w k : Nat) → List Row
  | .nil, _, _, _, _, _, _ => []
  | .els e, sc, n, v, b, w, k => e.rows d ch sc n v b w i k
  | .arm _ e ps, sc, n, v, b, w, k => e.rows d ch ((v, i) :: sc) n (v + 1) b w i k ++ ps.rows d ch i sc (n + e.size) v b w (k + 1)
end

mutual
/-- The arrays `args_i`: the rows of the operands. -/
def Form.tables : Form → Nat → List (Nat × List Nat)
  | .loc _ _, _ | .lit _ _, _ => []
  | .letIn _ a e, n =>
    a.tables n ++ (e.tables (n + a.size) ++ [(n + a.size + e.size, [n + a.size - 1, n + a.size + e.size - 1])])
  | .op _ _ es, n => es.tables n ++ (if es.count = 0 then [] else [(n + es.size, es.roots n)])
  | .caseOf _ e _ ps, n => e.tables n ++ (ps.tables (n + e.size) ++ [(n + e.size + ps.size, (n + e.size - 1) :: ps.roots (n + e.size))])
def Forms.tables : Forms → Nat → List (Nat × List Nat)
  | .nil, _ => []
  | .cons e es, n => e.tables n ++ es.tables (n + e.size)
def Paths.tables : Paths → Nat → List (Nat × List Nat)
  | .nil, _ => []
  | .els e, n => e.tables n
  | .arm _ e ps, n => e.tables n ++ ps.tables (n + e.size)
end

/-- What the messages and the records call the variable of an arm: that of the choice at the place `at_`, arm k. -/
def armName (at_ : Chars) (k : Nat) : Chars := at_ ++ c!".b" ++ num k

/-- The arms of a choice for the array `arms_i`, all with the cell v. k is the number of the first. -/
def Paths.table (at_ : Chars) (v : Nat) : Paths → (k : Nat) → List (Nat × Nat × Chars)
  | .nil, _ | .els _, _ => []
  | .arm j _ ps, k => (j, v, armName at_ k) :: ps.table at_ v (k + 1)

mutual
/-- The arrays `arms_i`. -/
def Form.armsOf (d : String) : Form → (n v : Nat) → List (Nat × List (Nat × Nat × Chars))
  | .loc _ _, _, _ | .lit _ _, _, _ => []
  | .letIn _ a e, n, v => a.armsOf d n v ++ e.armsOf d (n + a.size) (v + a.lets + 1)
  | .op _ _ es, n, v => es.armsOf d n v
  | .caseOf s e _ ps, n, v => e.armsOf d n v ++ (ps.armsOf d (n + e.size) (v + e.lets) ++
      (if ps.armed = 0 then [] else [(n + e.size + ps.size, ps.table (d.toList ++ '.' :: s.toList) (v + e.lets) 0)]))
def Forms.armsOf (d : String) : Forms → (n v : Nat) → List (Nat × List (Nat × Nat × Chars))
  | .nil, _, _ => []
  | .cons e es, n, v => e.armsOf d n v ++ es.armsOf d (n + e.size) (v + e.lets)
def Paths.armsOf (d : String) : Paths → (n v : Nat) → List (Nat × List (Nat × Nat × Chars))
  | .nil, _, _ => []
  | .els e, n, v => e.armsOf d n v
  | .arm _ e ps, n, v => e.armsOf d n (v + 1) ++ ps.armsOf d (n + e.size) v
end

mutual
/-- All variables, each with its cell. -/
def Form.names (d : String) : Form → (v : Nat) → List (Nat × Chars)
  | .loc _ _, _ | .lit _ _, _ => []
  | .letIn s a e, v => a.names d v ++ (v + a.lets, d.toList ++ '.' :: s.toList) :: e.names d (v + a.lets + 1)
  | .op _ _ es, v => es.names d v
  | .caseOf s e _ ps, v => e.names d v ++ ps.names d (d.toList ++ '.' :: s.toList) (v + e.lets) 0
def Forms.names (d : String) : Forms → (v : Nat) → List (Nat × Chars)
  | .nil, _ => []
  | .cons e es, v => e.names d v ++ es.names d (v + e.lets)
def Paths.names (d : String) (at_ : Chars) : Paths → (v k : Nat) → List (Nat × Chars)
  | .nil, _, _ => []
  | .els e, v, _ => e.names d v
  | .arm _ e ps, v, k => (v, armName at_ k) :: (e.names d (v + 1) ++ ps.names d at_ v (k + 1))
end

/-- What the messages call the cells of the variables, from cell 1 on: by the variable, or by the number if several share the cell (L11). -/
def Source.variables (p : Source) : List Chars :=
  let all := p.body.names p.name 1
  (List.range p.body.lets).map fun i =>
    match all.filter (·.1 = i + 1) with
    | [x] => x.2
    | _ => p.name.toList ++ c!".cell." ++ num (i + 1)

/-- The cells are emptied, the last first. -/
def releases (l : List Nat) : List Stmt := l.reverse.map fun i => .orInvalid (.release i)

mutual
/-- The calls: the operands, the event, then the operands' cells are emptied. Of a `let`: the first part, the move into the variable, the
body, then the variable is emptied. Of a choice: its subject is announced and evaluated, then one path is selected. -/
def Form.code : Form → (n v b w : Nat) → List Stmt
  | .loc _ _, n, _, _, _ | .lit _ _, n, _, _, _ => [.orStop (.step n)]
  | .letIn _ a e, n, v, b, w =>
    a.code n v b (b + a.temps) ++ (.orStop (.bind (n + a.size + e.size)) ::
      (e.code (n + a.size) (v + a.lets + 1) (b + a.temps + 1) w ++ [.orInvalid (.release (v + a.lets))]))
  | .op _ _ es, n, v, b, _ => es.code n v b ++ (.orStop (.step (n + es.size)) :: releases (es.dests b))
  | .caseOf _ e _ ps, n, v, b, w =>
    .orStop (.enter (n + e.size + ps.size)) :: (e.code n v b (b + e.temps) ++
      (.select (n + e.size + ps.size) :: ps.code (n + e.size) (v + e.lets) b w 0))
def Forms.code : Forms → (n v b : Nat) → List Stmt
  | .nil, _, _, _ => []
  | .cons e es, n, v, b => e.code n v b (b + e.temps) ++ es.code (n + e.size) (v + e.lets) (b + e.temps + 1)
/-- k is the number of the first of these paths. An arm empties the cell of its variable at its end. Without any path there is no line. -/
def Paths.code : Paths → (n v b w k : Nat) → List Stmt
  | .nil, _, _, _, _, k => if k = 0 then [] else [.join]
  | .els e, n, v, b, w, k => .path k :: (e.code n v b w ++ [.join])
  | .arm _ e ps, n, v, b, w, k => .path k :: (e.code n (v + 1) b w ++ (.orInvalid (.release v) :: ps.code (n + e.size) v b w (k + 1)))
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
  let root := e.lets + e.temps + 1
  let rows := rowOf p.name "entry" none .entry 0 0 0 0 0 none 0 (0, 0) none :: e.rows p.name p.choices [(0, 0)] 1 1 (1 + e.lets) root 0 0
  { tickets := root + 2, frame := root + 1, subject, profile, written, subjects := e.subjects, tables := e.tables 1, arms := e.armsOf p.name 1 1
    declared := p.declared.map fun (n, k) => (n.toList, k), choices := p.choices
    first := if firsts rows = List.range rows.length then none else some (firsts rows)
    entry := p.name.toList, binder := p.name.toList ++ '.' :: p.parameter.toList
    variables := p.variables
    rows
    body := .orStop (.step 0) :: (e.code 1 1 (1 + e.lets) root ++
      ([.orStop (.move root), .orInvalid (.release 0), .projectOrStop, .orInvalid .releaseResult, .returnDone, .label] ++ ending (root + 1))) }

/-! ## What else is asked of a program and its text -/

mutual
/-- Each local has its binder, each form its number of children, and each written case a choice of the table with this alternative; each
`case_of` has a choice of the table. (What else the language asks of a program stands in `LoomE3.Program.enters`.) -/
def Form.fits (ch : List (Chars × Nat)) : Form → (scope : Nat) → Bool
  | .loc _ i, m => i < m
  | .lit _ _, _ => true
  | .letIn _ a e, m => a.fits ch m && e.fits ch (m + 1)
  | .op _ o es, m => takes o es.count && es.fits ch m &&
    match o with
    | .cas c j => ch.contains (c.name.toList, c.count) && j < c.count
    | _ => true
  | .caseOf _ e c ps, m => ch.contains (c.name.toList, c.count) && e.fits ch m && ps.fits ch m
def Forms.fits (ch : List (Chars × Nat)) : Forms → (scope : Nat) → Bool
  | .nil, _ => true
  | .cons e es, m => e.fits ch m && es.fits ch m
def Paths.fits (ch : List (Chars × Nat)) : Paths → (scope : Nat) → Bool
  | .nil, _ => true
  | .els e, m => e.fits ch m
  | .arm _ e ps, m => e.fits ch (m + 1) && ps.fits ch m
end

/-- The list `written` has the row of each literal's first copy once. -/
def CText.writtenRight (t : CText) : Bool :=
  let first := t.first.getD (List.range t.rows.length)
  let literals := (List.range t.rows.length).filter fun i => (t.rows[i]?.map Row.op) = some .lit && first[i]? = some i
  t.written.length = literals.length && literals.all (t.written.contains ·)

/-- The numbers of a text stay inside its arrays, there are tickets enough, and the number of an alternative is one that C reads as it stands
(from 2^63 on the emitter writes a `u` behind it, and `print` doesn't; from 2^64 on C has another number). -/
def Call.inside (t : CText) : Call → Bool
  | .step i | .bind i | .enter i => i < t.rows.length
  | .release i | .clean i | .move i => i < t.frame
  | _ => true
def Stmt.inside (t : CText) : Stmt → Bool
  | .orStop c | .orInvalid c => c.inside t
  | .sweep n => n ≤ t.frame
  | .select i => i < t.rows.length
  | _ => true
def CText.sound (t : CText) : Bool :=
  t.frame < t.tickets && t.rows.all (fun r => r.dest < t.frame && r.binding < t.frame && r.binder < t.rows.length && r.alternative < 2 ^ 63) &&
  t.tables.all (fun (_, l) => l.all (· < t.rows.length)) && t.arms.all (fun (_, l) => l.all fun (j, cell, _) => j < 2 ^ 63 && cell < t.frame) && t.body.all (·.inside t)

/-- `t` is the tree of the text of p. Only `a3b-pair` has `case_of`. -/
def Source.laid (p : Source) (t : CText) : Bool :=
  t = p.tree t.subject t.profile t.written && p.body.fits p.choices 1 && t.writtenRight && t.sound &&
  (t.profile = .a3b || p.body.subjects = 0)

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
