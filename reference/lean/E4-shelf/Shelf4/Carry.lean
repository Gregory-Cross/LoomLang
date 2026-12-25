import LoomE3.Admission
import LoomE3.Rules
import LoomE4.Admission
import LoomE4.Rules
import Shelf4.Content
/-
A program of edition 3 runs on edition 4 as it did on edition 3: the same answer at the same price, for every program, input and allowance.
So what is proved of a program there need not be proved again here.

`on4` writes a thing of edition 3 as the thing of edition 4 with the same name; on values it is `BothEditions.lift`. `same_runs` is the
theorem on runs, `Behaves.carry` what a proof on one program uses. `LoomE4.Edition3.same_runs` in ../E4 says the same of a copy of edition 3's
definitions; this is said of `LoomE3` itself.
-/
open BothEditions
namespace LoomE3

/-! ## From one edition to the other -/

def Site.on4 (s : Site) : LoomE4.Site := ⟨s.definition, s.occurrence⟩
def PrimOp.on4 : PrimOp → LoomE4.PrimOp
  | .add => .add | .sub => .sub | .compare => .compare
mutual
def Expr.on4 : Expr → LoomE4.Expr
  | .loc s i => .loc s.on4 i
  | .lit s v => .lit s.on4 (lift v)
  | .letIn s a b => .letIn s.on4 a.on4 b.on4
  | .call s f es => .call s.on4 f (Expr.on4All es)
  | .tup s es => .tup s.on4 (Expr.on4All es)
  | .cas s c j e => .cas s.on4 (choice c) j e.on4
  | .caseOf s e c as d => .caseOf s.on4 e.on4 (choice c) (Expr.on4Arms as) (Expr.on4Else d)
  | .prim s op l r => .prim s.on4 op.on4 l.on4 r.on4
  | .len s t => .len s.on4 t.on4
  | .get s t i => .get s.on4 t.on4 i.on4
def Expr.on4All : List Expr → List LoomE4.Expr
  | [] => []
  | e :: es => e.on4 :: Expr.on4All es
def Expr.on4Arms : List (Nat × Expr) → List (Nat × LoomE4.Expr)
  | [] => []
  | (j, e) :: as => (j, e.on4) :: Expr.on4Arms as
def Expr.on4Else : Option Expr → Option LoomE4.Expr
  | none => none
  | some e => some e.on4
end
def Pattern.on4 : Pattern → LoomE4.Pattern
  | .var => .var
  | .con0 c j => .con0 (choice c) j
  | .con1 c j p => .con1 (choice c) j p.on4
def Rule.on4 (r : Rule) : LoomE4.Rule := ⟨r.patterns.map Pattern.on4, r.body.on4⟩
def Body.on4 : Body → LoomE4.Body
  | .plain e => .plain e.on4
  | .ruled rs => .ruled (rs.map Rule.on4)
def Def.on4 (d : Def) : LoomE4.Def := ⟨d.name, d.arity, d.body.on4⟩
def Program.on4 (P : Program) : LoomE4.Program := ⟨P.declared.map choice, P.defs.map Def.on4, P.entry⟩

def Pair.on4 (p : Pair) : LoomE4.Pair := ⟨p.W, p.C⟩
def Row.on4 : Row → LoomE4.Row
  | .addNatural => .addNatural | .addWrongKind => .addWrongKind | .callOrdinary => .callOrdinary | .caseForm => .caseForm
  | .compareDifferentWidth => .compareDifferentWidth | .compareSameWidth => .compareSameWidth | .compareWrongKind => .compareWrongKind
  | .getInside => .getInside | .getOutside => .getOutside | .getWrongKind => .getWrongKind
  | .lengthTuple => .lengthTuple | .lengthWrongKind => .lengthWrongKind | .literalRead => .literalRead | .localRead => .localRead
  | .subNatural => .subNatural | .subWrongKind => .subWrongKind | .topEntry => .topEntry | .tupleForm => .tupleForm
def Quote.on4 (q : Quote) : LoomE4.Quote := ⟨q.row.on4, q.work, q.cons, q.lo, q.hi, q.operands.map lift⟩
def Event.on4 (e : Event) : LoomE4.Event := ⟨e.site.on4, e.visit, e.row.on4, e.work, e.cons⟩
def Axis.on4 : Axis → LoomE4.Axis
  | .work => .work | .construction => .construction
def After.on4 : After → LoomE4.After
  | .beforeQuote => .beforeQuote | .hold => .hold | .commit => .commit
def Interrupt.on4 (i : Interrupt) : LoomE4.Interrupt := ⟨i.site.on4, i.visit, i.after.on4, i.cause⟩
def Refusal.on4 (r : Refusal) : LoomE4.Refusal :=
  ⟨r.site.on4, r.visit, r.rows.map Row.on4, r.axis.on4, r.work, r.lo, r.hi, r.before.on4, r.operands.map lift⟩
def End.on4 : End → LoomE4.End
  | .returned v => .returned (lift v)
  | .failed f vs => .failed f (vs.map lift)
  | .cut r => .cut r.on4
  | .interrupted i p => .interrupted i.on4 p.on4
  | .malformed => .malformed
def Outcome.on4 (o : Outcome) : LoomE4.Outcome := ⟨o.result.on4, o.bal.on4, o.trace.map Event.on4⟩

def Op.on4 : Op → LoomE4.Op
  | .call f => .call f | .tup => .tup | .cas c j => .cas (choice c) j | .prim op => .prim op.on4 | .len => .len | .get => .get
def Control.on4 : Control → LoomE4.Control
  | .enter v => .enter (lift v)
  | .eval env e => .eval (env.map lift) e.on4
  | .obtain env s op vs es => .obtain (env.map lift) s.on4 op.on4 (vs.map lift) (Expr.on4All es)
  | .transfer f vs => .transfer f (vs.map lift)
  | .ret v => .ret (lift v)
def Frame.on4 : Frame → LoomE4.Frame
  | .letBody env b => .letBody (env.map lift) b.on4
  | .child env s op vs es => .child (env.map lift) s.on4 op.on4 (vs.map lift) (Expr.on4All es)
  | .arms env c as d => .arms (env.map lift) (choice c) (Expr.on4Arms as) (Expr.on4Else d)
def Plan.on4 : Plan → LoomE4.Plan
  | .move c k => .move c.on4 (k.map Frame.on4)
  | .pay s q c k => .pay s.on4 q.on4 c.on4 (k.map Frame.on4)
  | .halt e => .halt e.on4
def Config.on4 (c : Config) : LoomE4.Config := ⟨c.control.on4, c.stack.map Frame.on4, c.bal.on4, c.trace.map Event.on4⟩
def Next.on4 : Next → LoomE4.Next
  | .go c => .go c.on4
  | .stop o => .stop o.on4

/-! ## Prices, matching and case analysis -/

theorem choice_eq {c d : Choice} : choice c = choice d ↔ c = d := by cases c; cases d; simp [choice]
theorem site_eq {s t : Site} : s.on4 = t.on4 ↔ s = t := by cases s; cases t; simp [Site.on4]
theorem h_on4 (v : Value) : (lift v).h = v.h := by cases v <;> rfl

theorem primEvent_on4 (op : PrimOp) (v w : Value) :
    LoomE4.primEvent op.on4 (lift v) (lift w) = ((primEvent op v w).1.on4, lift (primEvent op v w).2) := by
  cases op <;> cases v <;> cases w <;> try rfl
  rename_i x y
  simp only [PrimOp.on4, lift_nat, LoomE4.primEvent, primEvent, LoomE4.compareQuote, compareQuote]
  refine Prod.ext ?_ rfl
  show (if bits x = bits y then _ else _) = Quote.on4 (if bits x = bits y then _ else _)
  split <;> rfl

theorem lengthEvent_on4 (v : Value) : LoomE4.lengthEvent (lift v) = ((lengthEvent v).1.on4, lift (lengthEvent v).2) := by
  cases v with
  | tuple vs => simp only [lift_tuple, LoomE4.lengthEvent, lengthEvent, List.length_map]; rfl
  | _ => rfl

theorem getEvent_on4 (v w : Value) : LoomE4.getEvent (lift v) (lift w) = ((getEvent v w).1.on4, lift (getEvent v w).2) := by
  cases v with
  | tuple vs => cases w with
    | nat i =>
      simp only [lift_tuple, lift_nat, LoomE4.getEvent, getEvent, List.getElem?_map]
      cases vs[i]? <;> rfl
    | _ => simp only [lift_tuple]; rfl
  | _ => cases w <;> rfl

theorem tupleQuote_on4 (vs : List Value) : LoomE4.tupleQuote (vs.map lift) = (tupleQuote vs).on4 := by
  simp only [LoomE4.tupleQuote, tupleQuote, List.map_map, List.length_map, show LoomE4.Value.h ∘ lift = Value.h from funext h_on4]; rfl

theorem priced_on4 (op : Op) (vs : List Value) : op.on4.priced (vs.map lift) = (op.priced vs).map fun r => (r.1.on4, r.2.on4) := by
  cases op with
  | call f => rfl
  | tup => simp [Op.on4, LoomE4.Op.priced, Op.priced, tupleQuote_on4, Control.on4, lift_tuple]
  | cas c j => match vs with
    | [] | _ :: _ :: _ => rfl
    | [v] => simp [Op.on4, LoomE4.Op.priced, Op.priced, LoomE4.caseQuote, caseQuote, h_on4, Control.on4, lift]; rfl
  | prim op => match vs with
    | [] | [_] | _ :: _ :: _ :: _ => rfl
    | [v, w] => simp [Op.on4, LoomE4.Op.priced, Op.priced, primEvent_on4, Control.on4]
  | len => match vs with
    | [] | _ :: _ :: _ => rfl
    | [v] => simp [Op.on4, LoomE4.Op.priced, Op.priced, lengthEvent_on4, Control.on4]
  | get => match vs with
    | [] | [_] | _ :: _ :: _ :: _ => rfl
    | [v, w] => simp [Op.on4, LoomE4.Op.priced, Op.priced, getEvent_on4, Control.on4]

theorem event_on4 (op : Op) (vs : List Value) : op.on4.event (vs.map lift) = (op.event vs).map fun r => (r.1.on4, r.2.on4) := by
  rw [LoomE4.Op.event, Op.event, priced_on4]; cases op.priced vs <;> rfl

theorem fit_on4 (p : Pattern) (v : Value) : p.on4.fit (lift v) = (p.fit v).map (List.map lift) := by
  induction p generalizing v with
  | var => rfl
  | con0 c j =>
    cases v with
    | case c' j' w =>
      cases w with
      | tuple vs =>
        cases vs with
        | nil =>
          simp only [Pattern.on4, lift, liftList, LoomE4.Pattern.fit, Pattern.fit, choice_eq]
          split <;> rfl
        | cons _ _ => rfl
      | _ => rfl
    | _ => rfl
  | con1 c j p ih =>
    cases v with
    | case c' j' w => simp only [Pattern.on4, lift, LoomE4.Pattern.fit, Pattern.fit, choice_eq]; split <;> simp [ih]
    | _ => rfl

theorem fitHead_on4 (ps : List Pattern) (vs : List Value) :
    LoomE4.fitHead (ps.map Pattern.on4) (vs.map lift) = (fitHead ps vs).map (List.map lift) := by
  induction ps generalizing vs with
  | nil => cases vs <;> rfl
  | cons p ps ih =>
    cases vs with
    | nil => rfl
    | cons v vs =>
      simp only [List.map_cons, LoomE4.fitHead, fitHead, fit_on4, ih]
      cases p.fit v <;> cases fitHead ps vs <;> simp

theorem firstMatch_on4 (rs : List Rule) (vs : List Value) :
    LoomE4.firstMatch (rs.map Rule.on4) (vs.map lift) = (firstMatch rs vs).map fun r => (r.1.map lift, r.2.on4) := by
  induction rs with
  | nil => rfl
  | cons r rs ih =>
    simp only [List.map_cons, LoomE4.firstMatch, firstMatch, Rule.on4, fitHead_on4]
    cases fitHead r.patterns vs with
    | none => exact ih
    | some _ => rfl

theorem findArm_on4 (j : Nat) (as : List (Nat × Expr)) : LoomE4.findArm j (Expr.on4Arms as) = (findArm j as).map Expr.on4 := by
  induction as with
  | nil => rfl
  | cons a as ih => simp only [Expr.on4Arms, LoomE4.findArm, findArm]; split; rfl; exact ih

theorem analyse_on4 (env : List Value) (c : Choice) (as : List (Nat × Expr)) (d : Option Expr) (v : Value) :
    LoomE4.analyse (env.map lift) (choice c) (Expr.on4Arms as) (Expr.on4Else d) (lift v) = (analyse env c as d v).map Control.on4 := by
  cases v with
  | case c' j w =>
    simp only [lift, LoomE4.analyse, analyse, findArm_on4, choice_eq]
    split
    · cases findArm j as <;> cases d <;> rfl
    · rfl
  | _ => rfl

/-! ## Steps and runs -/

theorem plan_on4 (P : Program) (c : Control) (k : List Frame) : LoomE4.plan P.on4 c.on4 (k.map Frame.on4) = (plan P c k).on4 := by
  cases c with
  | enter v =>
    simp only [Control.on4, LoomE4.plan, plan, LoomE4.Program.entrySite, Program.entrySite, Program.on4, List.getElem?_map]
    cases P.defs[P.entry]? <;> rfl
  | eval env e =>
    cases e with
    | loc s i => simp only [Control.on4, Expr.on4, LoomE4.plan, plan, List.getElem?_map]; cases env[i]? <;> rfl
    | _ => rfl
  | obtain env s op vs es =>
    cases es with
    | nil => simp only [Control.on4, Expr.on4All, LoomE4.plan, plan, event_on4]; cases op.event vs <;> rfl
    | cons e es => rfl
  | transfer f vs =>
    simp only [Control.on4, LoomE4.plan, plan, Program.on4, List.getElem?_map]
    cases P.defs[f]? with
    | none => rfl
    | some d =>
      simp only [Option.map_some, Def.on4]
      cases d.body with
      | plain e => rfl
      | ruled rs => simp only [Body.on4, firstMatch_on4]; cases firstMatch rs vs <;> rfl
  | ret v =>
    cases k with
    | nil => rfl
    | cons f k =>
      cases f with
      | arms env c as d => simp only [Control.on4, List.map_cons, Frame.on4, LoomE4.plan, plan, analyse_on4]; cases analyse env c as d v <;> rfl
      | child env s op vs es => simp only [Control.on4, List.map_cons, Frame.on4, LoomE4.plan, plan, Plan.on4, List.map_append, List.map_nil]
      | letBody env b => rfl

theorem visitOf_on4 (s : Site) (t : List Event) : LoomE4.visitOf s.on4 (t.map Event.on4) = visitOf s t := by
  simp only [LoomE4.visitOf, visitOf, List.countP_map]
  congr 2; funext e; simp [Event.on4, site_eq]

theorem hits_on4 (σ : Schedule) (s : Site) (n : Nat) (a : After) : LoomE4.Schedule.hits (σ.map Interrupt.on4) s.on4 n a.on4 = σ.hits s n a := by
  cases σ with
  | none => rfl
  | some i =>
    have h : i.after.on4 = a.on4 ↔ i.after = a := by cases i.after <;> cases a <;> simp [After.on4]
    simp [LoomE4.Schedule.hits, Schedule.hits, Interrupt.on4, site_eq, h]

theorem pay_on4 (σ : Schedule) (s : Site) (q : Quote) (c : Control) (k : List Frame) (b : Pair) (t : List Event) :
    LoomE4.pay (σ.map Interrupt.on4) s.on4 q.on4 c.on4 (k.map Frame.on4) b.on4 (t.map Event.on4) = (pay σ s q c k b t).on4 := by
  have h₁ := hits_on4 σ s (visitOf s t) .beforeQuote
  have h₂ := hits_on4 σ s (visitOf s t) .hold
  have h₃ := hits_on4 σ s (visitOf s t) .commit
  simp only [After.on4] at h₁ h₂ h₃
  have hr : q.row.on4.ifRefused = q.row.ifRefused.map Row.on4 := by cases q.row <;> rfl
  simp only [LoomE4.pay, pay, visitOf_on4, h₁, h₂, h₃, Quote.on4, Pair.on4, hr]
  cases σ <;> simp only [Option.map] <;> (repeat' split) <;> rfl

/-- One step of edition 4 does with a state of edition 3 what edition 3 does. -/
theorem step_on4 (P : Program) (σ : Schedule) (c : Config) : LoomE4.step P.on4 (σ.map Interrupt.on4) c.on4 = (step P σ c).on4 := by
  simp only [LoomE4.step, step, Config.on4, plan_on4]
  cases plan P c.control c.stack with
  | move c' k => rfl
  | pay s q c' k => exact pay_on4 ..
  | halt e => rfl

/-- **The run of a program of edition 3 on edition 4 is its run on edition 3**: the same end, the same balances, the same events in the same
order at the same prices, with any allowance and under any schedule. -/
theorem same_runs {P : Program} {σ : Schedule} {x : Value} {k : Pair} {o : Outcome} (h : Runs P σ x k o) :
    LoomE4.Runs P.on4 (σ.map Interrupt.on4) (lift x) k.on4 o.on4 := by
  obtain ⟨c, hr, hs⟩ := h
  suffices H : ∀ c₀ c, Reach P σ c₀ c → LoomE4.Reach P.on4 (σ.map Interrupt.on4) c₀.on4 c.on4 from
    ⟨c.on4, H _ _ hr, by rw [step_on4, hs]; rfl⟩
  intro c₀ c h
  induction h with
  | refl c => exact .refl _
  | step h _ ih => exact .step (by rw [step_on4, h]; rfl) ih

theorem total_on4 (t : List Event) : LoomE4.total (t.map Event.on4) = (total t).on4 := by
  induction t with
  | nil => rfl
  | cons e t ih => simp only [List.map_cons, LoomE4.total, ih]; rfl

/-- **What a program does on an input, with every allowance, it does on edition 4 at the same price.** -/
theorem Behaves.carry {P : Program} {x : Value} {e : End} {p : Pair} (h : Behaves P none x e p) :
    LoomE4.Behaves P.on4 none (lift x) e.on4 p.on4 := fun k => by
  obtain ⟨o, ho, _, h₁, h₂⟩ := h ⟨k.W, k.C⟩
  have hr := same_runs ho
  refine ⟨o.on4, hr, fun o' h' => ?_, fun hk => ?_, fun hk => ?_⟩
  · obtain ⟨_, _, hu⟩ := LoomE4.run_exactly_one P.on4 none (lift x) k
    rw [hu _ h', ← hu _ hr]
  · obtain ⟨he, ht, hb⟩ := h₁ hk
    exact ⟨congrArg End.on4 he, by rw [← ht]; exact total_on4 _, congrArg Pair.on4 hb⟩
  · obtain ⟨r, hr, ha⟩ := h₂ hk
    refine ⟨r.on4, congrArg End.on4 hr, ha.imp ?_ ?_⟩ <;> rintro ⟨h, hs⟩ <;> exact ⟨by simp [Refusal.on4, h, Axis.on4], hs⟩

/-- The same for a program that returns, on every input of edition 4. -/
theorem Returns.carry {P : Program} {f : Value → Value} {p : Value → Pair} (h : ∀ x, Returns P x (f x) (p x)) (y : LoomE4.Value) :
    LoomE4.Returns P.on4 y (lift (f (lower y))) (p (lower y)).on4 := by
  have := Behaves.carry (h (lower y))
  rwa [lift_lower] at this

/-- Back: what a run on edition 4 returned, with any allowance and under any schedule, a run on edition 3 returns. So whatever is proved there
of a returned value, as that a yes is right, holds here. -/
theorem returned_back {P : Program} {σ : LoomE4.Schedule} {y w : LoomE4.Value} {k : LoomE4.Pair} {o : LoomE4.Outcome}
    (h : LoomE4.Runs P.on4 σ y k o) (hr : o.result = .returned w) :
    ∃ k₀ o₀, Runs P none (lower y) k₀ o₀ ∧ o₀.result = .returned (lower w) := by
  rcases LoomE4.runs_without_schedule h with ⟨_, _, hi⟩ | h
  · rw [hr] at hi; cases hi
  obtain ⟨o₀, ho, _⟩ := run_exactly_one P none (lower y) ⟨k.W, k.C⟩
  have h' := same_runs ho
  rw [lift_lower] at h'
  obtain ⟨_, _, hu⟩ := LoomE4.run_exactly_one P.on4 none y k
  have e : o₀.on4 = o := (hu _ h').trans (hu _ h).symm
  refine ⟨_, o₀, ho, ?_⟩
  rw [← e] at hr
  revert hr; simp only [Outcome.on4]; cases o₀.result <;> simp only [End.on4, LoomE4.End.returned.injEq, reduceCtorEq, false_implies]
  rintro rfl; rw [lower_lift]

end LoomE3
