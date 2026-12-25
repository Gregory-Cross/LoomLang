import Text.CText
import LoomE4.Admission
/-
The programs of this kind: definitions with parameters, that may call each other and themselves, each with a body of locals, literals, `let`,
`call`, `prim`, `tuple`, `get`, `length`, `case` and `case_of`, one inside the other to any depth; a site that stands at both places of a `prim` is written here
twice, as in `LoomE4`. And the tree that a text of such a program must have, by the rules L1 to L6, L8 to L17 of
the layout (README.md), for this kind, with what edition 4 changes: a call of another definition in last place is handed over (`finished`), and a driver goes on with it.
-/
namespace LoomText4
open LoomE4

mutual
/-- A body as the document writes it: occurrences, and the labels of the literals. A local is the place of its binder, the innermost
`let` or arm first and the parameter last. `op` has the forms that obtain their children and then make one event. -/
inductive Form where
  | loc (occ : String) (i : Nat)
  | lit (occ label : String)
  | letIn (occ : String) (init body : Form)
  | op (occ : String) (what : LoomE4.Op) (args : Forms)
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

/-- A pattern as the document writes it: a variable with its name, or a constructor with nothing or one pattern below it. -/
inductive Shape where
  | var (x : String)
  | con0 (c : Choice) (j : Nat)
  | con1 (c : Choice) (j : Nat) (p : Shape)

/-- One rule: its head, a pattern for each parameter, and its body. In the body a local is the place of a variable of the head, the first one 0, or of an
inner binder, which comes before. The parameters have no names there. -/
structure Ruling where
  head : List Shape
  body : Form

/-- What a definition does: one body, or the first rule whose head fits. -/
inductive Doing where
  | plain (body : Form)
  | ruled (rules : List Ruling)

/-- One definition, as the document writes it. -/
structure Defn where
  name : String
  parameters : List String
  body : Doing

structure Source where
  /-- as the document writes them: name and count -/
  declared : List (String × Nat)
  /-- the entry first (L1). `op` with `call F` means the one with number F here. -/
  defs : List Defn

/-! ## Its meaning: the program of `LoomE4` -/

/-- The form of the document. With another number of children than it takes there is none (`Form.Fits` excludes it). -/
def exprOf (s : Site) : LoomE4.Op → List Expr → Expr
  | .prim o, [a, b] => .prim s o a b
  | .tup, es => .tup s es
  | .cas c j, [a] => .cas s c j a
  | .len, [a] => .len s a
  | .get, [a, b] => .get s a b
  | .call f, es => .call s f es
  | _, _ => .lit s .empty

/-- How many children an operation takes. -/
def takes : LoomE4.Op → Nat → Bool
  | .prim _, n | .get, n => n = 2
  | .cas _ _, n | .len, n => n = 1
  | .tup, _ | .call _, _ => true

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

def Shape.pattern : Shape → Pattern
  | .var _ => .var
  | .con0 c j => .con0 c j
  | .con1 c j p => .con1 c j p.pattern

def Ruling.rule (d : String) (pool : String → Option Value) (r : Ruling) : Rule := ⟨r.head.map Shape.pattern, r.body.expr d pool⟩

def Doing.body (d : String) (pool : String → Option Value) : Doing → Body
  | .plain e => .plain (e.expr d pool)
  | .ruled rs => .ruled (rs.map (·.rule d pool))

def Source.program (p : Source) (pool : String → Option Value) : Program :=
  ⟨p.declared.map fun (n, k) => ⟨n, k⟩, p.defs.map fun d => ⟨d.name, d.parameters.length, d.body.body d.name pool⟩, 0⟩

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

def Doing.Has (pool : String → Option Value) : Doing → Prop
  | .plain e => e.Has pool
  | .ruled rs => ∀ r ∈ rs, r.body.Has pool

/-! ## The tree of its text: numbers

The sites are numbered operands first, from 1, one definition after another; row 0 is the entry. Each function has a frame of its own. Its
first cells are the parameters'; then come the variables, then the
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

def opOf : LoomE4.Op → Op
  | .prim .add => .add | .prim .sub => .sub | .prim .compare => .compare
  | .prim .mul => .mul | .prim .divmod => .divmod | .prim .shl => .shl | .prim .shr => .shr
  | .prim .band => .band | .prim .bor => .bor | .prim .bxor => .bxor
  | .tup => .tuple | .cas _ _ => .cas | .len => .length | .get => .get
  | .call _ => .call

/-- The number of a choice in the array `choices`. -/
def numberOf (choices : List (Chars × Nat)) (c : Choice) : Nat := choices.findIdx (· == (c.name.toList, c.count))

/-- The two columns of a case. -/
def tagOf (choices : List (Chars × Nat)) : LoomE4.Op → Nat × Nat
  | .cas c j => (numberOf choices c, j)
  | _ => (0, 0)

def rowOf (d s : String) (label : Option Chars) (op : Op) (up k arity binding dest : Nat) (args : Option Nat) (binder : Nat) (tag : Nat × Nat)
    (arms : Option Nat) (callee : Option (Chars × Nat) := none) : Row :=
  ⟨s.toList, d.toList ++ '.' :: s.toList, label, op, up, k, d.toList, arity, binding, dest, args, binder, tag.1, tag.2, arms, callee, none⟩

/-- Of a call the name of the called definition, from the list of all names, and its number. -/
def calleeOf (fs : List Chars) : LoomE4.Op → Option (Chars × Nat)
  | .call g => some (fs.getD g [], g)
  | _ => none

/-- Where the variables that can be read here lie: for each its cell and the row of its `let` or `case_of`, the innermost first. The last
are the parameters, with row 0. -/
abbrev Scope := List (Nat × Nat)

mutual
/-- The rows of a form; its root is operand k of row `up`. -/
def Form.rows (d : String) (ch : List (Chars × Nat)) (fs : List Chars) : Form → (sc : Scope) → (n v b w up k : Nat) → List Row
  | .loc s i, sc, _, _, _, w, up, k => [rowOf d s none .loc up k 0 (sc.getD i (0, 0)).1 w none (sc.getD i (0, 0)).2 (0, 0) none]
  | .lit s l, _, _, _, _, w, up, k => [rowOf d s (some l.toList) .lit up k 0 0 w none 0 (0, 0) none]
  | .letIn s a e, sc, n, v, b, w, up, k =>
    let i := n + a.size + e.size
    a.rows d ch fs sc n v b (b + a.temps) i 1 ++ (e.rows d ch fs ((v + a.lets, i) :: sc) (n + a.size) (v + a.lets + 1) (b + a.temps + 1) w i 2 ++
      [rowOf d s none .letIn up k 2 (v + a.lets) w (some i) 0 (0, 0) none])
  | .op s o es, sc, n, v, b, w, up, k =>
    let i := n + es.size
    es.rows d ch fs sc n v b i 1 ++ [rowOf d s none (opOf o) up k es.count 0 w (if es.count = 0 then none else some i) 0 (tagOf ch o) none (calleeOf fs o)]
  | .caseOf s e c ps, sc, n, v, b, w, up, k =>
    let i := n + e.size + ps.size
    e.rows d ch fs sc n v b (b + e.temps) i 1 ++ (ps.rows d ch fs i sc (n + e.size) (v + e.lets) b w 2 ++
      [rowOf d s none .analysis up k (ps.count + 1) 0 w (some i) 0 (numberOf ch c, ps.armed) (if ps.armed = 0 then none else some i)])
def Forms.rows (d : String) (ch : List (Chars × Nat)) (fs : List Chars) : Forms → (sc : Scope) → (n v b up k : Nat) → List Row
  | .nil, _, _, _, _, _, _ => []
  | .cons e es, sc, n, v, b, up, k =>
    e.rows d ch fs sc n v b (b + e.temps) up k ++ es.rows d ch fs sc (n + e.size) (v + e.lets) (b + e.temps + 1) up (k + 1)
/-- i is the row of the choice, k the place of the first of the paths among its operands. -/
def Paths.rows (d : String) (ch : List (Chars × Nat)) (fs : List Chars) (i : Nat) : Paths → (sc : Scope) → (n v b w k : Nat) → List Row
  | .nil, _, _, _, _, _, _ => []
  | .els e, sc, n, v, b, w, k => e.rows d ch fs sc n v b w i k
  | .arm _ e ps, sc, n, v, b, w, k => e.rows d ch fs ((v, i) :: sc) n (v + 1) b w i k ++ ps.rows d ch fs i sc (n + e.size) v b w (k + 1)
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

/-! ### A definition by rules

Its rules stand like the paths of a choice, one after another. The variables of a head lie behind the parameters, in the order of these, then come
those of the body; the rules use the same cells. One row more, the last of the definition, is that of the rules. -/

def Shape.variable : Shape → Option String
  | .var x => some x
  | .con0 _ _ => none
  | .con1 _ _ p => p.variable
def Ruling.bound (r : Ruling) : List String := r.head.filterMap Shape.variable
/-- How many variables the head has. -/
def Ruling.vars (r : Ruling) : Nat := r.bound.length

/-- The rules from the one with number k on, the first row of whose body is n: what each gives, joined. -/
def ruleEach {α} (g : Ruling → (k n : Nat) → List α) : List Ruling → (k n : Nat) → List α
  | [], _, _ => []
  | r :: rs, k, n => g r k n ++ ruleEach g rs (k + 1) (n + r.body.size)

def ruleSize : List Ruling → Nat
  | [] => 0
  | r :: rs => r.body.size + ruleSize rs
def Doing.size : Doing → Nat
  | .plain e => e.size
  | .ruled rs => ruleSize rs + 1
/-- The largest number that a rule has. -/
def most (g : Ruling → Nat) : List Ruling → Nat
  | [] => 0
  | r :: rs => max (g r) (most g rs)
def Doing.lets : Doing → Nat
  | .plain e => e.lets
  | .ruled rs => most (fun r => r.vars + r.body.lets) rs
def Doing.temps : Doing → Nat
  | .plain e => e.temps
  | .ruled rs => most (·.body.temps) rs
def Doing.subjects : Doing → Nat
  | .plain e => e.subjects
  | .ruled rs => most (·.body.subjects) rs

/-- The variables of a definition's body at its beginning. -/
def scopeOf (a : Nat) : Scope := (List.range a).map (·, 0)
/-- Those of a rule at the beginning of its body; i is the row of the rules, a the number of parameters. -/
def Ruling.scope (r : Ruling) (a i : Nat) : Scope := (List.range r.vars).map fun j => (a + j, i)

def Shape.tags (ch : List (Chars × Nat)) : Shape → List (Nat × Nat)
  | .var _ => []
  | .con0 c j => [(numberOf ch c, j)]
  | .con1 c j p => (numberOf ch c, j) :: p.tags ch

/-- What the messages and the records call the variable x of rule k. -/
def ruleName (d : String) (k : Nat) (x : String) : Chars := d.toList ++ c!".r" ++ num k ++ '.' :: x.toList

/-- The places of a head; v is the next cell for a variable. -/
def placesOf (ch : List (Chars × Nat)) (d : String) (k : Nat) : (v : Nat) → List Shape → List Place
  | _, [] => []
  | v, p :: ps => match p.variable with
    | some x => ⟨p.tags ch, v, some (ruleName d k x)⟩ :: placesOf ch d k (v + 1) ps
    | none => ⟨p.tags ch, 0, none⟩ :: placesOf ch d k v ps

/-- The row of the rules: i is its number, a that of the parameters, m that of the rules, w the cell of the value. -/
def rulesRow (d : String) (i a m w : Nat) : Row :=
  { rowOf d "rules." none .rules 0 0 m 0 w (if m = 0 then none else some i) 0 (a, m) none with heads := some i }

/-- The rows of the bodies: each is an operand of the row of the rules. -/
def Doing.roots : Doing → (n : Nat) → List Nat
  | .plain _, _ => []
  | .ruled rs, n => ruleEach (fun r _ m => [m + r.body.size - 1]) rs 0 n

/-- The rows of a definition with a parameters whose first row is n; b is its first temporary, w the cell of its value. -/
def Doing.rows (d : String) (ch : List (Chars × Nat)) (fs : List Chars) (a : Nat) : Doing → (n b w : Nat) → List Row
  | .plain e, n, b, w => e.rows d ch fs (scopeOf a) n a b w 0 0
  | .ruled rs, n, b, w =>
    ruleEach (fun r k m => r.body.rows d ch fs (r.scope a (n + ruleSize rs)) m (a + r.vars) b w (n + ruleSize rs) (k + 1)) rs 0 n ++
      [rulesRow d (n + ruleSize rs) a rs.length w]
def Doing.tables : Doing → (n : Nat) → List (Nat × List Nat)
  | .plain e, n => e.tables n
  | .ruled rs, n => ruleEach (fun r _ m => r.body.tables m) rs 0 n ++ if rs.length = 0 then [] else [(n + ruleSize rs, (Doing.ruled rs).roots n)]
def Doing.armsOf (d : String) (a : Nat) : Doing → (n : Nat) → List (Nat × List (Nat × Nat × Chars))
  | .plain e, n => e.armsOf d n a
  | .ruled rs, n => ruleEach (fun r _ m => r.body.armsOf d m (a + r.vars)) rs 0 n
/-- The arrays `heads_i`. -/
def Doing.headsOf (d : String) (ch : List (Chars × Nat)) (a : Nat) : Doing → (n : Nat) → List (Nat × List (List Place))
  | .plain _, _ => []
  | .ruled rs, n => [(n + ruleSize rs, rs.zipIdx.map fun (r, k) => placesOf ch d k a r.head)]
def Doing.names (d : String) (a : Nat) : Doing → List (Nat × Chars)
  | .plain e => e.names d a
  | .ruled rs => ruleEach (fun r k _ => r.bound.zipIdx.map (fun (x, j) => (a + j, ruleName d k x)) ++ r.body.names d (a + r.vars)) rs 0 0

/-- What the messages call the cells of a frame: the parameters, then each variable by its name, or by the number of its cell if several share it,
then the temporaries (L11). `root`: of the first frame. -/
def Defn.cells (d : Defn) (root : Bool) : List Chars :=
  let a := d.parameters.length
  let all := d.body.names d.name a
  let pre := if root then [] else d.name.toList ++ ['.']
  (if root then [c!"root"] else d.parameters.map fun x => d.name.toList ++ '.' :: x.toList) ++
  ((List.range d.body.lets).map fun i =>
    match all.filter (·.1 = a + i) with
    | [x] => x.2
    | _ => d.name.toList ++ c!".cell." ++ num (a + i)) ++
  ((List.range (d.body.temps + 1)).map fun i => pre ++ c!"t" ++ num (i + 1))

/-- The cells are emptied, the last first. -/
def releases (l : List Nat) : List Stmt := l.reverse.map fun i => .orInvalid (.release i)

/-! ### Last place

A form in last place knows the definition in which it stands, its number of parameters, and the variables that are full there, the innermost
first. A call of that same definition in last place is a jump (L5). -/

structure Last where
  self : Nat
  arity : Nat
  held : List Nat
  /-- Does it hand calls of other definitions over? `root` doesn't, any other function does. -/
  hands : Bool

/-- What decides about the calls in last place: the definition, and whether it hands over. -/
def Last.key (z : Last) : Nat × Bool := (z.self, z.hands)

def Last.holding (z : Last) (v : Nat) : Last := { z with held := v :: z.held }

/-- A jump? -/
def jumping (last : Option (Nat × Bool)) : LoomE4.Op → Bool
  | .call g => last.map Prod.fst = some g
  | _ => false
/-- A call of another definition that is handed over? -/
def handing (last : Option (Nat × Bool)) : LoomE4.Op → Bool
  | .call g => last.map Prod.fst ≠ some g && last.map Prod.snd = some true
  | _ => false

mutual
/-- Can the function go on behind the lines of this form? Not if it jumps or hands over. -/
def Form.gives (last : Option (Nat × Bool)) : Form → Bool
  | .letIn _ _ e => e.gives last
  | .op _ o _ => !jumping last o && !handing last o
  | _ => true
end
mutual
/-- Is there a jump in it? -/
def Form.jumps (last : Option (Nat × Bool)) : Form → Bool
  | .letIn _ _ e => e.jumps last
  | .op _ o _ => jumping last o
  | .caseOf _ _ _ ps => ps.jumps last
  | _ => false
def Paths.jumps (last : Option (Nat × Bool)) : Paths → Bool
  | .nil => false
  | .els e => e.jumps last
  | .arm _ e ps => e.jumps last || ps.jumps last
end

mutual
/-- The calls that are handed over: the row and the definition. n is the first row. -/
def Form.given (last : Option (Nat × Bool)) : Form → (n : Nat) → List (Nat × Nat)
  | .letIn _ a e, n => e.given last (n + a.size)
  | .op _ o es, n => match o with | .call g => if handing last o then [(n + es.size, g)] else [] | _ => []
  | .caseOf _ e _ ps, n => ps.given last (n + e.size)
  | _, _ => []
def Paths.given (last : Option (Nat × Bool)) : Paths → (n : Nat) → List (Nat × Nat)
  | .nil, _ => []
  | .els e, n => e.given last n
  | .arm _ e ps, n => e.given last n ++ ps.given last (n + e.size)
end

/-- What the lines of a function have besides its body: whether the function has a choice (L12), and through which driver the call of row i calls the
definition g, if through one. -/
structure Style where
  spare : Bool
  via : (i g : Nat) → Option Nat

/-- The lines of an operation around those of its operands: i is its row, l are the cells of the operands' values, w is that of its own. A call
that waits moves the arguments into `pass`; a jump empties all that is full but the arguments, and so does a call that is handed over. -/
def opened : LoomE4.Op → Nat → List Stmt
  | .call _, i => [.orStop (.opened i)]
  | _, _ => []
def finished (sp : Style) (last : Option Last) (o : LoomE4.Op) (i : Nat) (l : List Nat) : List Stmt :=
  match o, last with
  | .call g, some z =>
    if z.self = g then
      .orStop (.tail i) :: ((z.held ++ (List.range z.arity).reverse).map (fun c => .orInvalid (.release c)) ++ [.orStop (.jump i), .goBody])
    else if z.hands then
      .orStop (.tail i) :: ((z.held ++ (List.range z.arity).reverse).map (fun c => .orInvalid (.release c)) ++ [.orStop (.hand i), .returnTrue])
    else [.orStop (.step i), .call g i l sp.spare (sp.via i g)]
  | .call g, none => [.orStop (.step i), .call g i l sp.spare (sp.via i g)]
  | _, _ => .orStop (.step i) :: releases l

mutual
/-- The calls: the operands, the event, then the operands' cells are emptied. Of a `let`: the first part, the move into the variable, the
body, then the variable is emptied. Of a choice: its subject is announced and evaluated, then one path is selected. `last` is none for a form
that isn't in last place. -/
def Form.code (sp : Style) : Form → Option Last → (n v b w : Nat) → List Stmt
  | .loc _ _, _, n, _, _, _ | .lit _ _, _, n, _, _, _ => [.orStop (.step n)]
  | .letIn _ a e, z, n, v, b, w =>
    a.code sp none n v b (b + a.temps) ++ (.orStop (.bind (n + a.size + e.size)) ::
      (e.code sp (z.map (·.holding (v + a.lets))) (n + a.size) (v + a.lets + 1) (b + a.temps + 1) w ++
        (if e.gives (z.map Last.key) then [.orInvalid (.release (v + a.lets))] else [])))
  | .op _ o es, z, n, v, b, _ => opened o (n + es.size) ++ (es.code sp n v b ++ finished sp z o (n + es.size) (es.dests b))
  | .caseOf _ e _ ps, z, n, v, b, w =>
    .orStop (.enter (n + e.size + ps.size)) :: (e.code sp none n v b (b + e.temps) ++
      (.select (n + e.size + ps.size) :: ps.code sp z (n + e.size) (v + e.lets) b w 0))
def Forms.code (sp : Style) : Forms → (n v b : Nat) → List Stmt
  | .nil, _, _, _ => []
  | .cons e es, n, v, b => e.code sp none n v b (b + e.temps) ++ es.code sp (n + e.size) (v + e.lets) (b + e.temps + 1)
/-- k is the number of the first of these paths. An arm empties the cell of its variable at its end. Without any path there is no line. -/
def Paths.code (sp : Style) : Paths → Option Last → (n v b w k : Nat) → List Stmt
  | .nil, _, _, _, _, _, k => if k = 0 then [] else [.join]
  | .els e, z, n, v, b, w, k => .path k :: (e.code sp z n v b w ++ [.join])
  | .arm _ e ps, z, n, v, b, w, k => .path k :: (e.code sp (z.map (·.holding v)) n (v + 1) b w ++
      ((if e.gives (z.map Last.key) then [.orInvalid (.release v)] else []) ++ ps.code sp z (n + e.size) v b w (k + 1)))
end

/-! ### The lines of rules -/

/-- The blocks of a chain `if(b==0) {..} else if(b==1) {..} ..`, the first with number k. -/
def chain : List (List Stmt) → (k : Nat) → List Stmt
  | [], k => if k = 0 then [] else [.join]
  | b :: bs, k => .path k :: (b ++ chain bs (k + 1))

/-- The cells of a head's variables, the last first. -/
def Ruling.cells (r : Ruling) (a : Nat) : List Nat := ((List.range r.vars).map (a + ·)).reverse
/-- What a rule's body knows of its place: the cells of its head's variables are full. -/
def Last.under (z : Last) (r : Ruling) : Last := { z with held := r.cells z.arity }

/-- The lines of one rule: its body, then the variables of the head are emptied. -/
def Ruling.code (sp : Style) (z : Last) (b w : Nat) (r : Ruling) (n : Nat) : List Stmt :=
  r.body.code sp (some (z.under r)) n (z.arity + r.vars) b w ++ if r.body.gives (some z.key) then (r.cells z.arity).map fun c => .orInvalid (.release c) else []
def ruleBlocks (sp : Style) (z : Last) (b w : Nat) : List Ruling → (n : Nat) → List (List Stmt)
  | [], _ => []
  | r :: rs, n => r.code sp z b w n :: ruleBlocks sp z b w rs (n + r.body.size)
def Doing.code (sp : Style) (z : Last) : Doing → (n b w : Nat) → List Stmt
  | .plain e, n, b, w => e.code sp (some z) n z.arity b w
  | .ruled rs, n, b, w => .matching (n + ruleSize rs) :: chain (ruleBlocks sp z b w rs n) 0
def Doing.gives (last : Option (Nat × Bool)) : Doing → Bool
  | .plain e => e.gives last
  | .ruled rs => rs.any (·.body.gives last)
def Doing.jumps (last : Option (Nat × Bool)) : Doing → Bool
  | .plain e => e.jumps last
  | .ruled rs => rs.any (·.body.jumps last)
def Doing.given (last : Option (Nat × Bool)) : Doing → (n : Nat) → List (Nat × Nat)
  | .plain e, n => e.given last n
  | .ruled rs, n => ruleEach (fun r _ m => r.body.given last m) rs 0 n

/-- What stands behind the label, in `root` and in another function. -/
def ending (root : Bool) (n : Nat) : List Stmt :=
  [.ifFault, .sweep n, .abandon] ++ if root then [.ifShort, .returnProject] else [.returnFalse]

/-- The cell of a definition's value: the last of its frame. -/
def Defn.root (d : Defn) : Nat := d.parameters.length + d.body.lets + d.body.temps

/-- What the function does with the value: it goes out, and the parameters are emptied. -/
def Defn.leave (d : Defn) (root : Bool) : List Stmt :=
  .orStop (if root then .move d.root else .ret d.root) :: (releases (List.range d.parameters.length) ++
    if root then [.projectOrStop, .orInvalid .releaseResult, .returnDone] else [.returnTrue])

/-- What comes before the body: in `root` the entry, elsewhere the arguments go into the parameters. -/
def Defn.begin (d : Defn) (root : Bool) : List Stmt :=
  if root then [.orStop (.step 0)] else (List.range d.parameters.length).map (fun j => .orInvalid (.receive j)) ++ [.close]

/-- The lines from the label `body:` on, for the definition with number f whose first row is n. -/
def Defn.main (d : Defn) (q : Nat → Nat → Option Nat) (root : Bool) (f n : Nat) : List Stmt :=
  let a := d.parameters.length
  d.body.code ⟨decide (d.body.subjects ≠ 0), q⟩ ⟨f, a, [], !root⟩ n (a + d.body.lets) d.root ++
    ((if d.body.gives (some (f, !root)) then d.leave root else []) ++ .label :: ending root (d.root + 1))

def Defn.fun (d : Defn) (q : Nat → Nat → Option Nat) (root : Bool) (f n : Nat) : Fun :=
  { number := if root then none else some f, frame := d.root + 1
    body := d.begin root ++ ((if d.body.jumps (some (f, !root)) then [.body] else []) ++ d.main q root f n) }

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

/-- For each row the first of the same site. -/
def firsts (rows : List Row) : List Nat := rows.map fun r => rows.findIdx fun q => q.definition = r.definition && q.occ = r.occ

/-- The definitions from the one with number f on, whose first row is n: what each gives, joined. -/
def Source.each {α} (g : Defn → (f n : Nat) → List α) : List Defn → (f n : Nat) → List α
  | [], _, _ => []
  | d :: ds, f, n => g d f n ++ Source.each g ds (f + 1) (n + d.body.size)

mutual
/-- Its calls, but for the jumps: the row and the definition (L5). n is the first row. -/
def Form.waits (last : Option (Nat × Bool)) : Form → (n : Nat) → List (Nat × Nat)
  | .loc _ _, _ | .lit _ _, _ => []
  | .letIn _ a e, n => a.waits none n ++ e.waits last (n + a.size)
  | .op _ o es, n => (match o with | .call g => if jumping last o then [] else [(n + es.size, g)] | _ => []) ++ es.waits n
  | .caseOf _ e _ ps, n => e.waits none n ++ ps.waits last (n + e.size)
def Forms.waits : Forms → (n : Nat) → List (Nat × Nat)
  | .nil, _ => []
  | .cons e es, n => e.waits none n ++ es.waits (n + e.size)
def Paths.waits (last : Option (Nat × Bool)) : Paths → (n : Nat) → List (Nat × Nat)
  | .nil, _ => []
  | .els e, n => e.waits last n
  | .arm _ e ps, n => e.waits last n ++ ps.waits last (n + e.size)
end

def Doing.waits (last : Option (Nat × Bool)) : Doing → (n : Nat) → List (Nat × Nat)
  | .plain e, n => e.waits last n
  | .ruled rs, n => ruleEach (fun r _ m => r.body.waits last m) rs 0 n

/-- Is the entry printed twice (L6)? -/
def Source.twice (p : Source) : Bool := p.defs.zipIdx.any fun (d, f) => (d.body.waits (some (f, true)) 0).any (·.2 = 0)

/-- The first rows of the definitions. -/
def firstRows : List Defn → Nat → List Nat
  | [], _ => []
  | d :: ds, n => n :: firstRows ds (n + d.body.size)

/-- For each definition the calls that its function hands over. (Of the entry: its second function, `definition_0`.) -/
def Source.given (p : Source) : List (List (Nat × Nat)) :=
  (p.defs.zipIdx.zip (firstRows p.defs 1)).map fun ((d, f), n) => d.body.given (some (f, true)) n

/-- Through which driver does the call of row i call definition g? Through none if g hands no call over, else through the one that has this way (L7). -/
def viaOf (given : List (List (Nat × Nat))) (drivers : List Driver) (i g : Nat) : Option Nat :=
  if given.getD g [] = [] then none else (drivers.find? fun d => d.ways.lookup i = some g).map (·.number)

/-- The functions of definition f: `root` for the entry, before it `definition_0` if the entry is printed twice, else `definition_f`. -/
def Source.funsOf (p : Source) (q : Nat → Nat → Option Nat) (f : Nat) : List Fun :=
  match p.defs[f]?, (firstRows p.defs 1)[f]? with
  | some d, some n => if f = 0 then (if p.twice then [d.fun q false 0 n] else []) ++ [d.fun q true 0 n] else [d.fun q false f n]
  | _, _ => []

/-- The rows of the calls with this callee. -/
def callsTo (rows : List Row) (g : Nat) : List Nat :=
  (List.range rows.length).filter fun i => ((rows[i]?.bind Row.callee).map (·.2)) = some g

/-- What the text has that the layout leaves open, or that the program doesn't say: the digest, the list of the literals, the sizes of
the four tables, the drivers, the order of the definitions. -/
structure Open where
  subject : Chars
  written : List Nat
  tickets : Nat
  sets : Nat
  positions : Nat
  subjects : Nat
  drivers : List Driver
  order : List Nat

/-- The numbers of the functions, `root` as 0, without the entry's second one. -/
def CText.open (t : CText) : Open :=
  ⟨t.subject, t.written, t.tickets, t.sets, t.positions, t.subjects, t.drivers, (t.funs.map (·.number.getD 0)).eraseDups⟩

def Source.rows (p : Source) : List Row :=
  let e := (p.defs.head?.map (·.name)).getD ""
  rowOf e "entry" none .entry 0 0 0 0 0 none 0 (0, 0) none ::
    Source.each (fun d _ n => d.body.rows d.name p.choices (p.defs.map (·.name.toList)) d.parameters.length n
      (d.parameters.length + d.body.lets) d.root) p.defs 0 1

/-- The tree. -/
def Source.tree (p : Source) (x : Open) : CText :=
  let e := p.defs.headD ⟨"", [], .plain (.loc "" 0)⟩
  let rows := p.rows
  let called := (rows.filterMap fun r => r.callee.map (·.2)).eraseDups
  { tickets := x.tickets, sets := x.sets, positions := x.positions, subjects := x.subjects, subject := x.subject, written := x.written, drivers := x.drivers
    formals := p.defs.zipIdx.filterMap fun (d, f) => if called.contains f then some (f, d.parameters.map fun y => d.name.toList ++ '.' :: y.toList) else none
    tables := Source.each (fun d _ n => d.body.tables n) p.defs 0 1
    arms := Source.each (fun d _ n => d.body.armsOf d.name d.parameters.length n) p.defs 0 1
    heads := Source.each (fun d _ n => d.body.headsOf d.name p.choices d.parameters.length n) p.defs 0 1
    declared := p.declared.map fun (n, k) => (n.toList, k), choices := p.choices
    first := if firsts rows = List.range rows.length then none else some (firsts rows)
    entry := e.name.toList, binder := e.name.toList ++ '.' :: (e.parameters.headD "").toList
    funs := x.order.flatMap (p.funsOf (viaOf p.given x.drivers))
    names := e.cells true
    shown := called.map fun g => (callsTo rows g, ((p.defs[g]?).map (·.cells false)).getD [])
    rows }

/-! ## What else is asked of a program and its text -/

mutual
/-- Each local has its binder, each form its number of children, each call a definition with as many parameters, and each written case a choice of
the table with this alternative; each `case_of` has a choice of the table. (What else the language asks of a program stands in
`LoomE4.Program.enters`.) `ar`: the numbers of parameters. -/
def Form.fits (ch : List (Chars × Nat)) (ar : List Nat) : Form → (scope : Nat) → Bool
  | .loc _ i, m => i < m
  | .lit _ _, _ => true
  | .letIn _ a e, m => a.fits ch ar m && e.fits ch ar (m + 1)
  | .op _ o es, m => takes o es.count && es.fits ch ar m &&
    match o with
    | .cas c j => ch.contains (c.name.toList, c.count) && j < c.count
    | .call g => ar[g]? = some es.count
    | _ => true
  | .caseOf _ e c ps, m => ch.contains (c.name.toList, c.count) && e.fits ch ar m && ps.fits ch ar m
def Forms.fits (ch : List (Chars × Nat)) (ar : List Nat) : Forms → (scope : Nat) → Bool
  | .nil, _ => true
  | .cons e es, m => e.fits ch ar m && es.fits ch ar m
def Paths.fits (ch : List (Chars × Nat)) (ar : List Nat) : Paths → (scope : Nat) → Bool
  | .nil, _ => true
  | .els e, m => e.fits ch ar m
  | .arm _ e ps, m => e.fits ch ar (m + 1) && ps.fits ch ar m
end

/-- Each constructor has a choice of the table with this alternative. -/
def Shape.fits (ch : List (Chars × Nat)) : Shape → Bool
  | .var _ => true
  | .con0 c j => ch.contains (c.name.toList, c.count) && j < c.count
  | .con1 c j p => ch.contains (c.name.toList, c.count) && j < c.count && p.fits ch
/-- A head of variables only: every call fits it. -/
def Ruling.free (r : Ruling) : Bool := r.head.all fun | .var _ => true | _ => false
/-- Each head has a pattern for each parameter, and one of them fits every call: a definition without such a rule has no text. -/
def Doing.fits (ch : List (Chars × Nat)) (ar : List Nat) (a : Nat) : Doing → Bool
  | .plain e => e.fits ch ar a
  | .ruled rs => rs.any Ruling.free && rs.all fun r => r.head.length = a && r.head.all (Shape.fits ch) && r.body.fits ch ar r.vars

/-- Every definition has a parameter, the entry just one, and the bodies fit. -/
def Source.fits (p : Source) : Bool :=
  (p.defs.head?.map (·.parameters.length)) = some 1 &&
  p.defs.all fun d => 0 < d.parameters.length && d.body.fits p.choices (p.defs.map (·.parameters.length)) d.parameters.length

/-- The list `written` has the row of each literal's first copy once. -/
def CText.writtenRight (t : CText) : Bool :=
  let first := t.first.getD (List.range t.rows.length)
  let literals := (List.range t.rows.length).filter fun i => (t.rows[i]?.map Row.op) = some .lit && first[i]? = some i
  t.written.length = literals.length && literals.all (t.written.contains ·)

/-- Each definition stands in the text once (the entry's second function goes with its first). -/
def Open.ordered (x : Open) (n : Nat) : Bool := x.order.length = n && (List.range n).all (x.order.contains ·)

/-- The numbers of a text stay inside its arrays, and the number of an alternative is one that C reads as it stands (from 2^63 on the emitter
writes a `u` behind it, and `print` doesn't; from 2^64 on C has another number). And no choice stands twice in the table: the runtime searches it by halves
(`choice_number`), this text from the front, and of two they could find different ones. -/
def Call.inside (t : CText) (g : Fun) : Call → Bool
  | .step i | .bind i | .enter i | .opened i | .tail i | .jump i | .hand i => match t.rows[i]? with
    | some r => (r.op = .call || r.dest < g.frame) && r.binding < g.frame
    | none => false
  | .release i | .clean i | .move i | .ret i | .receive i => i < g.frame
  | _ => true
def Stmt.inside (t : CText) (g : Fun) : Stmt → Bool
  | .orStop c | .orInvalid c => c.inside t g
  | .sweep n => n ≤ g.frame
  | .select i => i < t.rows.length
  | .matching i => match t.rows[i]?.bind (·.heads.bind fun k => t.heads.lookup k) with
    | some l => l.all fun h => h.all fun p => p.cell < g.frame
    | none => false
  | .call _ i l _ _ => l.all (· < g.frame) && (match t.rows[i]? with | some r => r.dest < g.frame | none => false)
  | _ => true
def CText.sound (t : CText) : Bool :=
  [t.tickets, t.sets, t.positions, t.subjects].all (· < 2 ^ 63) && t.drivers.all (·.room < 2 ^ 63) && (t.choices.map (·.1)).Nodup &&
  t.rows.all (fun r => r.binder < t.rows.length && r.alternative < 2 ^ 63) &&
  t.tables.all (fun (_, l) => l.all (· < t.rows.length)) && t.arms.all (fun (_, l) => l.all fun (j, _, _) => j < 2 ^ 63) &&
  t.heads.all (fun (_, l) => l.all fun h => h.all fun p => p.tags.all fun (_, j) => j < 2 ^ 63) &&
  t.funs.all fun g => g.body.all (·.inside t g)

/-- To which definition does the driver G go with the call of row i? -/
def CText.road (t : CText) (G i : Nat) : Option Nat := (t.drivers.find? (·.number = G)).bind (·.ways.lookup i)

/-- Does the call of row i, through the driver `via` or through none, come to definition g, and is there a way for each call that g hands over? -/
def CText.leads (t : CText) (given : List (List (Nat × Nat))) (via : Option Nat) (i g : Nat) : Bool :=
  match via with
  | none => given.getD g [] = []
  | some G => t.road G i = some g

/-- The drivers do what the calls need: each has a number of its own; each call comes to its definition; and whatever a definition hands over that a driver
can call, this same driver has the way for. The array has room for the arguments of each way. -/
def Source.driven (p : Source) (t : CText) : Bool :=
  let given := p.given
  (t.drivers.map (·.number)).Nodup &&
  ((p.defs.zipIdx.zip (firstRows p.defs 1)).all fun ((d, f), n) => (d.body.waits (some (f, true)) n).all fun (i, g) =>
    t.leads given (viaOf given t.drivers i g) i g) &&
  t.drivers.all fun d => d.ways.all fun (i, g) => t.road d.number i = some g &&
    (match t.rows[i]? with | some r => r.arity ≤ d.room | none => false) &&
    (given.getD g []).all fun (j, h) => t.road d.number j = some h

/-- `t` is the tree of the text of p. Whether its tables are large enough for the frames that a build lets stand isn't asked: the runtime ends a run
that needs more with an exit that isn't 0, and `Assumed` says no more. -/
def Source.laid (p : Source) (t : CText) : Bool :=
  t = p.tree t.open && p.fits && t.open.ordered p.defs.length && t.writtenRight && t.sound && p.driven t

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

end LoomText4
