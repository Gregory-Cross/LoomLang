import LoomE3.Price
/-
A run: the two balances, each step with its price, and every way in which a run can end.

`plan` says what comes next without looking at the balances. `step` carries the plan out: a structural
step is free, an event passes the checks of the edition in their order.
-/
namespace LoomE3

/-! ## Matching -/

/-- One pattern against one value, with the values it binds.
SOURCE docs/spec/evaluator/MATCH.md: "A variable matches any obtained value and binds its reference. For a constructor pattern, require a case of the same declared choice, by name and count, and the same number. A head with no subpattern in that constructor requires the empty tuple as its payload. A constructor with one subpattern recurses on the held reference and contributes that match's bindings." -/
def Pattern.fit : Pattern → Value → Option (List Value)
  | .var, v => some [v]
  | .con0 c j, .case c' j' (.tuple []) => if c = c' ∧ j = j' then some [] else none
  | .con1 c j p, .case c' j' v => if c = c' ∧ j = j' then p.fit v else none
  | _, _ => none

/-- A whole head, positions in order.
SOURCE docs/spec/evaluator/MATCH.md: "A head matches when every position does." -/
def fitHead : List Pattern → List Value → Option (List Value)
  | [], [] => some []
  | p :: ps, v :: vs =>
    match p.fit v, fitHead ps vs with
    | some bs, some cs => some (bs ++ cs)
    | _, _ => none
  | _, _ => none

/-- The first rule whose whole head matches, with its bindings.
SOURCE docs/spec/evaluator/MATCH.md: "Discard its tentative substitution on the first failure and try the next written rule. On the first complete match, bind the selected rule's variables and evaluate its body." -/
def firstMatch : List Rule → List Value → Option (List Value × Expr)
  | [], _ => none
  | r :: rs, vs =>
    match fitHead r.patterns vs with
    | some bs => some (bs, r.body)
    | none => firstMatch rs vs

/-! ## Balances, events and the ends of a run -/

/-- The two balances, or a pair of prices.
SOURCE docs/spec/evaluator/FUELED-RUN.md: "k=(W,C) consists of two separate finite natural allowances" -/
structure Pair where
  W : Nat
  C : Nat
deriving DecidableEq, Repr

/-- One committed event. -/
structure Event where
  site : Site
  visit : Nat
  row : Row
  work : Nat
  cons : Nat
deriving DecidableEq, Repr

/-- SOURCE docs/spec/evaluator/ENTRY.md: "The run account's committed pair is the componentwise sum of its committed debits, (0,0) for an empty account." -/
def total : List Event → Pair
  | [] => ⟨0, 0⟩
  | e :: t => ⟨(total t).W + e.work, (total t).C + e.cons⟩

/-- The kind of allowance that was short. -/
inductive Axis where
  | work | construction
deriving DecidableEq, Repr

/-- The record of a refused event. `rows` are the rows that are still possible: one, or both of a `get`
that has not looked at the position. With `operands` the exact construction can be recomputed from the record.
SOURCE docs/spec/evaluator/ENTRY.md: "At the first unpaid event, report requested work and construction, balances before the attempt, and the deficit in each known component" -/
structure Refusal where
  site : Site
  visit : Nat
  rows : List Row
  axis : Axis
  work : Nat
  lo : Nat
  hi : Nat
  before : Pair
  operands : List Value
deriving Repr

/-- The deficits.
SOURCE compiler/m2/editions/E3/EDITION.md: "For a known request (w,c) preserve both positive parts of (w−W,c−C), work first."
SOURCE compiler/m2/editions/E3/EDITION.md: "Keep D={max(0,s′−C) for s′ in S}, min D, sufficient if max D=0, short if min D>0, otherwise undetermined." -/
def Refusal.workDeficit (r : Refusal) : Nat := r.work - r.before.W
@[inherit_doc Refusal.workDeficit] def Refusal.consDeficitLo (r : Refusal) : Nat := r.lo - r.before.C
@[inherit_doc Refusal.workDeficit] def Refusal.consDeficitHi (r : Refusal) : Nat := r.hi - r.before.C

/-- The three instants at which the host may interrupt.
SOURCE compiler/m2/editions/E3/EDITION.md: "The exact after strings are "before-quote", "hold" and "commit". These denote before Quote, after full hold and after Commit respectively." -/
inductive After where
  | beforeQuote | hold | commit
deriving DecidableEq, Repr

/-- SOURCE compiler/m2/editions/E3/EDITION.md: "In context.schedule use the string "no-external-interruption" or the object {"selection":[d,o,v],"after":a,"cause":c} with just these fields." -/
structure Interrupt where
  site : Site
  visit : Nat
  after : After
  cause : String
deriving DecidableEq, Repr

/-- `none` is the schedule without an interruption. -/
abbrev Schedule := Option Interrupt

/-- Does the schedule interrupt this visit of this site at this instant? -/
def Schedule.hits (σ : Schedule) (s : Site) (visit : Nat) (a : After) : Bool :=
  match σ with
  | none => false
  | some i => i.site = s ∧ i.visit = visit ∧ i.after = a

/-- All ways in which a run can end.
* `returned`: the value of the entry.
* `failed`: SOURCE docs/spec/evaluator/UNMATCHED.md: "If none matches, end with failed(payload, held) using the failing definition ID and all its obtained arguments in parameter order, with an empty held set."
* `cut`: SOURCE docs/spec/evaluator/ENTRY.md: "The first unpaid event ends the evaluation, and earlier commits stand."
* `interrupted`: the scheduled stop of the host, with the pair outstanding at that instant.
* `malformed`: the program was one that the edition refuses before entry. `Admission.lean` proves
  that no admitted program ends so.
Storage and delivery failures of a physical run are left out (CHOICE 4). -/
inductive End where
  | returned (v : Value)
  | failed (f : Nat) (args : List Value)
  | cut (r : Refusal)
  | interrupted (i : Interrupt) (outstanding : Pair)
  | malformed
deriving Repr

/-- SOURCE docs/spec/evaluator/COMPARISON.md: "A run is *finished* when it returned or failed; *unfinished* when it waits, was cut, stopped or ended in a fault." -/
def End.finished : End → Bool
  | .returned _ | .failed _ _ => true
  | _ => false

/-- The end of a run, the balances left, and the committed events, the latest first. -/
structure Outcome where
  result : End
  bal : Pair
  trace : List Event
deriving Repr

/-! ## What comes next -/

/-- The forms that first obtain their children and then make one event. -/
inductive Op where
  | call (f : Nat)
  | tup
  | cas (c : Choice) (j : Nat)
  | prim (op : PrimOp)
  | len
  | get
deriving Repr

/-- What the run is about to do. -/
inductive Control where
  /-- the entry with its input -/
  | enter (v : Value)
  /-- evaluate an expression in an environment -/
  | eval (env : List Value) (e : Expr)
  /-- obtain the children `todo` in order, after `done`, for the event `op` at `s` -/
  | obtain (env : List Value) (s : Site) (op : Op) (done : List Value) (todo : List Expr)
  /-- after a paid call: into the body, or to the rules -/
  | transfer (f : Nat) (args : List Value)
  /-- hand a value to the waiting frame -/
  | ret (v : Value)
deriving Repr

/-- What waits for a value. -/
inductive Frame where
  | letBody (env : List Value) (body : Expr)
  | child (env : List Value) (s : Site) (op : Op) (done : List Value) (todo : List Expr)
  | arms (env : List Value) (c : Choice) (arms : List (Nat × Expr)) (els : Option Expr)
deriving Repr

/-- The next thing: a free structural move, an event to be paid, or an end. -/
inductive Plan where
  | move (c : Control) (k : List Frame)
  | pay (s : Site) (q : Quote) (c : Control) (k : List Frame)
  | halt (e : End)
deriving Repr

/-- The row of a form whose children are all obtained, and where it leads once paid. -/
def Op.priced : Op → List Value → Option (Quote × Control)
  | .call f, vs => some (callQuote, .transfer f vs)
  | .tup, vs => some (tupleQuote vs, .ret (.tuple vs))
  | .cas c j, [v] => some (caseQuote v, .ret (.case c j v))
  | .prim op, [x, y] => some ((primEvent op x y).1, .ret (primEvent op x y).2)
  | .len, [t] => some ((lengthEvent t).1, .ret (lengthEvent t).2)
  | .get, [t, i] => some ((getEvent t i).1, .ret (getEvent t i).2)
  | _, _ => none

/-- The event of a form: its row together with the operands. -/
def Op.event (op : Op) (vs : List Value) : Option (Quote × Control) :=
  (op.priced vs).map fun r => ({ r.1 with operands := vs }, r.2)

/-- The first branch with this number. -/
def findArm (j : Nat) : List (Nat × Expr) → Option Expr
  | [] => none
  | (i, e) :: rest => if i = j then some e else findArm j rest

/-- Case analysis of an obtained subject.
SOURCE docs/spec/evaluator/ANALYSIS.md: "If w is a case of a with number j, and the retained map gives j the written branch position i, extend η by the binder d0.n.bi (n the analysis's site) mapped to the reference of w's payload."
SOURCE docs/spec/evaluator/ANALYSIS.md: "If w is a case of a with number j and the map gives j no branch, evaluate the else body in η, unchanged, from K₁."
SOURCE docs/spec/evaluator/ANALYSIS.md: "If w is not a case of a, the result is the bare none, the admitted constant, with balances K₁ and state unchanged. Neither a branch nor the else runs." -/
def analyse (env : List Value) (c : Choice) (arms : List (Nat × Expr)) (els : Option Expr) :
    Value → Option Control
  | .case c' j v =>
    if c' = c then
      match findArm j arms, els with
      | some e, _ => some (.eval (v :: env) e)
      | none, some e => some (.eval env e)
      | none, none => none
    else some (.ret .none)
  | _ => some (.ret .none)

/-- The site of the entry event.
SOURCE compiler/m2/editions/E3/EDITION.md: "Reserve occurrence entry for the top entry event." -/
def Program.entrySite (P : Program) : Site := ⟨((P.defs[P.entry]?).map Def.name).getD "", "entry"⟩

/-- What comes next. It depends on the program, the control and the waiting frames, not on balances.
SOURCE compiler/m2/editions/E3/EDITION.md: "Obtain children in written order." -/
def plan (P : Program) : Control → List Frame → Plan
  -- SOURCE docs/spec/evaluator/ENTRY.md: "If q ≤ k, the top entry pays q, binds `x` to v and evaluates the body as P-Call does"
  | .enter v, k => .pay P.entrySite entryQuote (.transfer P.entry [v]) k
  -- SOURCE docs/spec/evaluator/LOCAL.md: "Hold (1,0), select η(x), which constructs nothing, and commit the debit (1,0), the selected reference and the record together."
  | .eval env (.loc s i), k =>
    match env[i]? with
    | some v => .pay s localQuote (.ret v) k
    | none => .halt .malformed
  -- SOURCE docs/spec/evaluator/LITERAL.md: "Reaching the literal in execution is an event and is charged."
  | .eval _ (.lit s v), k => .pay s literalQuote (.ret v) k
  -- SOURCE compiler/m2/editions/E3/EDITION.md: "| let | structural | Evaluate initializer once, extend the same activation, evaluate the body, discharge and forward."
  | .eval env (.letIn _ a b), k => .move (.eval env a) (.letBody env b :: k)
  | .eval env (.call s f es), k => .move (.obtain env s (.call f) [] es) k
  | .eval env (.tup s es), k => .move (.obtain env s .tup [] es) k
  | .eval env (.cas s c j e), k => .move (.obtain env s (.cas c j) [] [e]) k
  -- SOURCE compiler/m2/editions/E3/EDITION.md: "| choice.analysis | structural | Reading A, one subject and only the selected continuation. Outside yields structural none."
  | .eval env (.caseOf _ e c arms els), k => .move (.eval env e) (.arms env c arms els :: k)
  | .eval env (.prim s op l r), k => .move (.obtain env s (.prim op) [] [l, r]) k
  | .eval env (.len s t), k => .move (.obtain env s .len [] [t]) k
  | .eval env (.get s t i), k => .move (.obtain env s .get [] [t, i]) k
  -- SOURCE compiler/m2/editions/E3/EDITION.md: "| arguments.order | structural | Evaluate left to right once per reach."
  | .obtain env s op done (e :: es), k => .move (.eval env e) (.child env s op done es :: k)
  | .obtain _ s op done [], k =>
    match op.event done with
    | some (q, c) => .pay s q c k
    | none => .halt .malformed
  | .transfer f vs, k =>
    match P.defs[f]? with
    | none => .halt .malformed
    | some d =>
      match d.body with
      -- SOURCE docs/spec/evaluator/CALL.md: "Evaluate the callee body under the parameter map xᵢ ↦ vᵢ, in its fresh activation, with state s and pair K − q."
      | .plain e => .move (.eval vs e) k
      -- SOURCE compiler/m2/editions/E3/EDITION.md: "| match.heads | structural | Inspect complete heads in order after paid transfer, install the first complete substitution."
      | .ruled rs =>
        match firstMatch rs vs with
        | some (bs, e) => .move (.eval bs e) k
        -- SOURCE docs/spec/evaluator/UNMATCHED.md: "Propagate the failure without changing the failing definition, payload or held values."
        | none => .halt (.failed f vs)
  | .ret v, [] => .halt (.returned v)
  | .ret v, .letBody env b :: k => .move (.eval (v :: env) b) k
  | .ret v, .child env s op done es :: k => .move (.obtain env s op (done ++ [v]) es) k
  | .ret v, .arms env c arms els :: k =>
    match analyse env c arms els v with
    | some c' => .move c' k
    | none => .halt .malformed

/-! ## Steps and runs -/

/-- A state of a run. -/
structure Config where
  control : Control
  stack : List Frame
  bal : Pair
  trace : List Event
deriving Repr

/-- After one step: a further state, or the end. -/
inductive Next where
  | go (c : Config)
  | stop (o : Outcome)
deriving Repr

/-- The number of this visit. An event is numbered when its operands are there, so of two visits of one site, one
inside the operands of the other, the inner one has the lower number. Every earlier visit has committed, or the run
would have ended there; so counting commits counts visits (CHOICE 8, settled).
SOURCE docs/spec/evaluator/ENTRY.md: "a *visit* numbers the arrivals at one site within a run, from 1"
SOURCE compiler/m2/editions/E3/EDITION.md: "A priced site is reached when its operands have returned, just before its quote, also when a stop comes there. So where a site is reached again inside its own operands, the inner event has the lower number." -/
def visitOf (s : Site) (t : List Event) : Nat := t.countP (fun e => decide (e.site = s)) + 1

/-- One event: boundary before the quote, check of work, check of construction, full hold, commit.
SOURCE compiler/m2/editions/E3/EDITION.md: "Failure pays nothing."
SOURCE compiler/m2/editions/E3/EDITION.md: "If short, write a ConstructionCheck fragment, report (0,c−C) deficits and release without debit."
SOURCE docs/spec/evaluator/FUELED-RUN.md: "If both axes are short, work is primary and the construction shortfall is retained, decided."
SOURCE compiler/m2/editions/E3/EDITION.md: "Neither earlier phase has a terminal.commit." -/
def pay (σ : Schedule) (s : Site) (q : Quote) (c : Control) (k : List Frame)
    (b : Pair) (t : List Event) : Next :=
  let v := visitOf s t
  let e : Event := ⟨s, v, q.row, q.work, q.cons⟩
  let b' : Pair := ⟨b.W - q.work, b.C - q.cons⟩
  let stopped (a : After) (out : Pair) (b : Pair) (t : List Event) : Next :=
    match σ with
    | some i => .stop ⟨.interrupted { i with after := a } out, b, t⟩
    | none => .stop ⟨.malformed, b, t⟩
  if σ.hits s v .beforeQuote then stopped .beforeQuote ⟨0, 0⟩ b t
  else if b.W < q.work then .stop ⟨.cut ⟨s, v, q.row.ifRefused, .work, q.work, q.lo, q.hi, b, q.operands⟩, b, t⟩
  else if b.C < q.cons then
    .stop ⟨.cut ⟨s, v, q.row.ifRefused, .construction, q.work, q.cons, q.cons, b, q.operands⟩, b, t⟩
  else if σ.hits s v .hold then stopped .hold ⟨q.work, q.cons⟩ b t
  else if σ.hits s v .commit then stopped .commit ⟨0, 0⟩ b' (e :: t)
  else .go ⟨c, k, b', e :: t⟩

/-- One step of a run. -/
def step (P : Program) (σ : Schedule) (c : Config) : Next :=
  match plan P c.control c.stack with
  | .move c' k => .go ⟨c', k, c.bal, c.trace⟩
  | .pay s q c' k => pay σ s q c' k c.bal c.trace
  | .halt e => .stop ⟨e, c.bal, c.trace⟩

/-- `Reach P σ c c'`: some number of steps, zero included, leads from c to c'. -/
inductive Reach (P : Program) (σ : Schedule) : Config → Config → Prop where
  | refl (c) : Reach P σ c c
  | step {c c₁ c₂} : step P σ c = .go c₁ → Reach P σ c₁ c₂ → Reach P σ c c₂

/-- The run from c ends with o. -/
def Ends (P : Program) (σ : Schedule) (c : Config) (o : Outcome) : Prop :=
  ∃ c', Reach P σ c c' ∧ step P σ c' = .stop o

/-- The state in which a run of the program on an input starts. -/
def start (input : Value) (allowance : Pair) : Config := ⟨.enter input, [], allowance, []⟩

/-- `Runs P σ input k o`: the run of P on the input with allowance k ends with o. -/
def Runs (P : Program) (σ : Schedule) (input : Value) (k : Pair) (o : Outcome) : Prop :=
  Ends P σ (start input k) o

end LoomE3
