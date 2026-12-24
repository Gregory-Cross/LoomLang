import LoomE3.Total
/-
The core of the checker for compiled programs, and its theorem.

`A` is an expression in which every place has got the cells that the image's rows name. `lines` are the lines that the
checker asks for (`Text.value` in textcheck.py), `ok` are its conditions on cells. `tstep` is what the runtime's
functions do to one frame, as RUNTIME.md says it (K2 to K16). THEOREM (`text_runs`): if `ok` holds for all bodies, then
for every input, every allowance and every scheduled stop the text ends as the evaluator does, with the same events and
the same balances, or it stops since D frames wait. It never meets a fault: it reads no empty cell, fills no full one,
lets nothing go twice, and holds nothing when a body ends.

Not in this model: names of values and suppliers, the printer, the tables' sizes, shared operands (they stand twice).
-/
namespace LoomE3.Text

/-! ## The frame -/

/-- The cells of one frame. `none`: empty. -/
abbrev Mem := Nat → Option Value
def Mem.set (μ : Mem) (c : Nat) (v : Option Value) : Mem := fun x => if x = c then v else μ x
def Mem.clear (μ : Mem) (cs : List Nat) : Mem := fun x => if x ∈ cs then none else μ x
/-- The frame of a body that starts: parameter j is in cell j. -/
def params (vs : List Value) : Mem := fun c => vs[c]?

/-! ## Programs with cells, and their lines -/

/-- How the event of a node with operands goes on: a result, a call that waits, a call of itself in last place. -/
inductive Kind where
  | value | call | jump
deriving DecidableEq, Repr

mutual
inductive A where
  | loc (s : Site) (i d : Nat)
  | lit (s : Site) (v : Value) (d : Nat)
  | letIn (s : Site) (x : Nat) (a b : A)
  | node (s : Site) (o : Op) (h : Kind) (as : AL) (d : Nat)
  | caseOf (s : Site) (a : A) (c : Choice) (arms : AR) (els : AO) (d : Nat)
inductive AL where
  | nil
  | cons (a : A) (as : AL)
/-- branches: number, cell of the variable, body -/
inductive AR where
  | nil
  | cons (j x : Nat) (a : A) (rest : AR)
inductive AO where
  | none
  | some (a : A)
end

/-- The cell in which the value of a place arrives. -/
def A.dest : A → Nat
  | .loc _ _ d | .lit _ _ d | .node _ _ _ _ d | .caseOf _ _ _ _ _ d => d
  | .letIn _ _ _ b => b.dest

def AL.dests : AL → List Nat
  | .nil => []
  | .cons a as => a.dest :: as.dests

def eraseNode (s : Site) : Op → List Expr → Expr
  | .call f, es => .call s f es
  | .tup, es => .tup s es
  | .cas c j, [e] => .cas s c j e
  | .prim p, [l, r] => .prim s p l r
  | .len, [t] => .len s t
  | .get, [t, i] => .get s t i
  | _, _ => .lit s .empty

mutual
/-- The program without the cells. -/
def A.erase : A → Expr
  | .loc s i _ => .loc s i
  | .lit s v _ => .lit s v
  | .letIn s _ a b => .letIn s a.erase b.erase
  | .node s o _ as _ => eraseNode s o as.erase
  | .caseOf s a c arms els _ => .caseOf s a.erase c arms.erase els.erase
def AL.erase : AL → List Expr
  | .nil => []
  | .cons a as => a.erase :: as.erase
def AR.erase : AR → List (Nat × Expr)
  | .nil => []
  | .cons j _ a rest => (j, a.erase) :: rest.erase
def AO.erase : AO → Option Expr
  | .none => none
  | .some a => some a.erase
end

/-- The lines of a body. -/
inductive I where
  | entry (s : Site) (v : Value) (d : Nat)
  | read (s : Site) (c d : Nat)
  | lit (s : Site) (v : Value) (d : Nat)
  | op (s : Site) (o : Op) (cs : List Nat) (d : Nat)
  | bind (d x : Nat)
  | release (c : Nat)
  | call (s : Site) (g : Nat) (cs : List Nat) (d : Nat)
  | jump (s : Site) (g : Nat) (cs rel : List Nat)
  | select (d : Nat) (c : Choice) (arms : List (Nat × Nat × List I)) (els : Option (List I)) (to : Nat)
  | ret (d : Nat)

/-- After the operands: the event, and what follows it. -/
def fin (s : Site) (ρ : List Nat) (cs : List Nat) (d : Nat) : Op → Kind → List I
  | .call g, .jump => [.jump s g cs ρ]
  | .call g, _ => [.call s g cs d]
  | o, _ => .op s o cs d :: cs.reverse.map .release

mutual
/-- `ρ`: the cells of the binders in scope, the innermost first. -/
def A.lines (ρ : List Nat) : A → List I
  | .loc s i d => [.read s (ρ.getD i 0) d]
  | .lit s v d => [.lit s v d]
  | .letIn _ x a b => a.lines ρ ++ .bind a.dest x :: (b.lines (x :: ρ) ++ [.release x])
  | .node s o h as d => as.lines ρ ++ fin s ρ as.dests d o h
  | .caseOf _ a c arms els d => a.lines ρ ++ [.select a.dest c (arms.lines ρ) (els.lines ρ) d]
def AL.lines (ρ : List Nat) : AL → List I
  | .nil => []
  | .cons a as => a.lines ρ ++ as.lines ρ
def AR.lines (ρ : List Nat) : AR → List (Nat × Nat × List I)
  | .nil => []
  | .cons j x a rest => (j, x, a.lines (x :: ρ) ++ [.release x]) :: rest.lines ρ
def AO.lines (ρ : List Nat) : AO → Option (List I)
  | .none => none
  | .some a => some (a.lines ρ)
end

/-! ## The conditions -/

def wfOp : Op → Nat → Bool
  | .call _, _ | .tup, _ => true
  | .cas _ _, n | .len, n => n == 1
  | .prim _, n | .get, n => n == 2

/-- A program with cells: for each definition the number of its parameters and its body. -/
abbrev AP := List (Nat × A)

/-- The event at the end of a node, in body f. `F`: what is full without the operands. -/
def okFin (ap : AP) (f : Nat) (last : Bool) (ρ F cs : List Nat) : Op → Kind → Bool
  | .call g, .jump => last && g == f && (ap[g]?.map Prod.fst == some cs.length) && F.all (ρ.contains ·) && ρ.all (F.contains ·)
  | .call g, .call => ap[g]?.map Prod.fst == some cs.length
  | .call _, .value => false
  | o, .value => wfOp o cs.length
  | _, _ => false

mutual
/-- `F`: the cells that are full before the first line of this place. `last`: does it stand in last place? -/
def A.ok (ap : AP) (f : Nat) (last : Bool) (ρ F : List Nat) : A → Bool
  | .loc _ i d => decide (i < ρ.length) && !F.contains d
  | .lit _ _ d => !F.contains d
  | .letIn _ x a b => a.ok ap f false ρ F && !F.contains x && x != a.dest && b.ok ap f last (x :: ρ) (x :: F) && !F.contains b.dest
  | .node _ o h as d => as.ok ap f ρ F && okFin ap f last ρ F as.dests o h && !(F.contains d) && (h != .value || !as.dests.contains d)
  | .caseOf _ a _ arms els d => a.ok ap f false ρ F && arms.ok ap f last ρ F a.dest d && els.ok ap f last ρ F d && !F.contains d && d != a.dest
def AL.ok (ap : AP) (f : Nat) (ρ F : List Nat) : AL → Bool
  | .nil => true
  | .cons a as => a.ok ap f false ρ F && as.ok ap f ρ (a.dest :: F)
def AR.ok (ap : AP) (f : Nat) (last : Bool) (ρ F : List Nat) (sub d : Nat) : AR → Bool
  | .nil => true
  | .cons _ x a rest => !F.contains x && x != sub && x != d && a.dest == d && a.ok ap f last (x :: ρ) (x :: F) && rest.ok ap f last ρ F sub d
def AO.ok (ap : AP) (f : Nat) (last : Bool) (ρ F : List Nat) (d : Nat) : AO → Bool
  | .none => true
  | .some a => a.dest == d && a.ok ap f last ρ F
end

/-- One body: at its start the parameters are full and nothing else. -/
def okBody (ap : AP) (f : Nat) (b : Nat × A) : Bool := b.2.ok ap f true (List.range b.1) (List.range b.1)

/-- What the checker finds: the program is `ap` without its cells, and all bodies are ok. -/
structure Checked (ap : AP) (P : Program) : Prop where
  size : P.defs.length = ap.length
  body : ∀ {g : Nat} {d : Def} {b : Nat × A}, P.defs[g]? = some d → ap[g]? = some b → d.body = .plain b.2.erase
  ok : ∀ {g : Nat} {b : Nat × A}, ap[g]? = some b → okBody ap g b = true
  entry : ∃ a, ap[P.entry]? = some (1, a)

/-! ## The runtime -/

/-- A frame that waits: its body, the lines that follow the call, its cells, and where the result goes. -/
structure TF where
  cur : Nat
  code : List I
  mem : Mem
  d : Nat

structure TC where
  cur : Nat
  code : List I
  mem : Mem
  stack : List TF
  bal : Pair
  trace : List Event

inductive TNext where
  | go (c : TC)
  | stop (o : Outcome)
  /-- `stack guard`: D frames wait -/
  | guard
  /-- the runtime's `fault` -/
  | fault

/-- The code of a body. -/
def code (b : Nat × A) : List I := b.2.lines (List.range b.1) ++ [.ret b.2.dest]

/-- One event: the same order of checks and the same debit as the evaluator (K3 to K6). -/
def payT (σ : Schedule) (s : Site) (q : Quote) (c : TC) (go : Pair → List Event → TNext) : TNext :=
  match pay σ s q (.ret .empty) [] c.bal c.trace with
  | .stop o => .stop o
  | .go c' => go c'.bal c'.trace

def findT (j : Nat) : List (Nat × Nat × List I) → Option (Nat × List I)
  | [] => none
  | (i, x, r) :: rest => if i = j then some (x, r) else findT j rest

open Classical in
/-- One line. Whatever RUNTIME.md asks *before* is tested here, and a breach is a fault. -/
noncomputable def tstep (ap : AP) (D : Nat) (σ : Schedule) (c : TC) : TNext :=
  match c.code with
  | [] => .fault
  | .entry s v d :: r =>
    if c.mem d = none then payT σ s entryQuote c fun b t => .go { c with code := r, mem := c.mem.set d (some v), bal := b, trace := t } else .fault
  | .read s x d :: r =>
    match c.mem x, c.mem d with
    | some v, none => payT σ s localQuote c fun b t => .go { c with code := r, mem := c.mem.set d (some v), bal := b, trace := t }
    | _, _ => .fault
  | .lit s v d :: r =>
    if c.mem d = none then payT σ s literalQuote c fun b t => .go { c with code := r, mem := c.mem.set d (some v), bal := b, trace := t } else .fault
  | .op s o cs d :: r =>
    match cs.mapM c.mem, c.mem d with
    | some vs, none =>
      match o.event vs with
      | some (q, .ret v) => payT σ s q c fun b t => .go { c with code := r, mem := c.mem.set d (some v), bal := b, trace := t }
      | _ => .fault
    | _, _ => .fault
  | .bind d x :: r =>
    match c.mem d, c.mem x with
    | some v, none => .go { c with code := r, mem := (c.mem.set x (some v)).set d none }
    | _, _ => .fault
  | .release x :: r => if c.mem x = none then .fault else .go { c with code := r, mem := c.mem.set x none }
  | .call s g cs d :: r =>
    match cs.mapM c.mem, ap[g]? with
    | some vs, some b =>
      if b.1 = vs.length ∧ c.mem.clear cs d = none then
        payT σ s { callQuote with operands := vs } c fun p t =>
          if D ≤ c.stack.length + 1 then .guard
          else .go ⟨g, code b, params vs, ⟨c.cur, r, c.mem.clear cs, d⟩ :: c.stack, p, t⟩
      else .fault
    | _, _ => .fault
  | .jump s g cs rel :: _ =>
    match cs.mapM c.mem, ap[g]? with
    | some vs, some b =>
      if b.1 = vs.length ∧ g = c.cur ∧ (∀ x ∈ rel, c.mem x ≠ none) ∧ ∀ x, (c.mem.clear rel).clear cs x = none then
        payT σ s { callQuote with operands := vs } c fun p t => .go { c with code := code b, mem := params vs, bal := p, trace := t }
      else .fault
    | _, _ => .fault
  | .select d ch arms els to :: r =>
    match c.mem d with
    | some (.case ch' j v) =>
      if ch' = ch then
        match findT j arms, els with
        | some (x, l), _ => if c.mem x = none then .go { c with code := l ++ r, mem := (c.mem.set x (some v)).set d none } else .fault
        | none, some l => .go { c with code := l ++ r, mem := c.mem.set d none }
        | none, none => .stop ⟨.malformed, c.bal, c.trace⟩
      else if c.mem to = none then .go { c with code := r, mem := (c.mem.set to (some .none)).set d none } else .fault
    | some _ => if c.mem to = none then .go { c with code := r, mem := (c.mem.set to (some .none)).set d none } else .fault
    | none => .fault
  | .ret d :: _ =>
    match c.mem d, ap[c.cur]? with
    | some v, some b =>
      if ∀ x, x ≠ d → c.mem x ≠ none → x < b.1 then
        match c.stack with
        | [] => .stop ⟨.returned v, c.bal, c.trace⟩
        | w :: ts => if w.mem w.d = none then .go ⟨w.cur, w.code, w.mem.set w.d (some v), ts, c.bal, c.trace⟩ else .fault
      else .fault
    | _, _ => .fault

inductive TReach (ap : AP) (D : Nat) (σ : Schedule) : TC → TC → Prop where
  | refl (c) : TReach ap D σ c c
  | step {c c₁ c₂} : tstep ap D σ c = .go c₁ → TReach ap D σ c₁ c₂ → TReach ap D σ c c₂

/-- The text on an input: the entry is paid, then the body of the entry runs. -/
def tstart (ap : AP) (P : Program) (x : Value) (k : Pair) : TC :=
  ⟨P.entry, .entry P.entrySite x 0 :: (ap[P.entry]?.map code).getD [], fun _ => none, [], k, []⟩

/-- How the run of the text ends: `.stop o`, `.guard` or `.fault`. -/
def TEnds (ap : AP) (D : Nat) (σ : Schedule) (c : TC) (n : TNext) : Prop :=
  (∀ c', n ≠ .go c') ∧ ∃ c', TReach ap D σ c c' ∧ tstep ap D σ c' = n

end LoomE3.Text
