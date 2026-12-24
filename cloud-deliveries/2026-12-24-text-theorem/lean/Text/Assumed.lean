import Text.CText
import LoomE3.Total
/-
What is taken for granted about a computer that runs a compiled program. Nothing here is proved about GCC or the runtime.

`Machine` names the unknown things. `Assumed` says what is supposed of them, each supposition once, with its sentence. Those
that begin with `c_` are C's meaning for the lines of `Stmt`; those that begin with `r_` are the tasks of the runtime's
functions, each for ONE call. None speaks of a program or of a whole run.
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
  /-- the lines of paid events that are sent, the latest first -/
  trace : List Event
  /-- the end that the line of an unpaid event says -/
  stop : Option End
  /-- the whole record, once its last line is sent -/
  record : Option Outcome
  /-- `r->fault` is set -/
  fault : Bool
  /-- `r->transport_stop || r->resource` -/
  short : Bool
  /-- A limit of this computer or of this build was met: no storage, a line that isn't taken, a stop by a guard, a number or a
  counter beyond the build's 64 bits. No variable of C; the last status is 0 only without it. -/
  limit : Bool

inductive Status where
  | done | incomplete | invalid
deriving DecidableEq, Repr

/-- A computer with the compiler and the runtime. For the function `root` of a text, `rest text o l s` is what is there when it
has returned, if it still has the lines l to do and the memory is s. -/
structure Machine where
  State : Type
  view : State → Memory
  taken : String → Offer → Prop
  atRoot : String → Offer → State
  call : String → Offer → Call → State → State × Bool
  abandon : String → Offer → State → State
  rest : String → Offer → List Stmt → State → State × Status
  run : String → Offer → State × Status
  exit : String → Offer → Nat

/-! ## What the table of a text says of a call `a1_step(r,&f,i)` -/

/-- The site of a row, if its three names agree. -/
def Row.site (r : Row) : Option Site :=
  if r.place = r.definition ++ '.' :: r.occ then some ⟨String.ofList r.definition, String.ofList r.occ⟩ else none

/-- An event before it is paid: its site, its price, its value, and the cell for the value. -/
structure Due where
  site : Site
  quote : Quote
  value : Value
  dest : Nat

/-- The value in the cell that row a names as its own. -/
def CText.operand (t : CText) (cells : Nat → Option Value) (a : Nat) : Option Value :=
  (t.rows[a]?).bind fun r => cells r.dest

def Op.prim : Op → Option PrimOp
  | .add => some .add | .sub => some .sub | .compare => some .compare
  | _ => none

/-- The event of row i, from the row, the array `args_k` that it names, and the cells. -/
def CText.due (t : CText) (o : Offer) (cells : Nat → Option Value) (i : Nat) : Option Due := do
  let r ← t.rows[i]?
  let s ← r.site
  match r.op with
  | .entry => return ⟨s, entryQuote, o.input, r.dest⟩
  | .loc => return ⟨s, localQuote, ← cells r.binding, r.dest⟩
  | .lit => return ⟨s, literalQuote, ← o.pool (String.ofList (← r.label)), r.dest⟩
  | op =>
    let p ← op.prim
    match ← t.tables.lookup (← r.args) with
    | [a, b] =>
      let x ← t.operand cells a
      let y ← t.operand cells b
      return ⟨s, { (primEvent p x y).1 with operands := [x, y] }, (primEvent p x y).2, r.dest⟩
    | _ => none

/-! ## Texts for which something is supposed -/

/-- The numbers of a text stay inside its arrays, there are tickets enough, all sites differ, and nothing behind the label `stop:`
goes back to it. -/
def Call.inside (t : CText) : Call → Bool
  | .step i => i < t.rows.length
  | .release i | .clean i | .move i => i < t.frame
  | _ => true
def Stmt.inside (t : CText) : Stmt → Bool
  | .orStop c | .orInvalid c => c.inside t
  | .sweep n => n ≤ t.frame
  | _ => true
def Stmt.jumps : Stmt → Bool
  | .orStop _ | .projectOrStop => true
  | _ => false
/-- The lines behind the label. -/
def behind : List Stmt → List Stmt
  | [] => []
  | .label :: l => l
  | _ :: l => behind l
def differ : List (Option Site) → Bool
  | [] => true
  | s :: l => s.isSome && !l.contains s && differ l
def CText.sound (t : CText) : Bool :=
  t.frame < t.tickets && t.rows.all (fun r => r.dest < t.frame && r.binding < t.frame) &&
  t.tables.all (fun (_, l) => l.all (· < t.rows.length)) && t.body.all (·.inside t) &&
  (behind t.body).all (!·.jumps) && differ (t.rows.map Row.site)

/-- `t` is the tree of the text, its numbers are sound, and the runtime has taken this offer for it and called `a1_root`. -/
structure Machine.Taken (M : Machine) (text : String) (o : Offer) (t : CText) : Prop where
  tree : read text = some t
  sound : t.sound = true
  taken : M.taken text o

/-! ## The suppositions -/

/-- Cell i holds v, or nothing; the others stay. -/
def put (cells : Nat → Option Value) (i : Nat) (v : Option Value) : Nat → Option Value :=
  fun j => if j = i then v else cells j

/-- No event was refused, the record isn't closed, and nothing is wrong. -/
def Memory.Ready (m : Memory) : Prop :=
  m.stop = none ∧ m.record = none ∧ m.fault = false ∧ m.short = false ∧ m.limit = false

/-- Everything but the cells and the result. -/
def Memory.said (m : Memory) := (m.bal, m.trace, m.stop, m.record, m.fault, m.short, m.limit)

/-- A refused event has sent its line, which says this end. What the cells hold then isn't said. -/
def Memory.Stopped (m : Memory) (o : Outcome) : Prop :=
  m.stop = some o.result ∧ m.bal = o.bal ∧ m.trace = o.trace ∧
  m.record = none ∧ m.fault = false ∧ m.short = false ∧ m.limit = false

structure Assumed (M : Machine) : Prop where
  -- C: what the lines mean
  /-- Calling the function of a text means: do the lines of its body from the first, with an empty frame. -/
  c_body : ∀ {text o t}, M.Taken text o t → M.run text o = M.rest text o t.body (M.atRoot text o)
  /-- `if(!f(...)) goto stop;`: call f. If it gives true go to the next line, else to the line behind `stop:`. -/
  c_orStop : ∀ {text o t}, M.Taken text o t → ∀ c l s, M.rest text o (.orStop c :: l) s =
    if (M.call text o c s).2 then M.rest text o l (M.call text o c s).1 else M.rest text o (behind t.body) (M.call text o c s).1
  /-- `if(!f(...)) return M1_INVALID;`: call f. If it gives true go to the next line, else return this status. -/
  c_orInvalid : ∀ {text o t}, M.Taken text o t → ∀ c l s, M.rest text o (.orInvalid c :: l) s =
    if (M.call text o c s).2 then M.rest text o l (M.call text o c s).1 else ((M.call text o c s).1, .invalid)
  /-- `if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }`: the same with both ways out. -/
  c_projectOrStop : ∀ {text o t}, M.Taken text o t → ∀ l s, M.rest text o (.projectOrStop :: l) s =
    if (M.call text o .project s).2 then M.rest text o l (M.call text o .project s).1
    else if (M.view (M.call text o .project s).1).short then M.rest text o (behind t.body) (M.call text o .project s).1
    else ((M.call text o .project s).1, .invalid)
  /-- `return M1_DONE;`: nothing more is done, and this is the status. -/
  c_return : ∀ {text o t}, M.Taken text o t → ∀ l s, M.rest text o (.returnDone :: l) s = (s, .done)
  /-- `if(r->fault) return M1_INVALID;` -/
  c_ifFault : ∀ {text o t}, M.Taken text o t → ∀ l s, M.rest text o (.ifFault :: l) s =
    if (M.view s).fault then (s, .invalid) else M.rest text o l s
  /-- `for(size_t i=n;i-->0;) if(!a1_release(r,&f,i,true)) return M1_INVALID;`: with n = 0 nothing is done. -/
  c_sweep_end : ∀ {text o t}, M.Taken text o t → ∀ l s, M.rest text o (.sweep 0 :: l) s = M.rest text o l s
  /-- The same with n + 1: first the call for i = n, then the loop from n. -/
  c_sweep : ∀ {text o t}, M.Taken text o t → ∀ n l s, M.rest text o (.sweep (n + 1) :: l) s =
    if (M.call text o (.clean n) s).2 then M.rest text o (.sweep n :: l) (M.call text o (.clean n) s).1
    else ((M.call text o (.clean n) s).1, .invalid)
  /-- `a1_abandon(r,&f);`: the call, then the next line. -/
  c_abandon : ∀ {text o t}, M.Taken text o t → ∀ l s, M.rest text o (.abandon :: l) s = M.rest text o l (M.abandon text o s)
  /-- `if(r->transport_stop || r->resource) { if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID; return M1_INCOMPLETE; }` -/
  c_ifShort : ∀ {text o t}, M.Taken text o t → ∀ l s, M.rest text o (.ifShort :: l) s =
    if (M.view s).short then
      ((M.call text o .cleanResult s).1, if (M.call text o .cleanResult s).2 then .incomplete else .invalid)
    else M.rest text o l s
  /-- `return a1_project(r)?M1_DONE:M1_INCOMPLETE;` -/
  c_returnProject : ∀ {text o t}, M.Taken text o t → ∀ l s, M.rest text o (.returnProject :: l) s =
    ((M.call text o .project s).1, if (M.call text o .project s).2 then .done else .incomplete)
  -- The runtime: what one call does
  /-- When `a1_root` is called, the frame and the result are empty, no line is sent, and the balances are the allowance. -/
  r_begin : ∀ {text o t}, M.Taken text o t →
    M.view (M.atRoot text o) = ⟨fun _ => none, none, o.allowance, [], none, none, false, false, false⟩
  /-- `a1_step(r,&f,i)`, if row i has all that its event needs and its cell is empty: it does this ONE event by the edition's
  rule for a single payment (`LoomE3.pay`). Paid: the value goes into the cell, one line is sent, it gives true. Not paid: the
  line that says so is sent, and it gives false. Or a limit is met: then it gives false. -/
  r_step : ∀ {text o t}, M.Taken text o t → ∀ i s d, (M.view s).Ready → t.due o (M.view s).cells i = some d →
    (M.view s).cells d.dest = none →
    ((M.call text o (.step i) s).2 = false ∧ (M.view (M.call text o (.step i) s).1).limit = true) ∨
    match pay o.schedule d.site d.quote (.ret d.value) [] (M.view s).bal (M.view s).trace with
    | .go c => (M.call text o (.step i) s).2 = true ∧ M.view (M.call text o (.step i) s).1 =
        { M.view s with cells := put (M.view s).cells d.dest (some d.value), bal := c.bal, trace := c.trace }
    | .stop e => (M.call text o (.step i) s).2 = false ∧ (M.view (M.call text o (.step i) s).1).Stopped e
  /-- `a1_release(r,&f,i,false)` on a full cell empties it and gives true. -/
  r_release : ∀ {text o t}, M.Taken text o t → ∀ i s v, (M.view s).fault = false → (M.view s).cells i = some v →
    (M.call text o (.release i) s).2 = true ∧
    M.view (M.call text o (.release i) s).1 = { M.view s with cells := put (M.view s).cells i none }
  /-- `a1_release(r,&f,SIZE_MAX,false)` does it with the result, if it is there. -/
  r_releaseResult : ∀ {text o t}, M.Taken text o t → ∀ s v, (M.view s).fault = false → (M.view s).result = some v →
    (M.call text o .releaseResult s).2 = true ∧
    M.view (M.call text o .releaseResult s).1 = { M.view s with result := none }
  /-- `a1_release(r,&f,i,true)` gives true on a full cell and on an empty one, and changes nothing but cells. -/
  r_clean : ∀ {text o t}, M.Taken text o t → ∀ i s, (M.view s).fault = false →
    (M.call text o (.clean i) s).2 = true ∧ (M.view (M.call text o (.clean i) s).1).said = (M.view s).said
  /-- `a1_abandon(r,&f)` changes nothing that is looked at here. -/
  r_abandon : ∀ {text o t}, M.Taken text o t → ∀ s, (M.view (M.abandon text o s)).said = (M.view s).said
  /-- `a1_move(r,&f,i)` takes the value of a full cell into the empty result and gives true. -/
  r_move : ∀ {text o t}, M.Taken text o t → ∀ i s v, (M.view s).fault = false → (M.view s).cells i = some v →
    (M.view s).result = none → (M.call text o (.move i) s).2 = true ∧
    M.view (M.call text o (.move i) s).1 = { M.view s with cells := put (M.view s).cells i none, result := some v }
  /-- `a1_project(r)` after paid events only: the last line says the result, and it gives true. Or a limit is met. -/
  r_project : ∀ {text o t}, M.Taken text o t → ∀ s v, (M.view s).Ready → (M.view s).result = some v →
    (M.view (M.call text o .project s).1).limit = true ∨
    (M.call text o .project s).2 = true ∧ M.view (M.call text o .project s).1 =
      { M.view s with record := some ⟨.returned v, (M.view s).bal, (M.view s).trace⟩ }
  /-- `a1_project(r)` after a refused event: the last line says the stop, and it gives true. Or a limit is met. -/
  r_projectStop : ∀ {text o t}, M.Taken text o t → ∀ s e, (M.view s).Stopped e →
    (M.view (M.call text o .project s).1).limit = true ∨
    (M.call text o .project s).2 = true ∧ (M.view (M.call text o .project s).1).record = some e ∧
      (M.view (M.call text o .project s).1).limit = false
  /-- Once a limit was met this stays so, whatever is called. -/
  r_limit : ∀ {text o t}, M.Taken text o t → ∀ s, (M.view s).limit = true →
    (∀ c, (M.view (M.call text o c s).1).limit = true) ∧ (M.view (M.abandon text o s)).limit = true
  /-- The image ends with exit 0 exactly if `root` gave M1_DONE and no limit was met. -/
  r_exit : ∀ {text o t}, M.Taken text o t →
    (M.exit text o = 0 ↔ (M.run text o).2 = .done ∧ (M.view (M.run text o).1).limit = false)

/-- The record that a run of the text has written, if its last line is there. -/
def Machine.record (M : Machine) (text : String) (o : Offer) : Option Outcome := (M.view (M.run text o).1).record

end LoomText
