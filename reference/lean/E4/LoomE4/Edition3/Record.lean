import LoomE4.Edition3.Entry
import LoomE4.Names.Compare
import LoomE4.Names.Paid
/-
The run with names, from which a record is written, does with a program of edition 3 what it did before.
-/
namespace LoomE4.Edition3
open LoomE4.Names (NValue Name Key Shape Catalogue)

def NControl.up : NControl → Names.NControl
  | .enter v => .enter v
  | .eval env e => .eval env e.up
  | .obtain env s op vs es => .obtain env s op.up vs (Expr.upAll es)
  | .transfer f vs => .transfer f vs
  | .ret v => .ret v
def NFrame.up : NFrame → Names.NFrame
  | .letBody env b => .letBody env b.up
  | .child env s op vs es => .child env s op.up vs (Expr.upAll es)
  | .arms env c as d => .arms env c (Expr.upArms as) (Expr.upElse d)
def Act.up : Act → Names.Act
  | .formed k a => .formed k a
  | .chose a => .chose a
  | .entered => .entered
def NEvent.up (e : NEvent) : Names.NEvent := ⟨e.base.up, e.operands, e.act.up⟩
def NEnd.up : NEnd → Names.NEnd
  | .returned v => .returned v
  | .failed f vs => .failed f vs
  | .cut r ops => .cut r.up ops
  | .interrupted i p => .interrupted i p
  | .malformed => .malformed
def Effect.up : Effect → Names.Effect
  | .go a c => .go a.up c.up
  | .form w => .form w
def NPlan.up : NPlan → Names.NPlan
  | .move c k => .move c.up (k.map NFrame.up)
  | .pay s q ops e k => .pay s q.up ops e.up (k.map NFrame.up)
  | .halt e => .halt e.up
def NConfig.up {S : Type} (c : NConfig S) : Names.NConfig S :=
  ⟨c.control.up, c.stack.map NFrame.up, c.bal, c.trace.map NEvent.up, c.names⟩
def NOutcome.up {S : Type} (o : NOutcome S) : Names.NOutcome S := ⟨o.result.up, o.bal, o.trace.map NEvent.up, o.names⟩
def NNext.up {S : Type} : NNext S → Names.NNext S
  | .go c => .go c.up
  | .stop o => .stop o.up

theorem primEffect_up (D : Catalogue) (op : PrimOp) (v w : NValue) :
    Names.primEffect D op.up v w = (primEffect D op v w).up := by
  cases op <;> cases v <;> cases w <;> rfl

theorem getEffect_up (D : Catalogue) (v w : NValue) : Names.getEffect D v w = (getEffect D v w).up := by
  cases v <;> cases w <;> try rfl
  rename_i a vs b i
  simp only [Names.getEffect, getEffect]
  cases vs[i]? <;> rfl

theorem effect_up (D : Catalogue) (op : Op) (vs : List NValue) : Names.effect D op.up vs = (effect D op vs).map Effect.up := by
  cases op with
  | call f => rfl
  | tup => rfl
  | cas c j => match vs with
    | [] | [_] | _ :: _ :: _ => rfl
  | prim op => match vs with
    | [] | [_] | _ :: _ :: _ :: _ => rfl
    | [v, w] => exact congrArg some (primEffect_up D op v w)
  | len => match vs with
    | [] | _ :: _ :: _ => rfl
    | [v] => cases v <;> rfl
  | get => match vs with
    | [] | [_] | _ :: _ :: _ :: _ => rfl
    | [v, w] => exact congrArg some (getEffect_up D v w)

theorem nevent_up (D : Catalogue) (op : Op) (vs : List NValue) :
    Names.event D op.up vs = (event D op vs).map fun r => (r.1.up, r.2.up) := by
  simp only [Names.event, event, event_up, effect_up]
  cases op.event (vs.map NValue.erase) <;> cases effect D op vs <;> rfl

theorem nfirstMatch_up (rs : List Rule) (vs : List NValue) :
    Names.nfirstMatch (rs.map Rule.up) vs = (nfirstMatch rs vs).map fun r => (r.1, r.2.up) := by
  induction rs with
  | nil => rfl
  | cons r rs ih =>
    simp only [List.map_cons, Names.nfirstMatch, nfirstMatch, Rule.up]
    cases Names.nfitHead r.patterns vs with
    | none => exact ih
    | some _ => rfl

theorem nanalyse_up (D : Catalogue) (env : List NValue) (c : Choice) (as : List (Nat × Expr)) (d : Option Expr) (v : NValue) :
    Names.nanalyse D env c (Expr.upArms as) (Expr.upElse d) v = (nanalyse D env c as d v).map NControl.up := by
  cases v with
  | nat _ _ | tuple _ _ => rfl
  | case a c' j w =>
    simp only [Names.nanalyse, nanalyse, findArm_up]
    split
    · cases findArm j as <;> cases d <;> rfl
    · rfl

theorem nplan_up (D : Catalogue) (P : Program) (c : NControl) (k : List NFrame) :
    Names.nplan D P.up c.up (k.map NFrame.up) = (nplan D P c k).up := by
  cases c with
  | enter v => simp only [NControl.up, Names.nplan, nplan, entrySite_up]; rfl
  | eval env e =>
    cases e with
    | loc s i => simp only [NControl.up, Expr.up, Names.nplan, nplan]; cases env[i]? <;> rfl
    | _ => rfl
  | obtain env s op vs es =>
    cases es with
    | nil =>
      simp only [NControl.up, Expr.upAll, Names.nplan, nplan, nevent_up]
      cases event D op vs <;> rfl
    | cons e es => rfl
  | transfer f vs =>
    simp only [NControl.up, Names.nplan, nplan, Program.up, List.getElem?_map]
    cases P.defs[f]? with
    | none => rfl
    | some d =>
      simp only [Option.map_some, Def.up]
      cases d.body with
      | plain e => rfl
      | ruled rs => simp only [Body.up, nfirstMatch_up]; cases nfirstMatch rs vs <;> rfl
  | ret v =>
    cases k with
    | nil => rfl
    | cons f k =>
      cases f with
      | arms env c as d =>
        simp only [NControl.up, List.map_cons, NFrame.up, Names.nplan, nplan, nanalyse_up]
        cases nanalyse D env c as d v <;> rfl
      | _ => rfl

theorem npay_up {S : Type} (R : Names.Rule S) (σ : Schedule) (s : Site) (q : Quote) (ops : List Name) (e : Effect)
    (k : List NFrame) (b : Pair) (t : List NEvent) (m : S) :
    Names.npay R σ s q.up ops e.up (k.map NFrame.up) b (t.map NEvent.up) m = (npay R σ s q ops e k b t m).up := by
  have hv : LoomE4.visitOf s ((t.map NEvent.up).map Names.NEvent.base) = visitOf s (t.map NEvent.base) := by
    rw [← visitOf_up, List.map_map, List.map_map]; rfl
  simp only [Names.npay, npay, hv, Quote.up, ifRefused_up]
  cases σ <;> cases e <;> dsimp only <;> (repeat' split) <;> rfl

/-- One step of the run with names, for every rule that gives names. -/
theorem nstep_up {S : Type} (R : Names.Rule S) (D : Catalogue) (P : Program) (σ : Schedule) (c : NConfig S) :
    Names.nstep R D P.up σ c.up = (nstep R D P σ c).up := by
  simp only [Names.nstep, nstep, NConfig.up, nplan_up]
  cases nplan D P c.control c.stack with
  | move c' k => rfl
  | pay s q ops e k => exact npay_up ..
  | halt e => rfl

/-- The run of edition 3 with names from the state c ends with o. -/
inductive NEnds {S : Type} (R : Names.Rule S) (D : Catalogue) (P : Program) (σ : Schedule) : NConfig S → NOutcome S → Prop where
  | stop {c o} : nstep R D P σ c = .stop o → NEnds R D P σ c o
  | go {c c' o} : nstep R D P σ c = .go c' → NEnds R D P σ c' o → NEnds R D P σ c o

theorem nends_up {S : Type} {R : Names.Rule S} {D : Catalogue} {P : Program} {σ : Schedule} (c : NConfig S) :
    ∃ o, NEnds R D P σ c o ∧ Names.nrun R D P.up σ c.up = o.up := by
  match h : nstep R D P σ c with
  | .stop o => exact ⟨o, .stop h, Names.nrun_stop (by rw [nstep_up, h]; rfl)⟩
  | .go c' =>
    have h' : Names.nstep R D P.up σ c.up = .go c'.up := by rw [nstep_up, h]; rfl
    obtain ⟨o, ho, e⟩ := nends_up (R := R) (D := D) (P := P) (σ := σ) c'
    exact ⟨o, .go h ho, by rw [Names.nrun_go h', e]⟩
termination_by (c.up.erase.bal.W, measureOf P.up c.up.erase.control c.up.erase.stack)
decreasing_by exact step_down (Names.nstep_go h')

theorem nends_unique {S : Type} {R : Names.Rule S} {D : Catalogue} {P : Program} {σ : Schedule} {c : NConfig S} {o o' : NOutcome S}
    (h : NEnds R D P σ c o) (h' : NEnds R D P σ c o') : o = o' := by
  induction h with
  | stop h => cases h' with
    | stop h' => rw [h] at h'; cases h'; rfl
    | go h' _ => rw [h] at h'; cases h'
  | go h _ ih => cases h' with
    | stop h' => rw [h] at h'; cases h'
    | go h' hr => rw [h] at h'; cases h'; exact ih hr

/-- THEOREM (no record has changed). Take a program of edition 3, a document's names, any schedule, input and allowance. The run with
names from which `e3run` prints is the one that edition 3 gave, and it gave only one: every event with the names of its operands and
of what it formed or chose, the end with the names in it, the balances left, and the counter. -/
theorem same_record (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) :
    ∃ o, NEnds Names.newRule D P σ (nstart D 1 x k) o ∧ (∀ o', NEnds Names.newRule D P σ (nstart D 1 x k) o' → o' = o) ∧
      Names.newRun D P.up σ x k = o.up := by
  obtain ⟨o, h, e⟩ := nends_up (R := Names.newRule) (D := D) (P := P) (σ := σ) (nstart D 1 x k)
  exact ⟨o, h, fun _ h' => nends_unique h' h, e⟩

theorem Act.up_inj {a b : Act} (h : a.up = b.up) : a = b := by
  cases a <;> cases b <;> simp only [Act.up, Names.Act.formed.injEq, Names.Act.chose.injEq, reduceCtorEq] at h
  · rw [h.1, h.2]
  · rw [h]
  · rfl

theorem NOutcome.up_inj {S : Type} {o p : NOutcome S} (h : o.up = p.up) : o = p := by
  obtain ⟨e, b, t, m⟩ := o; obtain ⟨e', b', t', m'⟩ := p
  simp only [NOutcome.up, Names.NOutcome.mk.injEq] at h
  obtain ⟨he, rfl, ht, rfl⟩ := h
  have ht : t = t' := map_inj (fun {a b} h => by
    obtain ⟨x, y, z⟩ := a; obtain ⟨x', y', z'⟩ := b
    simp only [NEvent.up, Names.NEvent.mk.injEq] at h
    rw [Event.up_inj h.1, h.2.1, Act.up_inj h.2.2]) ht
  have he : e = e' := by
    cases e <;> cases e' <;> simp only [NEnd.up, Names.NEnd.returned.injEq, Names.NEnd.failed.injEq, Names.NEnd.cut.injEq,
      Names.NEnd.interrupted.injEq, reduceCtorEq] at he
    · rw [he]
    · rw [he.1, he.2]
    · rw [Refusal.up_inj he.1, he.2]
    · rw [he.1, he.2]
    · rfl
  rw [he, ht]

/-- THEOREM. The same for every rule that gives names and whatever it starts with, so also for that of editions 1 and 2, which
`e3run --earlier` prints (`Names.oldRun` is the case `Names.oldRule`, `D.table`). No outcome of edition 3 but one fits. -/
theorem same_record_any_rule {S : Type} (R : Names.Rule S) (m : S) (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair)
    (o : NOutcome S) : NEnds R D P σ (nstart D m x k) o ↔ Names.nrun R D P.up σ (Names.nstart D m x k) = o.up := by
  obtain ⟨p, h, e⟩ := nends_up (R := R) (D := D) (P := P) (σ := σ) (nstart D m x k)
  constructor
  · intro h'; rw [nends_unique h' h]; exact e
  · intro h'; rw [NOutcome.up_inj (h'.symm.trans e)]; exact h

theorem same_earlier_record (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) (o : NOutcome Names.Table) :
    NEnds Names.oldRule D P σ (nstart D D.table x k) o ↔ Names.oldRun D P.up σ x k = o.up := same_record_any_rule ..

/-- An event of edition 3 forms at most one value. -/
theorem old_forms_one (r : Row) : Names.formedBy r.up ≤ 1 := by cases r <;> decide

/-- So for a program of edition 3 the sentence on the k-th forming event stands as it stood, without a condition. -/
theorem kth_forming_event (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) (i : Nat) (e : Names.NEvent)
    (h : ((Names.newRun D P.up σ x k).trace.reverse.filter fun e => Names.forms e.base.row)[i]? = some e) :
    ∃ key, e.act = .formed key (.formed (i + 1)) ∧ e.base.cons = key.cost := by
  refine Names.kth_forming_event D P.up σ x k i e ?_ h
  obtain ⟨o, _, _, he⟩ := same_record D P σ x k
  rw [he]
  intro y hy
  obtain ⟨z, _, rfl⟩ := List.mem_map.1 hy
  exact old_forms_one z.base.row

/-! ## The names of the document -/

mutual
theorem lits_up : (e : Expr) → Names.lits e.up = lits e
  | .loc _ _ | .lit _ _ => rfl
  | .letIn _ a b | .get _ a b => by simp only [Expr.up, Names.lits, lits, lits_up a, lits_up b]
  | .prim _ op a b => by cases op <;> simp only [Expr.up, PrimOp.up, Names.lits, Names.opLits, List.nil_append, lits, lits_up a, lits_up b]
  | .call _ _ es | .tup _ es => by simp only [Expr.up, Names.lits, lits, litsAll_up es]
  | .cas _ _ _ e | .len _ e => by simp only [Expr.up, Names.lits, lits, lits_up e]
  | .caseOf _ e _ as d => by simp only [Expr.up, Names.lits, lits, lits_up e, litsArms_up as, litsOpt_up d]
theorem litsAll_up : (es : List Expr) → Names.litsAll (Expr.upAll es) = litsAll es
  | [] => rfl
  | e :: es => by simp only [Expr.upAll, Names.litsAll, litsAll, lits_up e, litsAll_up es]
theorem litsArms_up : (as : List (Nat × Expr)) → Names.litsArms (Expr.upArms as) = litsArms as
  | [] => rfl
  | (_, e) :: as => by simp only [Expr.upArms, Names.litsArms, litsArms, lits_up e, litsArms_up as]
theorem litsOpt_up : (d : Option Expr) → Names.litsOpt (Expr.upElse d) = litsOpt d
  | none => rfl
  | some e => by simp only [Expr.upElse, Names.litsOpt, litsOpt, lits_up e]
end

/-- THEOREM. A program of edition 3 writes the same literals as before. -/
theorem same_literals (P : Program) : Names.programLits P.up = programLits P := by
  simp only [Names.programLits, programLits, Program.up, List.flatMap_map]
  congr 1; funext ⟨n, a, b⟩
  cases b with
  | plain e => exact lits_up e
  | ruled rs => simp only [Def.up, Body.up, Names.bodyLits, bodyLits, List.flatMap_map, Rule.up, lits_up]

/-- So the check that the names of the document are in order, which `e3run` prints and `one_name_one_value` assumes, gives the same
answer. It looks at the program by way of its literals only. -/
theorem same_names_in_order (D : Catalogue) (P : Program) (x : Value) :
    D.good P.up x = (decide (D.keys.map (·.2)).Nodup && decide (D.keys.map (·.1)).Nodup &&
      (.empty :: .none :: x :: programLits P).all fun v => Names.inB D.keys (D.dress v)) := by
  simp only [Catalogue.good, same_literals]

end LoomE4.Edition3
