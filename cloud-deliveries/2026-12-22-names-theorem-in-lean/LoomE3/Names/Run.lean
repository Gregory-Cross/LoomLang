import LoomE3.Names.Named
/-
The run with names, for any naming rule. Each definition follows the one of the same name in
`LoomE3/Run.lean`; prices are taken from there, by way of the contents.
-/
namespace LoomE3.Names

/-! ## Matching -/

/-- `Pattern.fit` with names. The payload of `con0` is recognised by its content, the empty tuple, and not
by the name of the admitted constant.
SOURCE docs/spec/evaluator/MATCH.md: "A head with no subpattern in that constructor requires the empty tuple as its payload." -/
def fit : Pattern → NValue → Option (List NValue)
  | .var, v => some [v]
  | .con0 c j, .case _ c' j' (.tuple _ []) => if c = c' ∧ j = j' then some [] else none
  | .con1 c j p, .case _ c' j' v => if c = c' ∧ j = j' then fit p v else none
  | _, _ => none

def nfitHead : List Pattern → List NValue → Option (List NValue)
  | [], [] => some []
  | p :: ps, v :: vs =>
    match fit p v, nfitHead ps vs with
    | some bs, some cs => some (bs ++ cs)
    | _, _ => none
  | _, _ => none

def nfirstMatch : List LoomE3.Rule → List NValue → Option (List NValue × Expr)
  | [], _ => none
  | r :: rs, vs =>
    match nfitHead r.patterns vs with
    | some bs => some (bs, r.body)
    | none => nfirstMatch rs vs

/-! ## States and records -/

/-- `Control` with names. -/
inductive NControl where
  | enter (v : NValue)
  | eval (env : List NValue) (e : Expr)
  | obtain (env : List NValue) (s : Site) (op : Op) (done : List NValue) (todo : List Expr)
  | transfer (f : Nat) (args : List NValue)
  | ret (v : NValue)
deriving Repr

/-- `Frame` with names. -/
inductive NFrame where
  | letBody (env : List NValue) (body : Expr)
  | child (env : List NValue) (s : Site) (op : Op) (done : List NValue) (todo : List Expr)
  | arms (env : List NValue) (c : Choice) (arms : List (Nat × Expr)) (els : Option Expr)
deriving Repr

/-- What a paid event did to names: it formed a value (key, name, and `interned` if the record has that
member), it selected a value that was there, or it moved on into a body. -/
inductive Act where
  | formed (key : Key) (name : Name) (interned : Option Bool)
  | chose (name : Name)
  | entered
deriving DecidableEq, Repr

/-- One committed event with the names of its operands. -/
structure NEvent where
  base : Event
  operands : List Name
  act : Act
deriving DecidableEq, Repr

/-- `End` with names. -/
inductive NEnd where
  | returned (v : NValue)
  | failed (f : Nat) (args : List NValue)
  | cut (r : Refusal) (operands : List Name)
  | interrupted (i : Interrupt) (outstanding : Pair)
  | malformed
deriving Repr

/-- What the payment of an event leads to: on with a control, or a formation, which needs a name. -/
inductive Effect where
  | go (act : Act) (c : NControl)
  | form (w : Shape)
deriving Repr

inductive NPlan where
  | move (c : NControl) (k : List NFrame)
  | pay (s : Site) (q : Quote) (operands : List Name) (e : Effect) (k : List NFrame)
  | halt (e : NEnd)
deriving Repr

/-- The effect of selecting a value that is there. -/
def Effect.choose (v : NValue) : Effect := .go (.chose v.name) (.ret v)

/-! ## The effect of each priced row -/

/-- `add`, `sub` and `compare`. On naturals each of them forms a value; the answer of `compare` holds the
admitted empty tuple. On a wrong kind the admitted none is selected.
SOURCE compiler/m2/editions/E3/EDITION.md: "Compare uses R=3 and T=4p, pays construction 2 once and produces order.0, .1 or .2 over admitted empty for less, equal or greater."
SOURCE compiler/m2/editions/E3/EDITION.md: "Wrong kind returns the admitted none on payment." -/
def primEffect (D : Catalogue) : PrimOp → NValue → NValue → Effect
  | .add, .nat _ x, .nat _ y => .form (.nat (x + y))
  | .sub, .nat _ x, .nat _ y => .form (.nat (x - y))
  | .compare, .nat _ x, .nat _ y =>
    .form (.case order (if x < y then 0 else if x = y then 1 else 2) (D.dress .empty))
  | _, _, _ => .choose (D.dress .none)

/-- SOURCE compiler/m2/editions/E3/EDITION.md: "Construct natural j even at j=0." -/
def lengthEffect (D : Catalogue) : NValue → Effect
  | .tuple _ vs => .form (.nat vs.length)
  | _ => .choose (D.dress .none)

/-- SOURCE compiler/m2/editions/E3/EDITION.md: "Select zero-based field i after the funded position check." -/
def getEffect (D : Catalogue) : NValue → NValue → Effect
  | .tuple _ vs, .nat _ i =>
    match vs[i]? with
    | some v => .choose v
    | none => .choose (D.dress .none)
  | _, _ => .choose (D.dress .none)

def effect (D : Catalogue) : Op → List NValue → Option Effect
  | .call f, vs => some (.go .entered (.transfer f vs))
  | .tup, vs => some (.form (.tuple vs))
  | .cas c j, [v] => some (.form (.case c j v))
  | .prim op, [x, y] => some (primEffect D op x y)
  | .len, [t] => some (lengthEffect D t)
  | .get, [t, i] => some (getEffect D t i)
  | _, _ => none

/-- The quote is the one of `LoomE3/Price.lean`, for the contents of the operands. -/
def event (D : Catalogue) (op : Op) (vs : List NValue) : Option (Quote × Effect) :=
  match op.event (vs.map NValue.erase), effect D op vs with
  | some (q, _), some e => some (q, e)
  | _, _ => none

def nanalyse (D : Catalogue) (env : List NValue) (c : Choice) (arms : List (Nat × Expr)) (els : Option Expr) :
    NValue → Option NControl
  | .case _ c' j v =>
    if c' = c then
      match findArm j arms, els with
      | some e, _ => some (.eval (v :: env) e)
      | none, some e => some (.eval env e)
      | none, none => none
    else some (.ret (D.dress .none))
  | _ => some (.ret (D.dress .none))

/-- `plan` with names. -/
def nplan (D : Catalogue) (P : Program) : NControl → List NFrame → NPlan
  | .enter v, k => .pay P.entrySite entryQuote [v.name] (.go .entered (.transfer P.entry [v])) k
  | .eval env (.loc s i), k =>
    match env[i]? with
    | some v => .pay s localQuote [] (.choose v) k
    | none => .halt .malformed
  | .eval _ (.lit s v), k => .pay s literalQuote [] (.choose (D.dress v)) k
  | .eval env (.letIn _ a b), k => .move (.eval env a) (.letBody env b :: k)
  | .eval env (.call s f es), k => .move (.obtain env s (.call f) [] es) k
  | .eval env (.tup s es), k => .move (.obtain env s .tup [] es) k
  | .eval env (.cas s c j e), k => .move (.obtain env s (.cas c j) [] [e]) k
  | .eval env (.caseOf _ e c arms els), k => .move (.eval env e) (.arms env c arms els :: k)
  | .eval env (.prim s op l r), k => .move (.obtain env s (.prim op) [] [l, r]) k
  | .eval env (.len s t), k => .move (.obtain env s .len [] [t]) k
  | .eval env (.get s t i), k => .move (.obtain env s .get [] [t, i]) k
  | .obtain env s op done (e :: es), k => .move (.eval env e) (.child env s op done es :: k)
  | .obtain _ s op done [], k =>
    match event D op done with
    | some (q, e) => .pay s q (done.map NValue.name) e k
    | none => .halt .malformed
  | .transfer f vs, k =>
    match P.defs[f]? with
    | none => .halt .malformed
    | some d =>
      match d.body with
      | .plain e => .move (.eval vs e) k
      | .ruled rs =>
        match nfirstMatch rs vs with
        | some (bs, e) => .move (.eval bs e) k
        | none => .halt (.failed f vs)
  | .ret v, [] => .halt (.returned v)
  | .ret v, .letBody env b :: k => .move (.eval (v :: env) b) k
  | .ret v, .child env s op done es :: k => .move (.obtain env s op (done ++ [v]) es) k
  | .ret v, .arms env c arms els :: k =>
    match nanalyse D env c arms els v with
    | some c' => .move c' k
    | none => .halt .malformed

/-! ## Steps and runs -/

/-- A state of a run with names. `names` is what the naming rule keeps. -/
structure NConfig (S : Type) where
  control : NControl
  stack : List NFrame
  bal : Pair
  trace : List NEvent
  names : S
deriving Repr

structure NOutcome (S : Type) where
  result : NEnd
  bal : Pair
  trace : List NEvent
  names : S
deriving Repr

inductive NNext (S : Type) where
  | go (c : NConfig S)
  | stop (o : NOutcome S)
deriving Repr

/-- The committed effect: only a formation asks the rule, and so only a formation changes what it keeps. -/
def Effect.commit {S : Type} (R : Rule S) (m : S) : Effect → Act × NControl × S
  | .go a c => (a, c, m)
  | .form w => let r := R.form m w.key; (.formed w.key r.1 r.2.1, .ret (w.named r.1), r.2.2)

/-- `pay` with names. Everything before the commit, and so every refusal and every stop before it, leaves
`names` as it was.
SOURCE docs/spec/evaluator/ADD.md: "It discards unpublished staging, including tentative interner entries, and releases the private reservation." -/
def npay {S : Type} (R : Rule S) (σ : Schedule) (s : Site) (q : Quote) (ops : List Name) (e : Effect)
    (k : List NFrame) (b : Pair) (t : List NEvent) (m : S) : NNext S :=
  let v := visitOf s (t.map NEvent.base)
  let r := e.commit R m
  let x : NEvent := ⟨⟨s, v, q.row, q.work, q.cons⟩, ops, r.1⟩
  let b' : Pair := ⟨b.W - q.work, b.C - q.cons⟩
  let stopped (a : After) (out : Pair) (b : Pair) (t : List NEvent) (m : S) : NNext S :=
    match σ with
    | some i => .stop ⟨.interrupted { i with after := a } out, b, t, m⟩
    | none => .stop ⟨.malformed, b, t, m⟩
  if σ.hits s v .beforeQuote then stopped .beforeQuote ⟨0, 0⟩ b t m
  else if b.W < q.work then
    .stop ⟨.cut ⟨s, v, q.row, .work, q.work, q.lo, q.hi, b, q.operands⟩ ops, b, t, m⟩
  else if b.C < q.cons then
    .stop ⟨.cut ⟨s, v, q.row, .construction, q.work, q.cons, q.cons, b, q.operands⟩ ops, b, t, m⟩
  else if σ.hits s v .hold then stopped .hold ⟨q.work, q.cons⟩ b t m
  else if σ.hits s v .commit then stopped .commit ⟨0, 0⟩ b' (x :: t) r.2.2
  else .go ⟨r.2.1, k, b', x :: t, r.2.2⟩

def nstep {S : Type} (R : Rule S) (D : Catalogue) (P : Program) (σ : Schedule) (c : NConfig S) : NNext S :=
  match nplan D P c.control c.stack with
  | .move c' k => .go ⟨c', k, c.bal, c.trace, c.names⟩
  | .pay s q ops e k => npay R σ s q ops e k c.bal c.trace c.names
  | .halt e => .stop ⟨e, c.bal, c.trace, c.names⟩

def nstart {S : Type} (D : Catalogue) (m : S) (input : Value) (allowance : Pair) : NConfig S :=
  ⟨.enter (D.dress input), [], allowance, [], m⟩

/-! ## Dropping the names -/

def NControl.erase : NControl → Control
  | .enter v => .enter v.erase
  | .eval env e => .eval (env.map NValue.erase) e
  | .obtain env s op done todo => .obtain (env.map NValue.erase) s op (done.map NValue.erase) todo
  | .transfer f vs => .transfer f (vs.map NValue.erase)
  | .ret v => .ret v.erase

def NFrame.erase : NFrame → Frame
  | .letBody env b => .letBody (env.map NValue.erase) b
  | .child env s op done todo => .child (env.map NValue.erase) s op (done.map NValue.erase) todo
  | .arms env c as d => .arms (env.map NValue.erase) c as d

def NEnd.erase : NEnd → End
  | .returned v => .returned v.erase
  | .failed f vs => .failed f (vs.map NValue.erase)
  | .cut r _ => .cut r
  | .interrupted i o => .interrupted i o
  | .malformed => .malformed

def Effect.erase : Effect → Control
  | .go _ c => c.erase
  | .form w => .ret w.erase

def NPlan.erase : NPlan → Plan
  | .move c k => .move c.erase (k.map NFrame.erase)
  | .pay s q _ e k => .pay s q e.erase (k.map NFrame.erase)
  | .halt e => .halt e.erase

def NConfig.erase {S : Type} (c : NConfig S) : Config :=
  ⟨c.control.erase, c.stack.map NFrame.erase, c.bal, c.trace.map NEvent.base⟩

def NOutcome.erase {S : Type} (o : NOutcome S) : Outcome :=
  ⟨o.result.erase, o.bal, o.trace.map NEvent.base⟩

def NNext.erase {S : Type} : NNext S → Next
  | .go c => .go c.erase
  | .stop o => .stop o.erase

theorem fit_erase : (p : Pattern) → (v : NValue) → (fit p v).map (List.map NValue.erase) = p.fit v.erase
  | .var, v => by simp [fit, Pattern.fit]
  | .con0 c j, .nat _ _ => by simp [fit, NValue.erase, Pattern.fit]
  | .con0 c j, .tuple _ _ => by simp [fit, NValue.erase, Pattern.fit]
  | .con0 c j, .case _ c' j' (.nat _ _) => by simp [fit, NValue.erase, Pattern.fit]
  | .con0 c j, .case _ c' j' (.case _ _ _ _) => by simp [fit, NValue.erase, Pattern.fit]
  | .con0 c j, .case _ c' j' (.tuple _ []) => by
      simp only [fit, NValue.erase, eraseAll, Pattern.fit]; split <;> rfl
  | .con0 c j, .case _ c' j' (.tuple _ (_ :: _)) => by simp [fit, NValue.erase, eraseAll, Pattern.fit]
  | .con1 c j p, .nat _ _ => by simp [fit, NValue.erase, Pattern.fit]
  | .con1 c j p, .tuple _ _ => by simp [fit, NValue.erase, Pattern.fit]
  | .con1 c j p, .case _ c' j' v => by
      simp only [fit, NValue.erase, Pattern.fit]; split
      · exact fit_erase p v
      · rfl

theorem fitHead_erase (ps : List Pattern) (vs : List NValue) :
    (nfitHead ps vs).map (List.map NValue.erase) = fitHead ps (vs.map NValue.erase) := by
  induction ps generalizing vs with
  | nil => cases vs <;> simp [nfitHead, fitHead]
  | cons p ps ih =>
    cases vs with
    | nil => simp [nfitHead, fitHead]
    | cons v vs =>
      simp only [nfitHead, List.map_cons, fitHead, ← fit_erase, ← ih]
      cases fit p v <;> cases nfitHead ps vs <;> simp

theorem firstMatch_erase (rs : List LoomE3.Rule) (vs : List NValue) :
    (nfirstMatch rs vs).map (fun r => (r.1.map NValue.erase, r.2)) = firstMatch rs (vs.map NValue.erase) := by
  induction rs with
  | nil => rfl
  | cons r rs ih =>
    simp only [nfirstMatch, firstMatch, ← fitHead_erase]
    cases nfitHead r.patterns vs <;> simp [ih]

theorem primEffect_erase (D : Catalogue) (op : PrimOp) (x y : NValue) :
    (primEffect D op x y).erase = .ret (primEvent op x.erase y.erase).2 := by
  cases op <;> cases x <;> cases y <;>
    simp [primEffect, Effect.erase, Effect.choose, Shape.erase, NControl.erase, NValue.erase, primEvent, orderOf]

theorem lengthEffect_erase (D : Catalogue) (t : NValue) :
    (lengthEffect D t).erase = .ret (lengthEvent t.erase).2 := by
  cases t <;>
    simp [lengthEffect, Effect.erase, Effect.choose, Shape.erase, NControl.erase, NValue.erase, lengthEvent, eraseAll_eq]

theorem getEffect_erase (D : Catalogue) (t i : NValue) :
    (getEffect D t i).erase = .ret (getEvent t.erase i.erase).2 := by
  cases t with
  | tuple a vs =>
    cases i with
    | nat b n =>
      simp only [getEffect, NValue.erase, getEvent, eraseAll_eq, List.getElem?_map]
      cases vs[n]? <;> simp [Effect.erase, Effect.choose, NControl.erase]
    | _ => simp [getEffect, Effect.erase, Effect.choose, NControl.erase, NValue.erase, getEvent]
  | _ => simp [getEffect, Effect.erase, Effect.choose, NControl.erase, NValue.erase, getEvent]

theorem effect_erase (D : Catalogue) (op : Op) (vs : List NValue) :
    (effect D op vs).map Effect.erase = (op.priced (vs.map NValue.erase)).map (·.2) := by
  unfold effect
  split
  · simp [Op.priced, Effect.erase, NControl.erase]
  · simp [Op.priced, Effect.erase, Shape.erase]
  · simp [Op.priced, Effect.erase, Shape.erase]
  · simp [Op.priced, primEffect_erase]
  · simp [Op.priced, lengthEffect_erase]
  · simp [Op.priced, getEffect_erase]
  · rename_i h1 h2 h3 h4 h5 h6
    unfold Op.priced
    split <;> rename_i he
    · exact absurd rfl (h1 _)
    · exact absurd rfl h2
    · rcases vs with _ | ⟨v, _ | ⟨w, vs⟩⟩ <;> simp at he
      exact absurd rfl (h3 _ _ _ rfl)
    · rcases vs with _ | ⟨v, _ | ⟨w, _ | ⟨u, vs⟩⟩⟩ <;> simp at he
      exact absurd rfl (h4 _ _ _ rfl)
    · rcases vs with _ | ⟨v, _ | ⟨w, vs⟩⟩ <;> simp at he
      exact absurd rfl (h5 _ rfl)
    · rcases vs with _ | ⟨v, _ | ⟨w, _ | ⟨u, vs⟩⟩⟩ <;> simp at he
      exact absurd rfl (h6 _ _ rfl)
    · rfl

theorem event_erase (D : Catalogue) (op : Op) (vs : List NValue) :
    (event D op vs).map (fun r => (r.1, r.2.erase)) = op.event (vs.map NValue.erase) := by
  have h := effect_erase D op vs
  unfold event Op.event
  cases hp : op.priced (vs.map NValue.erase) with
  | none => simp
  | some r =>
    rw [hp] at h
    cases he : effect D op vs with
    | none => rw [he] at h; simp at h
    | some e => rw [he] at h; simp at h; simp [h]

theorem analyse_erase (D : Catalogue) (env : List NValue) (c : Choice) (arms : List (Nat × Expr))
    (els : Option Expr) (v : NValue) :
    (nanalyse D env c arms els v).map NControl.erase = analyse (env.map NValue.erase) c arms els v.erase := by
  cases v with
  | case a c' j v =>
    simp only [nanalyse, NValue.erase, analyse]
    split
    · cases findArm j arms <;> cases els <;> simp [NControl.erase]
    · simp [NControl.erase]
  | _ => simp [nanalyse, NValue.erase, analyse, NControl.erase]

/-- What comes next does not depend on a name. -/
theorem plan_erase (D : Catalogue) (P : Program) (c : NControl) (k : List NFrame) :
    (nplan D P c k).erase = plan P c.erase (k.map NFrame.erase) := by
  unfold nplan
  split
  case h_2 k env s i =>
    simp only [NControl.erase, plan, List.getElem?_map]
    cases env[i]? <;> simp [NPlan.erase, NEnd.erase, Effect.erase, Effect.choose, NControl.erase]
  case h_13 k env s op done =>
    simp only [NControl.erase, plan, ← event_erase D]
    cases event D op done <;> simp [NPlan.erase, NEnd.erase]
  case h_14 k f vs =>
    simp only [NControl.erase, plan]
    cases P.defs[f]? with
    | none => rfl
    | some d =>
      cases hd : d.body with
      | plain e => simp [hd, NPlan.erase, NControl.erase]
      | ruled rs =>
        simp only [hd, ← firstMatch_erase]
        cases nfirstMatch rs vs <;> simp [NPlan.erase, NEnd.erase, NControl.erase]
  case h_18 v env c arms els k =>
    simp only [NControl.erase, List.map_cons, NFrame.erase, plan, ← analyse_erase D]
    cases nanalyse D env c arms els v <;> simp [NPlan.erase, NEnd.erase]
  all_goals simp [NPlan.erase, NControl.erase, NFrame.erase, NEnd.erase, Effect.erase, Effect.choose, plan]

theorem commit_erase {S : Type} (R : Rule S) (m : S) (e : Effect) : (e.commit R m).2.1.erase = e.erase := by
  cases e <;> simp [Effect.commit, Effect.erase, NControl.erase]

theorem pay_erase {S : Type} (R : Rule S) (σ : Schedule) (s : Site) (q : Quote) (ops : List Name) (e : Effect)
    (k : List NFrame) (b : Pair) (t : List NEvent) (m : S) :
    (npay R σ s q ops e k b t m).erase = pay σ s q e.erase (k.map NFrame.erase) b (t.map NEvent.base) := by
  unfold npay pay
  simp only
  cases σ <;> (repeat' split) <;>
    simp_all [NNext.erase, NOutcome.erase, NEnd.erase, NConfig.erase, commit_erase]

/-- One step with names, whatever the naming rule, is the step without them. -/
theorem step_erase {S : Type} (R : Rule S) (D : Catalogue) (P : Program) (σ : Schedule) (c : NConfig S) :
    (nstep R D P σ c).erase = step P σ c.erase := by
  unfold nstep step
  simp only [NConfig.erase, ← plan_erase D]
  cases nplan D P c.control c.stack with
  | move c' k => simp [NPlan.erase, NNext.erase, NConfig.erase]
  | pay s q ops e k => simp only [NPlan.erase, pay_erase]
  | halt e => simp [NPlan.erase, NNext.erase, NOutcome.erase]

theorem nstep_go {S : Type} {R : Rule S} {D P σ} {c c' : NConfig S} (h : nstep R D P σ c = .go c') :
    step P σ c.erase = .go c'.erase := by rw [← step_erase R D, h]; rfl

/-- The run with names, step by step. It ends because the run without names does. -/
def nrun {S : Type} (R : Rule S) (D : Catalogue) (P : Program) (σ : Schedule) (c : NConfig S) : NOutcome S :=
  match _h : nstep R D P σ c with
  | .stop o => o
  | .go c' => nrun R D P σ c'
termination_by (c.erase.bal.W, measureOf P c.erase.control c.erase.stack)
decreasing_by exact step_down (nstep_go (by assumption))

theorem nrun_stop {S : Type} {R : Rule S} {D P σ} {c : NConfig S} {o} (h : nstep R D P σ c = .stop o) :
    nrun R D P σ c = o := by
  rw [nrun]; split
  · rename_i h'; rw [h] at h'; cases h'; rfl
  · rename_i h'; rw [h] at h'; cases h'

theorem nrun_go {S : Type} {R : Rule S} {D P σ} {c c' : NConfig S} (h : nstep R D P σ c = .go c') :
    nrun R D P σ c = nrun R D P σ c' := by
  rw [nrun]; split
  · rename_i h'; rw [h] at h'; cases h'
  · rename_i h'; rw [h] at h'; cases h'; rfl

/-- THEOREM (erasure). For every naming rule, every catalogue of names, every program, schedule and state:
the run with names, once the names are dropped, is the run of `LoomE3/Run.lean`. -/
theorem run_erase {S : Type} (R : Rule S) (D : Catalogue) (P : Program) (σ : Schedule) (c : NConfig S) :
    (nrun R D P σ c).erase = run P σ c.erase := by
  match h : nstep R D P σ c with
  | .stop o => rw [nrun_stop h, run_stop (o := o.erase)]; rw [← step_erase R D, h]; rfl
  | .go c' => rw [nrun_go h, run_go (nstep_go h)]; exact run_erase R D P σ c'
termination_by (c.erase.bal.W, measureOf P c.erase.control c.erase.stack)
decreasing_by exact step_down (nstep_go (by assumption))

/-- The run of today: an equal value formed again gets its old name back. -/
def oldRun (D : Catalogue) (P : Program) (σ : Schedule) (input : Value) (k : Pair) : NOutcome Table :=
  nrun oldRule D P σ (nstart D D.table input k)

/-- The run of the decided rule: the k-th value formed is value k. -/
def newRun (D : Catalogue) (P : Program) (σ : Schedule) (input : Value) (k : Pair) : NOutcome Nat :=
  nrun newRule D P σ (nstart D 1 input k)

theorem nstart_erase {S : Type} (D : Catalogue) (m : S) (x : Value) (k : Pair) :
    (nstart D m x k).erase = start x k := by simp [nstart, NConfig.erase, NControl.erase, start]

theorem oldRun_erase (D P σ x k) : (oldRun D P σ x k).erase = outcome P σ x k := by
  rw [oldRun, run_erase, nstart_erase, outcome]

theorem newRun_erase (D P σ x k) : (newRun D P σ x k).erase = outcome P σ x k := by
  rw [newRun, run_erase, nstart_erase, outcome]

end LoomE3.Names
