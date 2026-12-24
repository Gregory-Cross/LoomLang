import LoomE4.Edition3.Text
import LoomE4.Admission
/-
A program of edition 3 behaves in the larger language exactly as before.

`Text.lean` has the definitions of edition 3 as they were. `up` takes each thing of that text to the thing of today's text with the
same name; it changes no number, name, place or value. `same_runs` is the theorem; `up_onto` says which programs it reaches.
-/
namespace LoomE4.Edition3

/-! ## From the old text to today's -/

def PrimOp.up : PrimOp → LoomE4.PrimOp
  | .add => .add
  | .sub => .sub
  | .compare => .compare

mutual
def Expr.up : Expr → LoomE4.Expr
  | .loc s i => .loc s i
  | .lit s v => .lit s v
  | .letIn s a b => .letIn s a.up b.up
  | .call s f es => .call s f (Expr.upAll es)
  | .tup s es => .tup s (Expr.upAll es)
  | .cas s c j e => .cas s c j e.up
  | .caseOf s e c as d => .caseOf s e.up c (Expr.upArms as) (Expr.upElse d)
  | .prim s op l r => .prim s op.up l.up r.up
  | .len s t => .len s t.up
  | .get s t i => .get s t.up i.up
def Expr.upAll : List Expr → List LoomE4.Expr
  | [] => []
  | e :: es => e.up :: Expr.upAll es
def Expr.upArms : List (Nat × Expr) → List (Nat × LoomE4.Expr)
  | [] => []
  | (j, e) :: as => (j, e.up) :: Expr.upArms as
def Expr.upElse : Option Expr → Option LoomE4.Expr
  | none => none
  | some e => some e.up
end

def Rule.up (r : Rule) : LoomE4.Rule := ⟨r.patterns, r.body.up⟩
def Body.up : Body → LoomE4.Body
  | .plain e => .plain e.up
  | .ruled rs => .ruled (rs.map Rule.up)
def Def.up (d : Def) : LoomE4.Def := ⟨d.name, d.arity, d.body.up⟩
def Program.up (P : Program) : LoomE4.Program := ⟨P.declared, P.defs.map Def.up, P.entry⟩

def Row.up : Row → LoomE4.Row
  | .addNatural => .addNatural | .addWrongKind => .addWrongKind | .callOrdinary => .callOrdinary | .caseForm => .caseForm
  | .compareDifferentWidth => .compareDifferentWidth | .compareSameWidth => .compareSameWidth
  | .compareWrongKind => .compareWrongKind | .getInside => .getInside | .getOutside => .getOutside
  | .getWrongKind => .getWrongKind | .lengthTuple => .lengthTuple | .lengthWrongKind => .lengthWrongKind
  | .literalRead => .literalRead | .localRead => .localRead | .subNatural => .subNatural | .subWrongKind => .subWrongKind
  | .topEntry => .topEntry | .tupleForm => .tupleForm

def Quote.up (q : Quote) : LoomE4.Quote := ⟨q.row.up, q.work, q.cons, q.lo, q.hi, q.operands⟩
def Event.up (e : Event) : LoomE4.Event := ⟨e.site, e.visit, e.row.up, e.work, e.cons⟩
def Refusal.up (r : Refusal) : LoomE4.Refusal :=
  ⟨r.site, r.visit, r.rows.map Row.up, r.axis, r.work, r.lo, r.hi, r.before, r.operands⟩
def End.up : End → LoomE4.End
  | .returned v => .returned v
  | .failed f vs => .failed f vs
  | .cut r => .cut r.up
  | .interrupted i p => .interrupted i p
  | .malformed => .malformed
def Outcome.up (o : Outcome) : LoomE4.Outcome := ⟨o.result.up, o.bal, o.trace.map Event.up⟩

def Op.up : Op → LoomE4.Op
  | .call f => .call f
  | .tup => .tup
  | .cas c j => .cas c j
  | .prim op => .prim op.up
  | .len => .len
  | .get => .get
def Control.up : Control → LoomE4.Control
  | .enter v => .enter v
  | .eval env e => .eval env e.up
  | .obtain env s op vs es => .obtain env s op.up vs (Expr.upAll es)
  | .transfer f vs => .transfer f vs
  | .ret v => .ret v
def Frame.up : Frame → LoomE4.Frame
  | .letBody env b => .letBody env b.up
  | .child env s op vs es => .child env s op.up vs (Expr.upAll es)
  | .arms env c as d => .arms env c (Expr.upArms as) (Expr.upElse d)
def Plan.up : Plan → LoomE4.Plan
  | .move c k => .move c.up (k.map Frame.up)
  | .pay s q c k => .pay s q.up c.up (k.map Frame.up)
  | .halt e => .halt e.up
def Config.up (c : Config) : LoomE4.Config := ⟨c.control.up, c.stack.map Frame.up, c.bal, c.trace.map Event.up⟩
def Next.up : Next → LoomE4.Next
  | .go c => .go c.up
  | .stop o => .stop o.up

/-! ## Prices, matching and case analysis -/

theorem primEvent_up (op : PrimOp) (v w : Value) :
    LoomE4.primEvent op.up v w = ((primEvent op v w).1.up, (primEvent op v w).2) := by
  cases op <;> cases v <;> cases w <;> try rfl
  simp only [PrimOp.up, LoomE4.primEvent, primEvent, LoomE4.compareQuote, compareQuote]
  split <;> rfl

theorem lengthEvent_up (v : Value) : LoomE4.lengthEvent v = ((lengthEvent v).1.up, (lengthEvent v).2) := by
  cases v <;> rfl

theorem getEvent_up (v w : Value) : LoomE4.getEvent v w = ((getEvent v w).1.up, (getEvent v w).2) := by
  cases v <;> cases w <;> try rfl
  rename_i vs i
  simp only [LoomE4.getEvent, getEvent]
  cases vs[i]? <;> rfl

theorem event_up (op : Op) (vs : List Value) : op.up.event vs = (op.event vs).map fun r => (r.1.up, r.2.up) := by
  unfold LoomE4.Op.event Op.event
  suffices h : op.up.priced vs = (op.priced vs).map fun r => (r.1.up, r.2.up) by
    rw [h]; cases op.priced vs <;> rfl
  cases op with
  | call f => rfl
  | tup => rfl
  | cas c j => match vs with
    | [] | [_] | _ :: _ :: _ => rfl
  | prim op => match vs with
    | [] | [_] | _ :: _ :: _ :: _ => rfl
    | [v, w] => simp [Op.up, LoomE4.Op.priced, Op.priced, primEvent_up, Control.up]
  | len => match vs with
    | [] | _ :: _ :: _ => rfl
    | [v] => simp [Op.up, LoomE4.Op.priced, Op.priced, lengthEvent_up, Control.up]
  | get => match vs with
    | [] | [_] | _ :: _ :: _ :: _ => rfl
    | [v, w] => simp [Op.up, LoomE4.Op.priced, Op.priced, getEvent_up, Control.up]

theorem firstMatch_up (rs : List Rule) (vs : List Value) :
    LoomE4.firstMatch (rs.map Rule.up) vs = (firstMatch rs vs).map fun r => (r.1, r.2.up) := by
  induction rs with
  | nil => rfl
  | cons r rs ih =>
    simp only [List.map_cons, LoomE4.firstMatch, firstMatch, Rule.up]
    cases fitHead r.patterns vs with
    | none => exact ih
    | some _ => rfl

theorem findArm_up (j : Nat) (as : List (Nat × Expr)) :
    LoomE4.findArm j (Expr.upArms as) = (findArm j as).map Expr.up := by
  induction as with
  | nil => rfl
  | cons a as ih =>
    obtain ⟨i, e⟩ := a
    simp only [Expr.upArms, LoomE4.findArm, findArm]
    split
    · rfl
    · exact ih

theorem analyse_up (env : List Value) (c : Choice) (as : List (Nat × Expr)) (d : Option Expr) (v : Value) :
    LoomE4.analyse env c (Expr.upArms as) (Expr.upElse d) v = (analyse env c as d v).map Control.up := by
  cases v with
  | nat _ | tuple _ => rfl
  | case c' j w =>
    simp only [LoomE4.analyse, analyse, findArm_up]
    split
    · cases findArm j as <;> cases d <;> rfl
    · rfl

/-! ## Steps and runs -/

theorem entrySite_up (P : Program) : P.up.entrySite = P.entrySite := by
  simp only [LoomE4.Program.entrySite, Program.entrySite, Program.up, List.getElem?_map]
  cases P.defs[P.entry]? <;> rfl

theorem plan_up (P : Program) (c : Control) (k : List Frame) :
    LoomE4.plan P.up c.up (k.map Frame.up) = (plan P c k).up := by
  cases c with
  | enter v => simp only [Control.up, LoomE4.plan, plan, entrySite_up]; rfl
  | eval env e =>
    cases e with
    | loc s i => simp only [Control.up, Expr.up, LoomE4.plan, plan]; cases env[i]? <;> rfl
    | _ => rfl
  | obtain env s op vs es =>
    cases es with
    | nil =>
      simp only [Control.up, Expr.upAll, LoomE4.plan, plan, event_up]
      cases op.event vs <;> rfl
    | cons e es => rfl
  | transfer f vs =>
    simp only [Control.up, LoomE4.plan, plan, Program.up, List.getElem?_map]
    cases P.defs[f]? with
    | none => rfl
    | some d =>
      simp only [Option.map_some, Def.up]
      cases d.body with
      | plain e => rfl
      | ruled rs => simp only [Body.up, firstMatch_up]; cases firstMatch rs vs <;> rfl
  | ret v =>
    cases k with
    | nil => rfl
    | cons f k =>
      cases f with
      | arms env c as d =>
        simp only [Control.up, List.map_cons, Frame.up, LoomE4.plan, plan, analyse_up]
        cases analyse env c as d v <;> rfl
      | _ => rfl

theorem visitOf_up (s : Site) (t : List Event) : LoomE4.visitOf s (t.map Event.up) = visitOf s t := by
  simp only [LoomE4.visitOf, visitOf, List.countP_map]; rfl

theorem ifRefused_up (r : Row) : r.up.ifRefused = r.ifRefused.map Row.up := by cases r <;> rfl

theorem pay_up (σ : Schedule) (s : Site) (q : Quote) (c : Control) (k : List Frame) (b : Pair) (t : List Event) :
    LoomE4.pay σ s q.up c.up (k.map Frame.up) b (t.map Event.up) = (pay σ s q c k b t).up := by
  simp only [LoomE4.pay, pay, visitOf_up, Quote.up, ifRefused_up]
  cases σ <;> dsimp only <;> (repeat' split) <;> rfl

/-- One step: what the larger language does with a state of edition 3 is what edition 3 does. -/
theorem step_up (P : Program) (σ : Schedule) (c : Config) : LoomE4.step P.up σ c.up = (step P σ c).up := by
  simp only [LoomE4.step, step, Config.up, plan_up]
  cases plan P c.control c.stack with
  | move c' k => rfl
  | pay s q c' k => exact pay_up ..
  | halt e => rfl

theorem ends_up {P : Program} {σ : Schedule} {c : Config} {o : Outcome} (h : Ends P σ c o) :
    LoomE4.Ends P.up σ c.up o.up := by
  obtain ⟨c', hr, hs⟩ := h
  induction hr with
  | refl c => exact ⟨c.up, .refl _, by rw [step_up, hs]; rfl⟩
  | step h _ ih =>
    obtain ⟨d, hd, hs'⟩ := ih hs
    exact ⟨d, .step (by rw [step_up, h]; rfl) hd, hs'⟩

theorem ends_down {P : Program} {σ : Schedule} {c : LoomE4.Config} {o : LoomE4.Outcome} (h : LoomE4.Ends P.up σ c o) :
    ∀ c₀ : Config, c₀.up = c → ∃ o₀, Ends P σ c₀ o₀ ∧ o₀.up = o := by
  obtain ⟨c', hr, hs⟩ := h
  induction hr with
  | refl c =>
    rintro c₀ rfl
    rw [step_up] at hs
    cases h₀ : step P σ c₀ with
    | go d => rw [h₀] at hs; cases hs
    | stop o₀ => rw [h₀] at hs; cases hs; exact ⟨o₀, ⟨c₀, .refl _, h₀⟩, rfl⟩
  | step h _ ih =>
    rintro c₀ rfl
    rw [step_up] at h
    cases h₀ : step P σ c₀ with
    | stop o₀ => rw [h₀] at h; cases h
    | go d =>
      rw [h₀] at h; cases h
      obtain ⟨o₀, ⟨d', hr, hs⟩, ho⟩ := ih hs d rfl
      exact ⟨o₀, ⟨d', .step h₀ hr, hs⟩, ho⟩

/-- THEOREM (nothing old has changed). Take a program of edition 3, any schedule, input and allowance. The runs that the larger
language gives it are the runs that edition 3 gave it: the same end, with the same value, report or refusal, the same balances
left, and the same events in the same order with the same places, visits, rows and prices. -/
theorem same_runs (P : Program) (σ : Schedule) (x : Value) (k : Pair) (o : LoomE4.Outcome) :
    LoomE4.Runs P.up σ x k o ↔ ∃ o₀, Runs P σ x k o₀ ∧ o₀.up = o :=
  ⟨fun h => ends_down h _ rfl, fun ⟨_, h, e⟩ => e ▸ ends_up h⟩

/-! ## `up` forgets nothing

`same_runs` compares by way of `up`. If `up` took two rows, two refusals or two programs to one, a difference could hide there. It
doesn't: each of its maps is one to one. -/

/-- Each row and each operation goes to the one that stands at the same place in today's list, so the later ones stand after the old. -/
theorem Row.up_place (r : Row) : r.up.ctorIdx = r.ctorIdx := by cases r <;> rfl
theorem PrimOp.up_place (op : PrimOp) : op.up.ctorIdx = op.ctorIdx := by cases op <;> rfl

theorem Row.up_inj : ∀ {r s : Row}, r.up = s.up → r = s := by intro r s; cases r <;> cases s <;> first | (intro; rfl) | (intro h; cases h)
theorem PrimOp.up_inj : ∀ {r s : PrimOp}, r.up = s.up → r = s := by intro r s; cases r <;> cases s <;> first | (intro; rfl) | (intro h; cases h)

/-- A map of lists is one to one if the map of members is. -/
theorem map_inj {A B : Type} {f : A → B} (hf : ∀ {a b}, f a = f b → a = b) : ∀ {as bs : List A}, as.map f = bs.map f → as = bs
  | [], [], _ => rfl
  | [], _ :: _, h | _ :: _, [], h => by cases h
  | a :: as, b :: bs, h => by
    simp only [List.map_cons, List.cons.injEq] at h
    rw [hf h.1, map_inj hf h.2]

theorem Event.up_inj {e f : Event} (h : e.up = f.up) : e = f := by
  obtain ⟨s, v, r, w, c⟩ := e; obtain ⟨s', v', r', w', c'⟩ := f
  simp only [Event.up, LoomE4.Event.mk.injEq] at h
  obtain ⟨rfl, rfl, hr, rfl, rfl⟩ := h; rw [Row.up_inj hr]

theorem Refusal.up_inj {r s : Refusal} (h : r.up = s.up) : r = s := by
  obtain ⟨a, b, rs, d, e, f, g, i, j⟩ := r; obtain ⟨a', b', rs', d', e', f', g', i', j'⟩ := s
  simp only [Refusal.up, LoomE4.Refusal.mk.injEq] at h
  obtain ⟨rfl, rfl, hr, rfl, rfl, rfl, rfl, rfl, rfl⟩ := h; rw [map_inj Row.up_inj hr]

theorem End.up_inj {e f : End} (h : e.up = f.up) : e = f := by
  cases e <;> cases f <;> simp only [End.up, LoomE4.End.returned.injEq, LoomE4.End.failed.injEq, LoomE4.End.cut.injEq,
    LoomE4.End.interrupted.injEq, reduceCtorEq] at h
  · rw [h]
  · rw [h.1, h.2]
  · rw [Refusal.up_inj h]
  · rw [h.1, h.2]
  · rfl

theorem Outcome.up_inj {o p : Outcome} (h : o.up = p.up) : o = p := by
  obtain ⟨e, b, t⟩ := o; obtain ⟨e', b', t'⟩ := p
  simp only [Outcome.up, LoomE4.Outcome.mk.injEq] at h
  obtain ⟨he, rfl, ht⟩ := h; rw [End.up_inj he, map_inj Event.up_inj ht]

mutual
theorem Expr.up_inj : (e f : Expr) → e.up = f.up → e = f
  | .loc .., f, h => by cases f <;> cases h; rfl
  | .lit .., f, h => by cases f <;> cases h; rfl
  | .letIn s a b, f, h => by
    cases f <;> simp only [Expr.up, LoomE4.Expr.letIn.injEq, reduceCtorEq] at h
    obtain ⟨rfl, ha, hb⟩ := h; rw [Expr.up_inj a _ ha, Expr.up_inj b _ hb]
  | .call s g es, f, h => by
    cases f <;> simp only [Expr.up, LoomE4.Expr.call.injEq, reduceCtorEq] at h
    obtain ⟨rfl, rfl, he⟩ := h; rw [Expr.upAll_inj es _ he]
  | .tup s es, f, h => by
    cases f <;> simp only [Expr.up, LoomE4.Expr.tup.injEq, reduceCtorEq] at h
    obtain ⟨rfl, he⟩ := h; rw [Expr.upAll_inj es _ he]
  | .cas s c j e, f, h => by
    cases f <;> simp only [Expr.up, LoomE4.Expr.cas.injEq, reduceCtorEq] at h
    obtain ⟨rfl, rfl, rfl, he⟩ := h; rw [Expr.up_inj e _ he]
  | .caseOf s e c as d, f, h => by
    cases f <;> simp only [Expr.up, LoomE4.Expr.caseOf.injEq, reduceCtorEq] at h
    obtain ⟨rfl, he, rfl, ha, hd⟩ := h; rw [Expr.up_inj e _ he, Expr.upArms_inj as _ ha, Expr.upElse_inj d _ hd]
  | .prim s op l r, f, h => by
    cases f <;> simp only [Expr.up, LoomE4.Expr.prim.injEq, reduceCtorEq] at h
    obtain ⟨rfl, ho, hl, hr⟩ := h; rw [PrimOp.up_inj ho, Expr.up_inj l _ hl, Expr.up_inj r _ hr]
  | .len s e, f, h => by
    cases f <;> simp only [Expr.up, LoomE4.Expr.len.injEq, reduceCtorEq] at h
    obtain ⟨rfl, he⟩ := h; rw [Expr.up_inj e _ he]
  | .get s t i, f, h => by
    cases f <;> simp only [Expr.up, LoomE4.Expr.get.injEq, reduceCtorEq] at h
    obtain ⟨rfl, ht, hi⟩ := h; rw [Expr.up_inj t _ ht, Expr.up_inj i _ hi]
theorem Expr.upAll_inj : (es fs : List Expr) → Expr.upAll es = Expr.upAll fs → es = fs
  | [], [], _ => rfl
  | [], _ :: _, h | _ :: _, [], h => by simp only [Expr.upAll, reduceCtorEq] at h
  | e :: es, f :: fs, h => by
    simp only [Expr.upAll, List.cons.injEq] at h; rw [Expr.up_inj e f h.1, Expr.upAll_inj es fs h.2]
theorem Expr.upArms_inj : (as bs : List (Nat × Expr)) → Expr.upArms as = Expr.upArms bs → as = bs
  | [], [], _ => rfl
  | [], _ :: _, h | _ :: _, [], h => by simp only [Expr.upArms, reduceCtorEq] at h
  | (i, e) :: as, (j, f) :: bs, h => by
    simp only [Expr.upArms, List.cons.injEq, Prod.mk.injEq] at h; rw [h.1.1, Expr.up_inj e f h.1.2, Expr.upArms_inj as bs h.2]
theorem Expr.upElse_inj : (d f : Option Expr) → Expr.upElse d = Expr.upElse f → d = f
  | none, none, _ => rfl
  | none, some _, h | some _, none, h => by simp only [Expr.upElse, reduceCtorEq] at h
  | some e, some f, h => by simp only [Expr.upElse, Option.some.injEq] at h; rw [Expr.up_inj e f h]
end

theorem Rule.up_inj {r s : Rule} (h : r.up = s.up) : r = s := by
  obtain ⟨ps, e⟩ := r; obtain ⟨qs, f⟩ := s
  simp only [Rule.up, LoomE4.Rule.mk.injEq] at h
  rw [h.1, Expr.up_inj e f h.2]

theorem Def.up_inj {d e : Def} (h : d.up = e.up) : d = e := by
  obtain ⟨n, a, b⟩ := d; obtain ⟨m, c, b'⟩ := e
  simp only [Def.up, LoomE4.Def.mk.injEq] at h
  obtain ⟨rfl, rfl, h⟩ := h
  cases b <;> cases b' <;> simp only [Body.up, LoomE4.Body.plain.injEq, LoomE4.Body.ruled.injEq, reduceCtorEq] at h
  · rw [Expr.up_inj _ _ h]
  · rw [map_inj Rule.up_inj h]

theorem Program.up_inj {P Q : Program} (h : P.up = Q.up) : P = Q := by
  obtain ⟨c, d, i⟩ := P; obtain ⟨c', d', i'⟩ := Q
  simp only [Program.up, LoomE4.Program.mk.injEq] at h
  obtain ⟨rfl, hd, rfl⟩ := h; rw [map_inj Def.up_inj hd]

/-- THEOREM. `same_runs` without "there is": an outcome of edition 3 is that of the old run exactly if the same outcome, read as one of
the larger language, is that of the new run. -/
theorem same_run (P : Program) (σ : Schedule) (x : Value) (k : Pair) (o : Outcome) : LoomE4.Runs P.up σ x k o.up ↔ Runs P σ x k o :=
  ⟨fun h => by obtain ⟨p, hp, e⟩ := (same_runs P σ x k o.up).1 h; exact Outcome.up_inj e ▸ hp, ends_up⟩

/-! ## Which programs these are -/

/-- The three operations of edition 3. -/
def oldOp : LoomE4.PrimOp → Bool
  | .add | .sub | .compare => true
  | _ => false

mutual
/-- No later operation at any depth. -/
def oldExpr : LoomE4.Expr → Bool
  | .loc _ _ | .lit _ _ => true
  | .letIn _ a b => oldExpr a && oldExpr b
  | .call _ _ es | .tup _ es => oldAll es
  | .cas _ _ _ e | .len _ e => oldExpr e
  | .caseOf _ e _ as d => oldExpr e && oldArms as && oldElse d
  | .prim _ op l r => oldOp op && oldExpr l && oldExpr r
  | .get _ t i => oldExpr t && oldExpr i
def oldAll : List LoomE4.Expr → Bool
  | [] => true
  | e :: es => oldExpr e && oldAll es
def oldArms : List (Nat × LoomE4.Expr) → Bool
  | [] => true
  | (_, e) :: as => oldExpr e && oldArms as
def oldElse : Option LoomE4.Expr → Bool
  | none => true
  | some e => oldExpr e
end

/-- The program uses no operation that edition 3 doesn't have. -/
def oldProgram (P : LoomE4.Program) : Bool := P.defs.all fun d => (LoomE4.Def.bodies d).all oldExpr

mutual
theorem expr_onto : (e : LoomE4.Expr) → oldExpr e = true → ∃ e₀ : Expr, e₀.up = e
  | .loc s i, _ => ⟨.loc s i, rfl⟩
  | .lit s v, _ => ⟨.lit s v, rfl⟩
  | .letIn s a b, h => by
    simp only [oldExpr, Bool.and_eq_true] at h
    obtain ⟨a₀, rfl⟩ := expr_onto a h.1; obtain ⟨b₀, rfl⟩ := expr_onto b h.2; exact ⟨.letIn s a₀ b₀, rfl⟩
  | .call s f es, h => by obtain ⟨es₀, rfl⟩ := all_onto es (by simpa only [oldExpr] using h); exact ⟨.call s f es₀, rfl⟩
  | .tup s es, h => by obtain ⟨es₀, rfl⟩ := all_onto es (by simpa only [oldExpr] using h); exact ⟨.tup s es₀, rfl⟩
  | .cas s c j e, h => by obtain ⟨e₀, rfl⟩ := expr_onto e (by simpa only [oldExpr] using h); exact ⟨.cas s c j e₀, rfl⟩
  | .len s e, h => by obtain ⟨e₀, rfl⟩ := expr_onto e (by simpa only [oldExpr] using h); exact ⟨.len s e₀, rfl⟩
  | .caseOf s e c as d, h => by
    simp only [oldExpr, Bool.and_eq_true] at h
    obtain ⟨e₀, rfl⟩ := expr_onto e h.1.1; obtain ⟨as₀, rfl⟩ := arms_onto as h.1.2; obtain ⟨d₀, rfl⟩ := else_onto d h.2
    exact ⟨.caseOf s e₀ c as₀ d₀, rfl⟩
  | .prim s op l r, h => by
    simp only [oldExpr, Bool.and_eq_true] at h
    obtain ⟨l₀, rfl⟩ := expr_onto l h.1.2; obtain ⟨r₀, rfl⟩ := expr_onto r h.2
    cases op with
    | add => exact ⟨.prim s .add l₀ r₀, rfl⟩
    | sub => exact ⟨.prim s .sub l₀ r₀, rfl⟩
    | compare => exact ⟨.prim s .compare l₀ r₀, rfl⟩
    | _ => exact absurd h.1.1 Bool.false_ne_true
  | .get s t i, h => by
    simp only [oldExpr, Bool.and_eq_true] at h
    obtain ⟨t₀, rfl⟩ := expr_onto t h.1; obtain ⟨i₀, rfl⟩ := expr_onto i h.2; exact ⟨.get s t₀ i₀, rfl⟩
theorem all_onto : (es : List LoomE4.Expr) → oldAll es = true → ∃ es₀, Expr.upAll es₀ = es
  | [], _ => ⟨[], rfl⟩
  | e :: es, h => by
    simp only [oldAll, Bool.and_eq_true] at h
    obtain ⟨e₀, rfl⟩ := expr_onto e h.1; obtain ⟨es₀, rfl⟩ := all_onto es h.2; exact ⟨e₀ :: es₀, rfl⟩
theorem arms_onto : (as : List (Nat × LoomE4.Expr)) → oldArms as = true → ∃ as₀, Expr.upArms as₀ = as
  | [], _ => ⟨[], rfl⟩
  | (j, e) :: as, h => by
    simp only [oldArms, Bool.and_eq_true] at h
    obtain ⟨e₀, rfl⟩ := expr_onto e h.1; obtain ⟨as₀, rfl⟩ := arms_onto as h.2; exact ⟨(j, e₀) :: as₀, rfl⟩
theorem else_onto : (d : Option LoomE4.Expr) → oldElse d = true → ∃ d₀, Expr.upElse d₀ = d
  | none, _ => ⟨none, rfl⟩
  | some e, h => by obtain ⟨e₀, rfl⟩ := expr_onto e (by simpa only [oldElse] using h); exact ⟨some e₀, rfl⟩
end

/-- A list is reached if each of its members is. -/
theorem map_onto {A B : Type} {f : A → B} : (bs : List B) → (∀ b ∈ bs, ∃ a, f a = b) → ∃ as, List.map f as = bs
  | [], _ => ⟨[], rfl⟩
  | b :: bs, h => by
    obtain ⟨a, rfl⟩ := h b (List.mem_cons_self ..)
    obtain ⟨as, rfl⟩ := map_onto bs fun b hb => h b (List.mem_cons_of_mem _ hb)
    exact ⟨a :: as, rfl⟩

/-- `same_runs` leaves no program out: every program of today's text without a later operation is `up` of one of edition 3. -/
theorem up_onto (P : LoomE4.Program) (h : oldProgram P = true) : ∃ P₀ : Program, P₀.up = P := by
  obtain ⟨cs, ds, i⟩ := P
  suffices hd : ∃ ds₀, List.map Def.up ds₀ = ds by obtain ⟨ds₀, rfl⟩ := hd; exact ⟨⟨cs, ds₀, i⟩, rfl⟩
  refine map_onto ds fun ⟨n, a, b⟩ hd => ?_
  have hb := List.all_eq_true.1 (List.all_eq_true.1 h _ hd)
  cases b with
  | plain e =>
    obtain ⟨e₀, rfl⟩ := expr_onto e (hb e (by simp [LoomE4.Def.bodies]))
    exact ⟨⟨n, a, .plain e₀⟩, rfl⟩
  | ruled rs =>
    obtain ⟨rs₀, rfl⟩ := map_onto (f := Rule.up) rs fun ⟨ps, e⟩ hr => by
      obtain ⟨e₀, rfl⟩ := expr_onto e (hb e (by simp only [LoomE4.Def.bodies, List.mem_map]; exact ⟨_, hr, rfl⟩))
      exact ⟨⟨ps, e₀⟩, rfl⟩
    exact ⟨⟨n, a, .ruled rs₀⟩, rfl⟩

end LoomE4.Edition3
