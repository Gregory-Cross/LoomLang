import Text.Source
/-
What is taken for granted about a computer that runs a compiled program. Nothing here is proved about GCC or the runtime.

`Machine` names the unknown things. `Machine.line` says what C means by each line of `Stmt`, and `Machine.At` what it means by a call of
`definition_N` and by the end of such a function; they are definitions, to be read beside `Stmt.print` and `Fun.lines`. `Assumed` says what is supposed of the computer: that it does the lines (`c_`), and of each function of
the runtime what ONE call does (`r_`). None speaks of a whole run, and each speaks only of calls that really occur: of a text by
the layout, for an offer that the runtime has taken, in a state to which the text's own lines have led (`Machine.At`).
So each may lean on what earlier lines left in variables of C that `Memory` doesn't show, such as `r->called`.
-/
namespace LoomText4
open LoomE4

/-! ## What an offer gives, and what one sees of the memory -/

/-- The start document without the program: the values by their labels, the input, the allowance, the schedule. -/
structure Offer where
  pool : String → Option Value
  input : Value
  allowance : Pair
  schedule : Schedule

/-- What the theorem looks at in the memory of a run. -/
structure Memory where
  /-- the array `frame` of the function that runs -/
  cells : Nat → Option Value
  /-- the functions that wait for it, the innermost first: the row of the call at which each waits, and its array `frame` -/
  below : List (Nat × (Nat → Option Value))
  /-- `r->handed`: the row of a call that is handed over, until the definition that it calls has its first argument, else 0 -/
  next : Nat
  /-- `loom_a1_projection` -/
  result : Option Value
  /-- the balances left, as the member `settled` of the last line of an event says them. (The last line of the record has no such member. Its
  `available`, for the observer `linked-exact`, gives those behind the selected payment, not those at the end.) -/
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
  `A1_RECORD_BYTES`, a full table of the text, a fault that the runtime finds in itself, a stop by a guard, a number or a counter beyond the build's 64 bits. No variable of C; the last status is 0 only
  without it. In edition 4 that holds of the stop at the build's limit of nested calls too: its exit is 3. -/
  limit : Bool

inductive Status where
  | done | incomplete | invalid
deriving DecidableEq, Repr

/-- A computer with the compiler and the runtime, for one text and one offer after another. `call` and `abandon` are the functions of
the runtime, `run` is what the function `root` of the compiled text leaves behind and returns. -/
structure Machine where
  State : Type
  view : State → Memory
  /-- the values in the cells of the array `pass` from which the function that begins next takes its arguments -/
  pass : State → Nat → Option Value
  /-- the runtime takes this offer for the text's image, and `root` starts. (A start that is only reported ends with exit 0 too, but isn't taken; nor is an
  image that the runtime refuses by itself.) -/
  taken : String → Offer → Prop
  atRoot : String → Offer → State
  call : String → Offer → Call → State → State × Bool
  /-- `a1_select(r,&f,i)`: the number that it gives, or nothing for one below 0 -/
  select : String → Offer → Nat → State → State × Option Nat
  /-- `a1_match(r,&f,i)`: the same -/
  matching : String → Offer → Nat → State → State × Option Nat
  abandon : String → Offer → State → State
  /-- `a1_close(r,&f)` -/
  close : String → Offer → State → State
  /-- C's own part of the block `{ cell pass[..]={..}; ..; definition_F(r,&f,i,pass) }`: `pass` is filled from these cells, they are emptied, and
  `definition_F` begins with its frame. If a driver is called: also its own beginning, with `a1_carry`, which copies `pass` into the driver's array -/
  enter : String → Offer → (i : Nat) → (cells : List Nat) → State → State
  /-- C's own part of a return from `definition_F`: its frame is gone -/
  leave : String → Offer → State → State
  /-- the same within a driver, when a call was handed over: the frame is gone, the loop goes on, and the next definition begins with its frame -/
  follow : String → Offer → State → State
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

/-- The lines behind `body:`. -/
def bodyOf : List Stmt → List Stmt
  | [] => []
  | .body :: l => l
  | _ :: l => bodyOf l

/-- What one line leads to: to other lines in a new state, or out of the function with a status. For a `definition_N` the status `done` stands for
true and any other for false. -/
inductive Then (State : Type) where
  | on (l : List Stmt) (s : State)
  | back (s : State) (st : Status)

/-- What the first of the lines l of the function g does in the state s. Of a block that calls this doesn't speak; `Machine.At` does. -/
def Machine.line (M : Machine) (text : String) (o : Offer) (g : Fun) : List Stmt → M.State → Option (Then M.State)
  -- if(!f(...)) goto stop;
  | .orStop c :: l, s => let (s', yes) := M.call text o c s; some (if yes then .on l s' else .on (behind g.body) s')
  -- if(!f(...)) return M1_INVALID;   (or false, as in the next lines)
  | .orInvalid c :: l, s => let (s', yes) := M.call text o c s; some (if yes then .on l s' else .back s' .invalid)
  -- if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }
  | .projectOrStop :: l, s =>
    let (s', yes) := M.call text o .project s
    some (if yes then .on l s' else if (M.view s').short then .on (behind g.body) s' else .back s' .invalid)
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
  | .select i :: l, s => let (s', b) := M.select text o i s; some (match b with | some b => .on (branch b l) s' | none => .on (behind g.body) s')
  -- b=a1_match(r,&f,i); if(b<0) goto stop;   and the same chain behind it
  | .matching i :: l, s => let (s', b) := M.matching text o i s; some (match b with | some b => .on (branch b l) s' | none => .on (behind g.body) s')
  -- } else if(b==k) {   reached at the end of the path before it: behind the chain. (`if(b==0) {` is reached by `select` alone)
  | .path k :: l, s => if k = 0 then none else some (.on (later none 0 l) s)
  -- }
  | .join :: l, s => some (.on l s)
  -- a1_close(r,&f);
  | .close :: l, s => some (.on l (M.close text o s))
  -- body:
  | .body :: l, s => some (.on l s)
  -- goto body;
  | .goBody :: _, s => some (.on (bodyOf g.body) s)
  -- return true;
  | .returnTrue :: _, s => some (.back s .done)
  -- return false;
  | .returnFalse :: _, s => some (.back s .incomplete)
  | .call .. :: _, _ | [], _ => none

/-- Which definition begins when the block of row i calls: `definition_F` itself, or the one to which the driver goes with this row. -/
def CText.goes (t : CText) (via : Option Nat) (i F : Nat) : Option Nat :=
  match via with
  | none => some F
  | some G => t.road G i

/-- `definition_F` in the text. -/
def CText.fn (t : CText) (F : Nat) : Option Fun := t.funs.find? (·.number = some F)
def CText.root (t : CText) : Option Fun := t.funs.find? (·.number = none)

/-- `t` is the tree of the text by the layout for some program, and the runtime has taken this offer for it. -/
structure Machine.Taken (M : Machine) (text : String) (o : Offer) (t : CText) : Prop where
  tree : read text = some t
  laid : ∃ p : Source, p.laid t = true
  taken : M.taken text o

/-- The functions that are open, the one that runs first: of each the lines that it has still to do. One that waits has the block that calls
as its next line. -/
abbrev Stack := List (Fun × List Stmt)

/-- The function `root`, one line after another from an empty frame, and the functions that it calls, come to the state s and have these lines
still to do. -/
inductive Machine.At (M : Machine) (text : String) (o : Offer) (t : CText) : Stack → M.State → Prop where
  | start {g} : t.root = some g → M.At text o t [(g, g.body)] (M.atRoot text o)
  | next {g l S s l' s'} : M.At text o t ((g, l) :: S) s → M.line text o g l s = some (.on l' s') → M.At text o t ((g, l') :: S) s'
  -- the block that calls: `definition_F` begins, or the one to which the driver goes
  | call {g F i cs sp via l S s F' h} : M.At text o t ((g, .call F i cs sp via :: l) :: S) s → t.goes via i F = some F' → t.fn F' = some h →
      M.At text o t ((h, h.body) :: (g, .call F i cs sp via :: l) :: S) (M.enter text o i cs s)
  -- it returns: `if(!definition_F(..)) goto stop;`. A driver returns too, unless a call was handed over: `while((call=r->handed))`
  | back {h l' g F i cs sp via l S s s' st} : M.At text o t ((h, l') :: (g, .call F i cs sp via :: l) :: S) s → M.line text o h l' s = some (.back s' st) →
      via = none ∨ st ≠ .done ∨ (M.view s').next = 0 →
      M.At text o t ((g, if st = .done then l else behind g.body) :: S) (M.leave text o s')
  -- or the driver goes on with the call that was handed over
  | over {h l' g F i cs sp G l S s s' F' h'} : M.At text o t ((h, l') :: (g, .call F i cs sp (some G) :: l) :: S) s →
      M.line text o h l' s = some (.back s' .done) → (M.view s').next ≠ 0 → t.road G (M.view s').next = some F' → t.fn F' = some h' →
      M.At text o t ((h', h'.body) :: (g, .call F i cs sp (some G) :: l) :: S) (M.follow text o s')

/-- It returns this, and leaves this state behind. -/
def Machine.Returns (M : Machine) (text : String) (o : Offer) (t : CText) (r : M.State × Status) : Prop :=
  ∃ g l s, M.At text o t [(g, l)] s ∧ M.line text o g l s = some (.back r.1 r.2)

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

/-- The operation of edition 4 that the column `op` names; of a case with the choice from the array `choices`. -/
def CText.what (t : CText) (r : Row) : Option LoomE4.Op :=
  match r.op with
  | .add => some (.prim .add) | .sub => some (.prim .sub) | .compare => some (.prim .compare)
  | .mul => some (.prim .mul) | .divmod => some (.prim .divmod) | .shl => some (.prim .shl) | .shr => some (.prim .shr)
  | .band => some (.prim .band) | .bor => some (.prim .bor) | .bxor => some (.prim .bxor)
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
those of the edition's table (`LoomE4.Op.event`). -/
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

/-- The payment of row i if it is a call: its site and its price. A call forms no value. -/
def CText.fee (t : CText) (cells : Nat → Option Value) (i : Nat) : Option (Site × Quote) := do
  let r ← t.rows[i]?
  if r.op ≠ .call then none else
  return (← r.site, { callQuote with operands := ← t.values cells (← t.children r) })

/-- The cells that these rows name as their own. -/
def CText.cellsOf (t : CText) : List Nat → Option (List Nat)
  | [] => some []
  | a :: l => match t.rows[a]?, t.cellsOf l with
    | some r, some cs => some (r.dest :: cs)
    | _, _ => none

/-- The cells of the arguments of row i. -/
def CText.arguments (t : CText) (i : Nat) : Option (List Nat) := do
  t.cellsOf (← t.children (← t.rows[i]?))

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

/-- The value that lies under these tags, from outside to inside, or nothing if one of them isn't there. -/
def CText.under (t : CText) : List (Nat × Nat) → Value → Option Value
  | [], v => some v
  | (c, j) :: l, .case c' j' x => match t.choices[c]? with
    | some (n, k) => if c' = ⟨String.ofList n, k⟩ ∧ j' = j then t.under l x else none
    | none => none
  | _ :: _, _ => none
/-- Does the value fit one place of a head? Then this goes into the cell of its variable, if it has one. -/
def CText.takes (t : CText) (p : Place) (v : Value) : Option (List (Nat × Value)) :=
  match t.under p.tags v, p.name with
  | some x, some _ => some [(p.cell, x)]
  | some (.tuple []), none => some []
  | _, _ => none
/-- Do the parameters from the one with number j on fit these places of a head? -/
def CText.headed (t : CText) (cells : Nat → Option Value) : List Place → (j : Nat) → Option (List (Nat × Value))
  | [], _ => some []
  | p :: ps, j => match (cells j).bind (t.takes p), t.headed cells ps (j + 1) with
    | some a, some b => some (a ++ b)
    | _, _ => none
/-- The first of these heads that fits, with its number, the first one k, and what goes into the cells of its variables. -/
def CText.firstHead (t : CText) (cells : Nat → Option Value) : List (List Place) → (k : Nat) → Option (Nat × List (Nat × Value))
  | [], _ => none
  | h :: hs, k => match t.headed cells h 0 with
    | some l => some (k, l)
    | none => t.firstHead cells hs (k + 1)
/-- What `a1_match(r,&f,i)` finds. -/
def CText.found (t : CText) (cells : Nat → Option Value) (i : Nat) : Option (Nat × List (Nat × Value)) := do
  let r ← t.rows[i]?
  if r.op ≠ .rules then none else
  t.firstHead cells (← t.heads.lookup (← r.heads)) 0

/-! ## The suppositions -/

/-- Cell i holds v, or nothing; the others stay. -/
def put (cells : Nat → Option Value) (i : Nat) (v : Option Value) : Nat → Option Value :=
  fun j => if j = i then v else cells j

/-- These cells are emptied. -/
def without (cells : Nat → Option Value) (cs : List Nat) : Nat → Option Value := fun j => if j ∈ cs then none else cells j

/-- The values of the cells cs, one after another in the cells from 0 on. -/
def handed (cells : Nat → Option Value) (cs : List Nat) : Nat → Option Value := fun j => (cs[j]?).bind cells

/-- The values vs, one after another, in the cells ds. -/
def fill (c : Nat → Option Value) : List Nat → List Value → Nat → Option Value
  | d :: ds, v :: vs => fill (put c d (some v)) ds vs
  | _, _ => c

/-- The subject's cell is emptied, and one other perhaps filled. -/
def Way.move (y : Way) (cells : Nat → Option Value) : Nat → Option Value :=
  match y.into with
  | none => put cells y.source none
  | some (j, v) => put (put cells y.source none) j (some v)

/-- No event was refused, the record isn't closed, and nothing is wrong. -/
def Memory.Calm (m : Memory) : Prop :=
  m.stop = none ∧ m.record = none ∧ m.fault = false ∧ m.short = false ∧ m.limit = false

/-- And no call is being handed over. -/
def Memory.Ready (m : Memory) : Prop := m.Calm ∧ m.next = 0

/-- Everything but the cells, those of the functions that wait too, the result and a call that is handed over. -/
def Memory.said (m : Memory) := (m.bal, m.trace, m.stop, m.record, m.fault, m.short, m.limit)

/-- A refused event has sent its line, which says this end. What the cells hold then isn't said. -/
def Memory.Stopped (m : Memory) (o : Outcome) : Prop :=
  m.stop = some o.result ∧ m.bal = o.bal ∧ m.trace = o.trace ∧ m.record = none ∧ m.fault = false ∧ m.short = false ∧ m.limit = false

/-- The calls that the first of the lines makes. -/
def callsOf : List Stmt → List Call
  | .orStop c :: _ | .orInvalid c :: _ => [c]
  | .projectOrStop :: _ | .returnProject :: _ => [.project]
  | .sweep (n + 1) :: _ => [.clean n]
  | .ifShort :: _ => [.cleanResult]
  | _ => []

structure Assumed (M : Machine) : Prop where
  /-- C: if the lines of `root`, and of the functions that it calls, one after another as `Machine.At` says, lead to a return, then the compiled
  function returns this status and leaves the memory so. Or the run breaks off at a limit of the computer. The order of calls and returns, and the loop of a driver over the
  calls that are handed over, stand in `Machine.At`; that C keeps it is supposed here too. (Of lines that never lead to a return this says nothing.) -/
  c_run : ∀ {text o t}, M.Taken text o t → ∀ {r}, M.Returns text o t r → (M.view (M.run text o).1).limit = true ∨
    M.view (M.run text o).1 = M.view r.1 ∧ (M.run text o).2 = r.2
  /-- C: where a block calls, `pass` gets the values of these cells, the cells are emptied, and the function begins with an empty frame of its own.
  Nothing else changes. -/
  c_enter : ∀ {text o t}, M.Taken text o t → ∀ {g F i cs sp via l S s}, M.At text o t ((g, .call F i cs sp via :: l) :: S) s →
    M.view (M.enter text o i cs s) = { M.view s with cells := fun _ => none, below := (i, without (M.view s).cells cs) :: (M.view s).below } ∧
    ∀ j v, handed (M.view s).cells cs j = some v → M.pass (M.enter text o i cs s) j = some v
  /-- C: when the function returns, its frame is gone, and the one below it is there again. Nothing else changes. -/
  c_leave : ∀ {text o t}, M.Taken text o t → ∀ {h l' g F i cs sp via l S s s' st}, M.At text o t ((h, l') :: (g, .call F i cs sp via :: l) :: S) s →
    M.line text o h l' s = some (.back s' st) → (M.view (M.leave text o s')).said = (M.view s').said ∧
      ∀ j c B, (M.view s').below = (j, c) :: B → M.view (M.leave text o s') = { M.view s' with cells := c, below := B }
  /-- C, in a driver: when a definition has handed a call over and returned, its frame is gone, and the next definition begins with an empty frame of
  its own. The values that `a1_hand` put into `pass` are still there. Nothing else changes. -/
  c_follow : ∀ {text o t}, M.Taken text o t → ∀ {h l' g F i cs sp G l S s s'}, M.At text o t ((h, l') :: (g, .call F i cs sp (some G) :: l) :: S) s →
    M.line text o h l' s = some (.back s' .done) → (M.view s').next ≠ 0 →
    M.view (M.follow text o s') = { M.view s' with cells := fun _ => none } ∧
    ∀ j v, M.pass s' j = some v → M.pass (M.follow text o s') j = some v
  /-- When `a1_root` is called, the frame and the result are empty, no line is sent, and the balances are the allowance. -/
  r_begin : ∀ {text o t}, M.Taken text o t →
    M.view (M.atRoot text o) = ⟨fun _ => none, [], 0, none, o.allowance, [], none, none, false, false, false⟩
  /-- `a1_step(r,&f,i)`, if row i has all that its event needs and its cell is empty: it does this ONE event by the edition's
  rule for a single payment (`LoomE4.pay`). Paid: the value goes into the cell, one line is sent, it gives true. Not paid: the
  line that says so is sent, and it gives false. Or a limit is met: then it gives false. (Of a left shift that is refused
  because no price of its width fits, the line names no price. It names the operands, and these fix it: that is how such a line is read here.) -/
  r_step : ∀ {text o t}, M.Taken text o t → ∀ {g i l S s}, M.At text o t ((g, .orStop (.step i) :: l) :: S) s → ∀ d, (M.view s).Ready →
    t.due o (M.view s).cells i = some d → (M.view s).cells d.dest = none →
    ((M.call text o (.step i) s).2 = false ∧ (M.view (M.call text o (.step i) s).1).limit = true) ∨
    match pay o.schedule d.site d.quote (.ret d.value) [] (M.view s).bal (M.view s).trace with
    | .go c => (M.call text o (.step i) s).2 = true ∧ M.view (M.call text o (.step i) s).1 =
        { M.view s with cells := put (M.view s).cells d.dest (some d.value), bal := c.bal, trace := c.trace }
    | .stop e => (M.call text o (.step i) s).2 = false ∧ (M.view (M.call text o (.step i) s).1).Stopped e
  /-- `a1_step(r,&f,i)` and `a1_tail(r,&f,i)` on the row of a call, if the values of its arguments are there: the ONE event is paid by the same rule,
  and nothing is formed. Or a limit is met; for `a1_step` that is also the build's limit of nested calls, whose stop line is sent. `a1_tail` pays for a jump and for a call that is handed over. -/
  r_call : ∀ {text o t}, M.Taken text o t → ∀ {g i l S s c}, c = .step i ∨ c = .tail i → M.At text o t ((g, .orStop c :: l) :: S) s → ∀ x q,
    (M.view s).Ready → t.fee (M.view s).cells i = some (x, q) →
    ((M.call text o c s).2 = false ∧ (M.view (M.call text o c s).1).limit = true) ∨
    match pay o.schedule x q (.ret .empty) [] (M.view s).bal (M.view s).trace with
    | .go y => (M.call text o c s).2 = true ∧ M.view (M.call text o c s).1 = { M.view s with bal := y.bal, trace := y.trace }
    | .stop e => (M.call text o c s).2 = false ∧ (M.view (M.call text o c s).1).Stopped e
  /-- `a1_open(r,&f,i)` gives true and changes nothing that is looked at here. Or a limit is met: the text's table of sets or of their places is full, as it can be
  if the build lets more frames stand than the text was made for. Then it gives false. -/
  r_open : ∀ {text o t}, M.Taken text o t → ∀ {g i l S s}, M.At text o t ((g, .orStop (.opened i) :: l) :: S) s → (M.view s).Ready →
    ((M.call text o (.opened i) s).2 = false ∧ (M.view (M.call text o (.opened i) s).1).limit = true) ∨
    ((M.call text o (.opened i) s).2 = true ∧ M.view (M.call text o (.opened i) s).1 = M.view s)
  /-- `a1_receive(r,&f,j,pass+j)`, if `pass` has a value there and the parameter is empty: the value goes into the parameter, and it gives true. The values
  in the later places of `pass` stay. With the first one the call that was handed over, if one was, is taken. -/
  r_receive : ∀ {text o t}, M.Taken text o t → ∀ {g j l S s}, M.At text o t ((g, .orInvalid (.receive j) :: l) :: S) s → ∀ v, (M.view s).Calm →
    M.pass s j = some v → (M.view s).cells j = none →
    (M.call text o (.receive j) s).2 = true ∧ (∀ k w, k ≠ j → M.pass s k = some w → M.pass (M.call text o (.receive j) s).1 k = some w) ∧
    M.view (M.call text o (.receive j) s).1 = { M.view s with cells := put (M.view s).cells j (some v), next := if j = 0 then 0 else (M.view s).next }
  /-- `a1_close(r,&f)` changes nothing that is looked at here. -/
  r_close : ∀ {text o t}, M.Taken text o t → ∀ {g l S s}, M.At text o t ((g, .close :: l) :: S) s → M.view (M.close text o s) = M.view s
  /-- `a1_return(r,&f,i)` takes the value of a full cell into the frame below, into the empty cell of the row of the call that waits there, and gives
  true. Or the runtime finds its own account of owners broken and sets `r->fault`, which counts as a limit: then it gives false. -/
  r_return : ∀ {text o t}, M.Taken text o t → ∀ {g i l S s}, M.At text o t ((g, .orStop (.ret i) :: l) :: S) s → ∀ v k c B r, (M.view s).Ready →
    (M.view s).cells i = some v → (M.view s).below = (k, c) :: B → t.rows[k]? = some r → c r.dest = none →
    ((M.call text o (.ret i) s).2 = false ∧ (M.view (M.call text o (.ret i) s).1).limit = true) ∨
    ((M.call text o (.ret i) s).2 = true ∧
    M.view (M.call text o (.ret i) s).1 = { M.view s with cells := put (M.view s).cells i none, below := (k, put c r.dest (some v)) :: B })
  /-- `a1_jump(r,&f,i)` takes the values of the arguments of row i into the parameters, if these are empty and the arguments lie behind them, and
  gives true. Or, as for `a1_return`, a fault: then it gives false. -/
  r_jump : ∀ {text o t}, M.Taken text o t → ∀ {g i l S s}, M.At text o t ((g, .orStop (.jump i) :: l) :: S) s → ∀ cs, (M.view s).Ready →
    t.arguments i = some cs → (∀ c ∈ cs, cs.length ≤ c ∧ ∃ v, (M.view s).cells c = some v) → (∀ j, j < cs.length → (M.view s).cells j = none) →
    ((M.call text o (.jump i) s).2 = false ∧ (M.view (M.call text o (.jump i) s).1).limit = true) ∨
    ((M.call text o (.jump i) s).2 = true ∧ M.view (M.call text o (.jump i) s).1 =
      { M.view s with cells := fun j => if j < cs.length then handed (M.view s).cells cs j else without (M.view s).cells cs j })
  /-- `a1_hand(r,&f,i,pass)`, if the frame holds the arguments of row i and nothing else and no other call is being handed over: it takes the arguments
  into the first places of the driver's `pass`, notes the row, and gives true. Or a fault: then it gives false. (Behind them `pass` can still have cells of the call
  before, since `a1_receive` doesn't empty it.) -/
  r_hand : ∀ {text o t}, M.Taken text o t → ∀ {g i l S s}, M.At text o t ((g, .orStop (.hand i) :: l) :: S) s → ∀ cs, (M.view s).Ready →
    t.arguments i = some cs → (∀ c ∈ cs, ∃ v, (M.view s).cells c = some v) → (∀ j, j ∉ cs → (M.view s).cells j = none) →
    ((M.call text o (.hand i) s).2 = false ∧ (M.view (M.call text o (.hand i) s).1).limit = true) ∨
    ((M.call text o (.hand i) s).2 = true ∧ (∀ j v, handed (M.view s).cells cs j = some v → M.pass (M.call text o (.hand i) s).1 j = some v) ∧
      M.view (M.call text o (.hand i) s).1 = { M.view s with cells := fun _ => none, next := i })
  /-- `a1_bind(r,&f,i)` takes the value of a full cell into the empty cell of the variable and gives true. It pays nothing. Or a
  limit is met (its line isn't taken): then it gives false. -/
  r_bind : ∀ {text o t}, M.Taken text o t → ∀ {g i l S s}, M.At text o t ((g, .orStop (.bind i) :: l) :: S) s → ∀ a b v, (M.view s).Ready →
    t.moves i = some (a, b) → (M.view s).cells a = some v → (M.view s).cells b = none →
    ((M.call text o (.bind i) s).2 = false ∧ (M.view (M.call text o (.bind i) s).1).limit = true) ∨
    ((M.call text o (.bind i) s).2 = true ∧
      M.view (M.call text o (.bind i) s).1 = { M.view s with cells := put (put (M.view s).cells a none) b (some v) })
  /-- `a1_enter(r,&f,i)` on the row of a `case_of` sends a line and gives true. It pays nothing and moves nothing. Or a limit is met: then
  it gives false. -/
  r_enter : ∀ {text o t}, M.Taken text o t → ∀ {g i l S s}, M.At text o t ((g, .orStop (.enter i) :: l) :: S) s → (M.view s).Ready →
    (t.rows[i]?).map Row.op = some .analysis →
    ((M.call text o (.enter i) s).2 = false ∧ (M.view (M.call text o (.enter i) s).1).limit = true) ∨
    ((M.call text o (.enter i) s).2 = true ∧ M.view (M.call text o (.enter i) s).1 = M.view s)
  /-- `a1_select(r,&f,i)` with the subject in its cell, and the cell that it is to fill empty: it empties the one, fills the other, and gives
  the number of the path. It sends a line and pays nothing. Or a limit is met: then it gives a number below 0. -/
  r_select : ∀ {text o t}, M.Taken text o t → ∀ {g i l S s}, M.At text o t ((g, .select i :: l) :: S) s → ∀ y, (M.view s).Ready →
    t.way (M.view s).cells i = some y → (∀ j v, y.into = some (j, v) → (M.view s).cells j = none) →
    ((M.select text o i s).2 = none ∧ (M.view (M.select text o i s).1).limit = true) ∨
    ((M.select text o i s).2 = some y.path ∧
      M.view (M.select text o i s).1 = { M.view s with cells := y.move (M.view s).cells })
  /-- `a1_match(r,&f,i)` on the row of the rules, with every parameter full and the cells of the variables that it is to fill empty: it gives the number of the
  first rule in written order whose head fits the parameters, and each variable of that head gets the payload at its place. The parameters keep theirs. It sends
  a line and pays nothing. Or a limit is met: then it gives a number below 0. (Of parameters that fit no head this says nothing.) -/
  r_match : ∀ {text o t}, M.Taken text o t → ∀ {g i l S s}, M.At text o t ((g, .matching i :: l) :: S) s → ∀ r k xs, (M.view s).Ready →
    t.rows[i]? = some r → (∀ j, j < r.choice → ∃ v, (M.view s).cells j = some v) → t.found (M.view s).cells i = some (k, xs) →
    (∀ x ∈ xs, (M.view s).cells x.1 = none) →
    ((M.matching text o i s).2 = none ∧ (M.view (M.matching text o i s).1).limit = true) ∨
    ((M.matching text o i s).2 = some k ∧
      M.view (M.matching text o i s).1 = { M.view s with cells := fill (M.view s).cells (xs.map (·.1)) (xs.map (·.2)) })
  /-- `a1_release(r,&f,i,false)` on a full cell empties it and gives true. -/
  r_release : ∀ {text o t}, M.Taken text o t → ∀ {g i l S s}, M.At text o t ((g, .orInvalid (.release i) :: l) :: S) s → ∀ v,
    (M.view s).fault = false → (M.view s).cells i = some v →
    (M.call text o (.release i) s).2 = true ∧
    M.view (M.call text o (.release i) s).1 = { M.view s with cells := put (M.view s).cells i none }
  /-- `a1_release(r,&f,SIZE_MAX,false)` does it with the result, if it is there. -/
  r_releaseResult : ∀ {text o t}, M.Taken text o t → ∀ {g l S s}, M.At text o t ((g, .orInvalid .releaseResult :: l) :: S) s → ∀ v,
    (M.view s).fault = false → (M.view s).result = some v →
    (M.call text o .releaseResult s).2 = true ∧
    M.view (M.call text o .releaseResult s).1 = { M.view s with result := none }
  /-- `a1_release(r,&f,i,true)` gives true on a full cell and on an empty one, and changes nothing but cells. -/
  r_clean : ∀ {text o t}, M.Taken text o t → ∀ {g i l S s}, M.At text o t ((g, .sweep (i + 1) :: l) :: S) s → (M.view s).fault = false →
    (M.call text o (.clean i) s).2 = true ∧ (M.view (M.call text o (.clean i) s).1).said = (M.view s).said
  /-- `a1_abandon(r,&f)` changes nothing that is looked at here. -/
  r_abandon : ∀ {text o t}, M.Taken text o t → ∀ {g l S s}, M.At text o t ((g, .abandon :: l) :: S) s →
    (M.view (M.abandon text o s)).said = (M.view s).said
  /-- `a1_move(r,&f,i)` takes the value of a full cell into the empty result and gives true. -/
  r_move : ∀ {text o t}, M.Taken text o t → ∀ {g i l S s}, M.At text o t ((g, .orStop (.move i) :: l) :: S) s → ∀ v,
    (M.view s).fault = false → (M.view s).cells i = some v → (M.view s).result = none →
    (M.call text o (.move i) s).2 = true ∧
    M.view (M.call text o (.move i) s).1 = { M.view s with cells := put (M.view s).cells i none, result := some v }
  /-- `a1_project(r)` after paid events only: the last line says the result, and it gives true. Or a limit is met. -/
  r_project : ∀ {text o t}, M.Taken text o t → ∀ {g l S s}, M.At text o t ((g, .projectOrStop :: l) :: S) s → ∀ v, (M.view s).Ready →
    (M.view s).result = some v →
    (M.view (M.call text o .project s).1).limit = true ∨
    (M.call text o .project s).2 = true ∧ M.view (M.call text o .project s).1 =
      { M.view s with record := some ⟨.returned v, (M.view s).bal, (M.view s).trace⟩ }
  /-- `a1_project(r)` after a refused event: the last line says the stop, and it gives true. Or a limit is met. -/
  r_projectStop : ∀ {text o t}, M.Taken text o t → ∀ {g l S s}, M.At text o t ((g, .returnProject :: l) :: S) s → ∀ e, (M.view s).Stopped e →
    (M.view (M.call text o .project s).1).limit = true ∨
    (M.call text o .project s).2 = true ∧ (M.view (M.call text o .project s).1).record = some e ∧
      (M.view (M.call text o .project s).1).limit = false
  /-- Once a limit was met this stays so, whatever the next line calls. -/
  r_limit : ∀ {text o t}, M.Taken text o t → ∀ {g l S s}, M.At text o t ((g, l) :: S) s → (M.view s).limit = true →
    (∀ c ∈ callsOf l, (M.view (M.call text o c s).1).limit = true) ∧ (l.head? = some .abandon → (M.view (M.abandon text o s)).limit = true) ∧
    (∀ i, l.head? = some (.select i) → (M.view (M.select text o i s).1).limit = true) ∧
    (∀ i, l.head? = some (.matching i) → (M.view (M.matching text o i s).1).limit = true)
  /-- The image ends with exit 0 only if `root` gave M1_DONE and no limit was met. -/
  r_exit : ∀ {text o t}, M.Taken text o t → M.exit text o = 0 → (M.run text o).2 = .done ∧ (M.view (M.run text o).1).limit = false

/-- The record that a run of the text has written, if its last line is there. -/
def Machine.record (M : Machine) (text : String) (o : Offer) : Option Outcome := (M.view (M.run text o).1).record

/-- The offer has a value for each literal of the program. -/
def Source.Has (pool : String → Option Value) (p : Source) : Prop := ∀ d ∈ p.defs, d.body.Has pool

/-- What is said of a text and its program, whatever number of frames the build lets stand under one another: whatever computer satisfies the
suppositions, for every start that edition 4 admits (`LoomE4.Program.enters`: the program, the input, the screen, the plan), that has the program's
literals and that the computer takes: **if the exit is 0, the record is the one that the language prescribes**; and without a limit of the computer or
the build `root` comes to its end and gives M1_DONE, so that the record is there. (That the image then ends with exit 0 isn't supposed, and not said.) -/
def Right (text : String) (p : Source) : Prop :=
  ∀ M : Machine, Assumed M → ∀ o : Offer, p.Has o.pool → (p.program o.pool).enters o.schedule o.input = true → M.taken text o →
    (M.exit text o = 0 → M.record text o = some (outcome (p.program o.pool) o.schedule o.input o.allowance)) ∧
    ((M.view (M.run text o).1).limit = false → (M.run text o).2 = .done ∧
      M.record text o = some (outcome (p.program o.pool) o.schedule o.input o.allowance))

end LoomText4
