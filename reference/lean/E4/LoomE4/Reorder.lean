import LoomE4.Total
/-
The order in which a document has its definitions doesn't matter to a run. A program numbers its definitions in the order of the document. Whoever numbers them in
another order, as the emitter of C texts does (the entry first, then by name), has another `Program`, but the same runs: the same events, prices, balances and end
(`same_runs`). Only a failure names its definition by its number, and that is renumbered.
-/
namespace LoomE4.Reorder

variable (π : Nat → Nat)

mutual
/-- Every call of definition f becomes one of π f. -/
def expr : Expr → Expr
  | .loc s i => .loc s i
  | .lit s v => .lit s v
  | .letIn s a b => .letIn s (expr a) (expr b)
  | .call s f es => .call s (π f) (all es)
  | .tup s es => .tup s (all es)
  | .cas s c j e => .cas s c j (expr e)
  | .caseOf s e c as d => .caseOf s (expr e) c (arms as) (other d)
  | .prim s op l r => .prim s op (expr l) (expr r)
  | .len s t => .len s (expr t)
  | .get s t i => .get s (expr t) (expr i)
def all : List Expr → List Expr
  | [] => []
  | e :: es => expr e :: all es
def arms : List (Nat × Expr) → List (Nat × Expr)
  | [] => []
  | (j, e) :: as => (j, expr e) :: arms as
def other : Option Expr → Option Expr
  | none => none
  | some e => some (expr e)
end
def rule (r : Rule) : Rule := ⟨r.patterns, expr π r.body⟩
def body : Body → Body
  | .plain e => .plain (expr π e)
  | .ruled rs => .ruled (rs.map (rule π))
def definition (d : Def) : Def := ⟨d.name, d.arity, body π d.body⟩

/-- Q is P with definition f at the place π f. -/
structure Reordered (P Q : Program) : Prop where
  entry : Q.entry = π P.entry
  defs : ∀ f, Q.defs[π f]? = (P.defs[f]?).map (definition π)

def op : Op → Op
  | .call f => .call (π f)
  | o => o
def control : Control → Control
  | .enter v => .enter v
  | .eval env e => .eval env (expr π e)
  | .obtain env s o vs es => .obtain env s (op π o) vs (all π es)
  | .transfer f vs => .transfer (π f) vs
  | .ret v => .ret v
def frame : Frame → Frame
  | .letBody env b => .letBody env (expr π b)
  | .child env s o vs es => .child env s (op π o) vs (all π es)
  | .arms env c as d => .arms env c (arms π as) (other π d)
def ending : End → End
  | .failed f vs => .failed (π f) vs
  | e => e
def outcome (o : Outcome) : Outcome := { o with result := ending π o.result }
def plan' : Plan → Plan
  | .move c k => .move (control π c) (k.map (frame π))
  | .pay s q c k => .pay s q (control π c) (k.map (frame π))
  | .halt e => .halt (ending π e)
def config (c : Config) : Config := { c with control := control π c.control, stack := c.stack.map (frame π) }
def next : Next → Next
  | .go c => .go (config π c)
  | .stop o => .stop (outcome π o)

theorem event_eq (o : Op) (vs : List Value) : (op π o).event vs = (o.event vs).map fun r => (r.1, control π r.2) := by
  cases o with
  | call f => rfl
  | tup => rfl
  | cas c j => match vs with | [] | [_] | _ :: _ :: _ => rfl
  | prim o => match vs with | [] | [_] | [_, _] | _ :: _ :: _ :: _ => rfl
  | len => match vs with | [] | [_] | _ :: _ :: _ => rfl
  | get => match vs with | [] | [_] | [_, _] | _ :: _ :: _ :: _ => rfl

theorem firstMatch_eq (rs : List Rule) (vs : List Value) : firstMatch (rs.map (rule π)) vs = (firstMatch rs vs).map fun r => (r.1, expr π r.2) := by
  induction rs with
  | nil => rfl
  | cons r rs ih =>
    simp only [List.map_cons, firstMatch, rule]
    cases fitHead r.patterns vs with
    | none => exact ih
    | some _ => rfl

theorem findArm_eq (j : Nat) (as : List (Nat × Expr)) : findArm j (arms π as) = (findArm j as).map (expr π) := by
  induction as with
  | nil => rfl
  | cons a as ih => simp only [arms, findArm]; split; rfl; exact ih

theorem analyse_eq (env : List Value) (c : Choice) (as : List (Nat × Expr)) (d : Option Expr) (v : Value) :
    analyse env c (arms π as) (other π d) v = (analyse env c as d v).map (control π) := by
  cases v with
  | case c' j w =>
    simp only [analyse, findArm_eq]
    split
    · cases findArm j as <;> cases d <;> rfl
    · rfl
  | _ => rfl

theorem plan_eq {P Q : Program} (h : Reordered π P Q) (c : Control) (k : List Frame) : plan Q (control π c) (k.map (frame π)) = plan' π (plan P c k) := by
  cases c with
  | enter v =>
    simp only [control, plan, Program.entrySite, h.entry, h.defs]
    cases P.defs[P.entry]? <;> rfl
  | eval env e =>
    cases e with
    | loc s i => simp only [control, expr, plan]; cases env[i]? <;> rfl
    | _ => rfl
  | obtain env s o vs es =>
    cases es with
    | nil => simp only [control, all, plan, event_eq]; cases o.event vs <;> rfl
    | cons e es => rfl
  | transfer f vs =>
    simp only [control, plan, h.defs]
    cases P.defs[f]? with
    | none => rfl
    | some d =>
      simp only [Option.map_some, definition]
      cases d.body with
      | plain e => rfl
      | ruled rs => simp only [body, firstMatch_eq]; cases firstMatch rs vs <;> rfl
  | ret v =>
    cases k with
    | nil => rfl
    | cons f k =>
      cases f with
      | arms env c as d => simp only [control, List.map_cons, frame, plan, analyse_eq]; cases analyse env c as d v <;> rfl
      | child env s o vs es => rfl
      | letBody env b => rfl

theorem pay_eq (σ : Schedule) (s : Site) (q : Quote) (c : Control) (k : List Frame) (b : Pair) (t : List Event) :
    pay σ s q (control π c) (k.map (frame π)) b t = next π (pay σ s q c k b t) := by
  simp only [pay]
  cases σ <;> (repeat' split) <;> rfl

theorem step_eq {P Q : Program} (h : Reordered π P Q) (σ : Schedule) (c : Config) : step Q σ (config π c) = next π (step P σ c) := by
  simp only [step, config, plan_eq π h]
  cases plan P c.control c.stack with
  | move c' k => rfl
  | pay s q c' k => exact pay_eq ..
  | halt e => rfl

/-- THEOREM. The reordered program has the same run. -/
theorem same_runs {P Q : Program} (h : Reordered π P Q) {σ : Schedule} {x : Value} {k : Pair} {o : Outcome} (hr : Runs P σ x k o) : Runs Q σ x k (outcome π o) := by
  obtain ⟨c, hr, hs⟩ := hr
  suffices H : ∀ c₀ c, Reach P σ c₀ c → Reach Q σ (config π c₀) (config π c) from ⟨config π c, H _ _ hr, by rw [step_eq π h, hs]; rfl⟩
  intro c₀ c h'
  induction h' with
  | refl c => exact .refl _
  | step hs _ ih => exact .step (by rw [step_eq π h, hs]; rfl) ih

/-- THEOREM. And no other: each run of the reordered program is that of the program. -/
theorem runs_back {P Q : Program} (h : Reordered π P Q) {σ : Schedule} {x : Value} {k : Pair} {o : Outcome} (hr : Runs Q σ x k o) :
    ∃ o₀, Runs P σ x k o₀ ∧ o = outcome π o₀ := by
  obtain ⟨o₀, h₀, _⟩ := run_exactly_one P σ x k
  obtain ⟨_, _, one⟩ := run_exactly_one Q σ x k
  exact ⟨o₀, h₀, (one _ hr).trans (one _ (same_runs π h h₀)).symm⟩

end LoomE4.Reorder
