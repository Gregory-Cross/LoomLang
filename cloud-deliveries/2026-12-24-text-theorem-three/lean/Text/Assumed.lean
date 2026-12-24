import Text.Source
/-
What is taken for granted about a computer that runs a compiled program. Nothing here is proved about GCC or the runtime.

`Machine` names the unknown things. `Machine.line` says what C means by each line of `Stmt`; it is a definition, to be read
beside `Stmt.print`. `Assumed` says what is supposed of the computer: that it does the lines (`c_run`), and of each function of
the runtime what ONE call does (`r_`). None speaks of a whole run, and each speaks only of calls that really occur: of a text by
the layout, for an offer that the runtime has taken, in a state to which the text's own lines have led (`Machine.At`).
-/
namespace LoomText
open LoomE3

/-! ## What an offer gives, and what one sees of the memory -/

/-- The start document without the program: the values by their labels, the input, the allowance, the schedule. -/
structure Offer where
  pool : String → Option Value
  input : Value
  allowance : Pair
  schedule : Schedule

/-- What the theorem looks at in the memory of a run. -/
structure Memory where
  /-- the array `frame` -/
  cells : Nat → Option Value
  /-- `loom_a1_projection` -/
  result : Option Value
  /-- the balances left, as the member `settled` of the last line says them -/
  bal : Pair
  /-- the lines of paid events that are sent, the latest first. (The lines of a `let` and of a choice are no events and aren't among them.) -/
  trace : List Event
  /-- the end that the line of an unpaid event says -/
  stop : Option End
  /-- the whole record, once its last line is sent -/
  record : Option Outcome
  /-- `r->fault` is set -/
  fault : Bool
  /-- `r->transport_stop || r->resource` -/
  short : Bool
  /-- A limit of this computer or of this build was met: no storage, no more stack, a line that isn't taken or is longer than
  `A1_RECORD_BYTES`, a stop by a guard, a number or a counter beyond the build's 64 bits. No variable of C; the last status is 0 only
  without it. -/
  limit : Bool
  /-- The stop line names the build's own limit of nested calls: its cause is "stack guard", and the offer's plan didn't order this stop (its
  site, visit, `hold` and cause; a plan may use the same word, and may be there without acting). In edition 3 the status is M1_DONE and the
  exit 0 all the same (`r->controlled`, a1_runtime.c). Such a run is incomplete: another build goes on. -/
  guard : Bool

inductive Status where
  | done | incomplete | invalid
deriving DecidableEq, Repr

/-- A computer with the compiler and the runtime, for one text and one offer after another. `call` and `abandon` are the functions of
the runtime, `run` is what the function `root` of the compiled text leaves behind and returns. -/
structure Machine where
  State : Type
  view : State → Memory
  taken : String → Offer → Prop
  atRoot : String → Offer → State
  call : String → Offer → Call → State → State × Bool
  /-- `a1_select(r,&f,i)`: the number that it gives, or nothing for one below 0 -/
  select : String → Offer → Nat → State → State × Option Nat
  abandon : String → Offer → State → State
  run : String → Offer → State × Status
  exit : String → Offer → Nat

/-! ## C: what the lines mean -/

/-- The lines behind the label. -/
def behind : List Stmt → List Stmt
  | [] => []
  | .label :: l => l
  | _ :: l => behind l

/-- In a chain `if(b==0) {..} else if(b==1) {..} ..`, somewhere in the block of a path: the first line of the block for b if that comes later,
else the first line behind the whole chain. d counts the blocks inside that are open; b is `none` if no path is asked for. -/
def later (b : Option Nat) : (d : Nat) → List Stmt → List Stmt
  | _, [] => []
  | d, .path k :: l => if k = 0 then later b (d + 1) l else if d = 0 ∧ b = some k then l else later b d l
  | 0, .join :: l => l
  | d + 1, .join :: l => later b d l
  | d, _ :: l => later b d l

/-- Before such a chain, or before another line: where C goes on with this value of b. -/
def branch (b : Nat) : List Stmt → List Stmt
  | .path 0 :: l => if b = 0 then l else later (some b) 0 l
  | l => l

/-- What one line leads to: to other lines in a new state, or out of the function with a status. -/
inductive Then (State : Type) where
  | on (l : List Stmt) (s : State)
  | back (s : State) (st : Status)

/-- What the first of the lines l does in the state s. `stop` are the lines behind the label `stop:`. -/
def Machine.line (M : Machine) (text : String) (o : Offer) (stop : List Stmt) : List Stmt → M.State → Option (Then M.State)
  -- if(!f(...)) goto stop;
  | .orStop c :: l, s => let (s', yes) := M.call text o c s; some (if yes then .on l s' else .on stop s')
  -- if(!f(...)) return M1_INVALID;
  | .orInvalid c :: l, s => let (s', yes) := M.call text o c s; some (if yes then .on l s' else .back s' .invalid)
  -- if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }
  | .projectOrStop :: l, s =>
    let (s', yes) := M.call text o .project s
    some (if yes then .on l s' else if (M.view s').short then .on stop s' else .back s' .invalid)
  -- return M1_DONE;
  | .returnDone :: _, s => some (.back s .done)
  -- stop:
  | .label :: l, s => some (.on l s)
  -- if(r->fault) return M1_INVALID;
  | .ifFault :: l, s => some (if (M.view s).fault then .back s .invalid else .on l s)
  -- for(size_t i=n;i-->0;) if(!a1_release(r,&f,i,true)) return M1_INVALID;
  | .sweep 0 :: l, s => some (.on l s)
  | .sweep (n + 1) :: l, s => let (s', yes) := M.call text o (.clean n) s; some (if yes then .on (.sweep n :: l) s' else .back s' .invalid)
  -- a1_abandon(r,&f);
  | .abandon :: l, s => some (.on l (M.abandon text o s))
  -- if(r->transport_stop || r->resource) { if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID; return M1_INCOMPLETE; }
  | .ifShort :: l, s =>
    let (s', yes) := M.call text o .cleanResult s
    some (if (M.view s).short then .back s' (if yes then .incomplete else .invalid) else .on l s)
  -- return a1_project(r)?M1_DONE:M1_INCOMPLETE;
  | .returnProject :: _, s => let (s', yes) := M.call text o .project s; some (.back s' (if yes then .done else .incomplete))
  -- b=a1_select(r,&f,i); if(b<0) goto stop;   and the tests of b in the chain behind it
  | .select i :: l, s => let (s', b) := M.select text o i s; some (match b with | some b => .on (branch b l) s' | none => .on stop s')
  -- } else if(b==k) {   reached at the end of the path before it: behind the chain. (`if(b==0) {` is reached by `select` alone)
  | .path k :: l, s => if k = 0 then none else some (.on (later none 0 l) s)
  -- }
  | .join :: l, s => some (.on l s)
  | [], _ => none

/-- `t` is the tree of the text by the layout for some program, and the runtime has taken this offer for it. -/
structure Machine.Taken (M : Machine) (text : String) (o : Offer) (t : CText) : Prop where
  tree : read text = some t
  laid : ∃ p : Source, p.laid t = true
  taken : M.taken text o

/-- The function `root`, one line after another from an empty frame, comes to the state s and has the lines l still to do. -/
inductive Machine.At (M : Machine) (text : String) (o : Offer) (t : CText) : List Stmt → M.State → Prop where
  | start : M.At text o t t.body (M.atRoot text o)
  | next {l s l' s'} : M.At text o t l s → M.line text o (behind t.body) l s = some (.on l' s') → M.At text o t l' s'

/-- It returns this, and leaves this state behind. -/
def Machine.Returns (M : Machine) (text : String) (o : Offer) (t : CText) (r : M.State × Status) : Prop :=
  ∃ l s, M.At text o t l s ∧ M.line text o (behind t.body) l s = some (.back r.1 r.2)

/-! ## What the table of a text says of a call `a1_step(r,&f,i)` -/

/-- The site of a row, if its three names agree. -/
def Row.site (r : Row) : Option Site :=
  if r.place = r.definition ++ '.' :: r.occ then some ⟨String.ofList r.definition, String.ofList r.occ⟩ else none

/-- The value in the cell that row a names as its own. -/
def CText.operand (t : CText) (cells : Nat → Option Value) (a : Nat) : Option Value :=
  (t.rows[a]?).bind fun r => cells r.dest

/-- The rows of the operands: the array `args_k` that the row names, none if it names none. -/
def CText.children (t : CText) (r : Row) : Option (List Nat) :=
  match r.args with
  | none => some []
  | some k => t.tables.lookup k

/-- Of a list of rows the values, if all are there. -/
def CText.values (t : CText) (cells : Nat → Option Value) : List Nat → Option (List Value)
  | [] => some []
  | a :: l => match t.operand cells a, t.values cells l with
    | some v, some vs => some (v :: vs)
    | _, _ => none

/-- The operation of edition 3 that the column `op` names; of a case with the choice from the array `choices`. -/
def CText.what (t : CText) (r : Row) : Option LoomE3.Op :=
  match r.op with
  | .add => some (.prim .add) | .sub => some (.prim .sub) | .compare => some (.prim .compare)
  | .tuple => some .tup | .get => some .get | .length => some .len
  | .cas => (t.choices[r.choice]?).map fun (n, k) => .cas ⟨String.ofList n, k⟩ r.alternative
  | _ => none

/-- An event before it is paid: its site, its price, its value, and the cell for the value. -/
structure Due where
  site : Site
  quote : Quote
  value : Value
  dest : Nat

/-- The event of row i, from the row, the array that it names, and the cells. The price and the value of ONE event with known operands are
those of the edition's table (`LoomE3.Op.event`). -/
def CText.due (t : CText) (o : Offer) (cells : Nat → Option Value) (i : Nat) : Option Due := do
  let r ← t.rows[i]?
  let s ← r.site
  match r.op with
  | .entry => return ⟨s, entryQuote, o.input, r.dest⟩
  | .loc => return ⟨s, localQuote, ← cells r.binding, r.dest⟩
  | .lit => return ⟨s, literalQuote, ← o.pool (String.ofList (← r.label)), r.dest⟩
  | _ =>
    match ← (← t.what r).event (← t.values cells (← t.children r)) with
    | (q, .ret v) => return ⟨s, q, v, r.dest⟩
    | _ => none

/-- What `a1_bind(r,&f,i)` moves: from the cell of the first operand of row i into the variable's. -/
def CText.moves (t : CText) (i : Nat) : Option (Nat × Nat) := do
  let r ← t.rows[i]?
  if r.op = .letIn then
    let a ← (← t.children r).head?
    return ((← t.rows[a]?).dest, r.binding)
  else none

/-- What `a1_select(r,&f,i)` finds. -/
structure Way where
  /-- the subject's cell -/
  source : Nat
  /-- the number of the path, or that after the last one if the subject isn't of the choice -/
  path : Nat
  /-- a cell to fill, and with what: the variable of an arm with the payload, or the choice's own cell with the built-in none -/
  into : Option (Nat × Value)

/-- The way that row i of a `case_of` takes, from the row, its arrays `args_k` and `arms_k`, the array `choices`, and the cells. A case of
this choice goes to the first arm with its number, else to the path behind the arms, if there is one. -/
def CText.way (t : CText) (cells : Nat → Option Value) (i : Nat) : Option Way := do
  let r ← t.rows[i]?
  if r.op ≠ .analysis then none else
  let a ← (← t.children r).head?
  let source := (← t.rows[a]?).dest
  let (name, count) ← t.choices[r.choice]?
  let arms ← match r.arms with
    | none => some []
    | some k => t.arms.lookup k
  let outside : Way := ⟨source, r.arity - 1, some (r.dest, .none)⟩
  match ← cells source with
  | .case c j x =>
    if c = ⟨String.ofList name, count⟩ then
      match arms.findIdx? (·.1 = j) with
      | some k => return ⟨source, k, some ((← arms[k]?).2.1, x)⟩
      | none => if arms.length + 1 < r.arity then return ⟨source, arms.length, none⟩ else none
    else return outside
  | _ => return outside

/-! ## The suppositions -/

/-- Cell i holds v, or nothing; the others stay. -/
def put (cells : Nat → Option Value) (i : Nat) (v : Option Value) : Nat → Option Value :=
  fun j => if j = i then v else cells j

/-- The subject's cell is emptied, and one other perhaps filled. -/
def Way.move (y : Way) (cells : Nat → Option Value) : Nat → Option Value :=
  match y.into with
  | none => put cells y.source none
  | some (j, v) => put (put cells y.source none) j (some v)

/-- No event was refused, the record isn't closed, and nothing is wrong. -/
def Memory.Ready (m : Memory) : Prop :=
  m.stop = none ∧ m.record = none ∧ m.fault = false ∧ m.short = false ∧ m.limit = false ∧ m.guard = false

/-- Everything but the cells and the result. -/
def Memory.said (m : Memory) := (m.bal, m.trace, m.stop, m.record, m.fault, m.short, m.limit, m.guard)

/-- A refused event has sent its line, which says this end. What the cells hold then isn't said. -/
def Memory.Stopped (m : Memory) (o : Outcome) : Prop :=
  m.stop = some o.result ∧ m.bal = o.bal ∧ m.trace = o.trace ∧
  m.record = none ∧ m.fault = false ∧ m.short = false ∧ m.limit = false ∧ m.guard = false

/-- The calls that the first of the lines makes. -/
def callsOf : List Stmt → List Call
  | .orStop c :: _ | .orInvalid c :: _ => [c]
  | .projectOrStop :: _ | .returnProject :: _ => [.project]
  | .sweep (n + 1) :: _ => [.clean n]
  | .ifShort :: _ => [.cleanResult]
  | _ => []

structure Assumed (M : Machine) : Prop where
  /-- C: the compiled function `root` does its lines, one after another as `Machine.line` says, and returns what they return.
  Or the run breaks off at a limit of the computer. -/
  c_run : ∀ {text o t}, M.Taken text o t → (M.view (M.run text o).1).limit = true ∨ M.Returns text o t (M.run text o)
  /-- When `a1_root` is called, the frame and the result are empty, no line is sent, and the balances are the allowance. -/
  r_begin : ∀ {text o t}, M.Taken text o t →
    M.view (M.atRoot text o) = ⟨fun _ => none, none, o.allowance, [], none, none, false, false, false, false⟩
  /-- `a1_step(r,&f,i)`, if row i has all that its event needs and its cell is empty: it does this ONE event by the edition's
  rule for a single payment (`LoomE3.pay`). Paid: the value goes into the cell, one line is sent, it gives true. Not paid: the
  line that says so is sent, and it gives false. Or a limit is met: then it gives false. -/
  r_step : ∀ {text o t}, M.Taken text o t → ∀ {i l s}, M.At text o t (.orStop (.step i) :: l) s → ∀ d, (M.view s).Ready →
    t.due o (M.view s).cells i = some d → (M.view s).cells d.dest = none →
    ((M.call text o (.step i) s).2 = false ∧ (M.view (M.call text o (.step i) s).1).limit = true) ∨
    match pay o.schedule d.site d.quote (.ret d.value) [] (M.view s).bal (M.view s).trace with
    | .go c => (M.call text o (.step i) s).2 = true ∧ M.view (M.call text o (.step i) s).1 =
        { M.view s with cells := put (M.view s).cells d.dest (some d.value), bal := c.bal, trace := c.trace }
    | .stop e => (M.call text o (.step i) s).2 = false ∧ (M.view (M.call text o (.step i) s).1).Stopped e
  /-- `a1_bind(r,&f,i)` takes the value of a full cell into the empty cell of the variable and gives true. It pays nothing. Or a
  limit is met (its line isn't taken): then it gives false. -/
  r_bind : ∀ {text o t}, M.Taken text o t → ∀ {i l s}, M.At text o t (.orStop (.bind i) :: l) s → ∀ a b v, (M.view s).Ready →
    t.moves i = some (a, b) → (M.view s).cells a = some v → (M.view s).cells b = none →
    ((M.call text o (.bind i) s).2 = false ∧ (M.view (M.call text o (.bind i) s).1).limit = true) ∨
    ((M.call text o (.bind i) s).2 = true ∧
      M.view (M.call text o (.bind i) s).1 = { M.view s with cells := put (put (M.view s).cells a none) b (some v) })
  /-- `a1_enter(r,&f,i)` on the row of a `case_of` sends a line and gives true. It pays nothing and moves nothing. Or a limit is met: then
  it gives false. -/
  r_enter : ∀ {text o t}, M.Taken text o t → ∀ {i l s}, M.At text o t (.orStop (.enter i) :: l) s → (M.view s).Ready →
    (t.rows[i]?).map Row.op = some .analysis →
    ((M.call text o (.enter i) s).2 = false ∧ (M.view (M.call text o (.enter i) s).1).limit = true) ∨
    ((M.call text o (.enter i) s).2 = true ∧ M.view (M.call text o (.enter i) s).1 = M.view s)
  /-- `a1_select(r,&f,i)` with the subject in its cell, and the cell that it is to fill empty: it empties the one, fills the other, and gives
  the number of the path. It sends a line and pays nothing. Or a limit is met: then it gives a number below 0. -/
  r_select : ∀ {text o t}, M.Taken text o t → ∀ {i l s}, M.At text o t (.select i :: l) s → ∀ y, (M.view s).Ready →
    t.way (M.view s).cells i = some y → (∀ j v, y.into = some (j, v) → (M.view s).cells j = none) →
    ((M.select text o i s).2 = none ∧ (M.view (M.select text o i s).1).limit = true) ∨
    ((M.select text o i s).2 = some y.path ∧
      M.view (M.select text o i s).1 = { M.view s with cells := y.move (M.view s).cells })
  /-- `a1_release(r,&f,i,false)` on a full cell empties it and gives true. -/
  r_release : ∀ {text o t}, M.Taken text o t → ∀ {i l s}, M.At text o t (.orInvalid (.release i) :: l) s → ∀ v,
    (M.view s).fault = false → (M.view s).cells i = some v →
    (M.call text o (.release i) s).2 = true ∧
    M.view (M.call text o (.release i) s).1 = { M.view s with cells := put (M.view s).cells i none }
  /-- `a1_release(r,&f,SIZE_MAX,false)` does it with the result, if it is there. -/
  r_releaseResult : ∀ {text o t}, M.Taken text o t → ∀ {l s}, M.At text o t (.orInvalid .releaseResult :: l) s → ∀ v,
    (M.view s).fault = false → (M.view s).result = some v →
    (M.call text o .releaseResult s).2 = true ∧
    M.view (M.call text o .releaseResult s).1 = { M.view s with result := none }
  /-- `a1_release(r,&f,i,true)` gives true on a full cell and on an empty one, and changes nothing but cells. -/
  r_clean : ∀ {text o t}, M.Taken text o t → ∀ {i l s}, M.At text o t (.sweep (i + 1) :: l) s → (M.view s).fault = false →
    (M.call text o (.clean i) s).2 = true ∧ (M.view (M.call text o (.clean i) s).1).said = (M.view s).said
  /-- `a1_abandon(r,&f)` changes nothing that is looked at here. -/
  r_abandon : ∀ {text o t}, M.Taken text o t → ∀ {l s}, M.At text o t (.abandon :: l) s →
    (M.view (M.abandon text o s)).said = (M.view s).said
  /-- `a1_move(r,&f,i)` takes the value of a full cell into the empty result and gives true. -/
  r_move : ∀ {text o t}, M.Taken text o t → ∀ {i l s}, M.At text o t (.orStop (.move i) :: l) s → ∀ v,
    (M.view s).fault = false → (M.view s).cells i = some v → (M.view s).result = none →
    (M.call text o (.move i) s).2 = true ∧
    M.view (M.call text o (.move i) s).1 = { M.view s with cells := put (M.view s).cells i none, result := some v }
  /-- `a1_project(r)` after paid events only: the last line says the result, and it gives true. Or a limit is met. -/
  r_project : ∀ {text o t}, M.Taken text o t → ∀ {l s}, M.At text o t (.projectOrStop :: l) s → ∀ v, (M.view s).Ready →
    (M.view s).result = some v →
    (M.view (M.call text o .project s).1).limit = true ∨
    (M.call text o .project s).2 = true ∧ M.view (M.call text o .project s).1 =
      { M.view s with record := some ⟨.returned v, (M.view s).bal, (M.view s).trace⟩ }
  /-- `a1_project(r)` after a refused event: the last line says the stop, and it gives true. Or a limit is met. -/
  r_projectStop : ∀ {text o t}, M.Taken text o t → ∀ {l s}, M.At text o t (.returnProject :: l) s → ∀ e, (M.view s).Stopped e →
    (M.view (M.call text o .project s).1).limit = true ∨
    (M.call text o .project s).2 = true ∧ (M.view (M.call text o .project s).1).record = some e ∧
      (M.view (M.call text o .project s).1).limit = false ∧ (M.view (M.call text o .project s).1).guard = false
  /-- Once a limit was met this stays so, whatever the next line calls. -/
  r_limit : ∀ {text o t}, M.Taken text o t → ∀ {l s}, M.At text o t l s → (M.view s).limit = true →
    (∀ c ∈ callsOf l, (M.view (M.call text o c s).1).limit = true) ∧ (l.head? = some .abandon → (M.view (M.abandon text o s)).limit = true) ∧
    (∀ i, l.head? = some (.select i) → (M.view (M.select text o i s).1).limit = true)
  /-- The image ends with exit 0 exactly if `root` gave M1_DONE and no limit was met, or none but that of nested calls. -/
  r_exit : ∀ {text o t}, M.Taken text o t →
    (M.exit text o = 0 ↔ (M.run text o).2 = .done ∧
      ((M.view (M.run text o).1).limit = false ∨ (M.view (M.run text o).1).guard = true))
  /-- The stop "stack guard" of the build comes from a row `CALL` and from nothing else (`deep` in a1_runtime.c). The texts here have none. -/
  r_guard : ∀ {text o t}, M.Taken text o t → (M.view (M.run text o).1).guard = false

/-- The record that a run of the text has written, if its last line is there. -/
def Machine.record (M : Machine) (text : String) (o : Offer) : Option Outcome := (M.view (M.run text o).1).record

/-- The run is whole: exit 0, and the last line isn't the stop "stack guard" of the build. -/
def Machine.Whole (M : Machine) (text : String) (o : Offer) : Prop := M.exit text o = 0 ∧ (M.view (M.run text o).1).guard = false

/-- What is said of a text and its program: whatever computer satisfies the suppositions, for every start that edition 3 admits
(`LoomE3.Program.enters`: the program, the input, the screen, the plan), that has the program's literals and that the computer takes: if the
run is whole, the record is the one that the language prescribes; and without a limit of the computer the run is whole. -/
def Right (text : String) (p : Source) : Prop :=
  ∀ M : Machine, Assumed M → ∀ o : Offer, p.body.Has o.pool → (p.program o.pool).enters o.schedule o.input = true → M.taken text o →
    (M.Whole text o → M.record text o = some (outcome (p.program o.pool) o.schedule o.input o.allowance)) ∧
    ((M.view (M.run text o).1).limit = false → M.Whole text o)

end LoomText
