import LoomE3.Total
/-
What the edition refuses before entry, as far as it concerns resolved programs, and the theorem that a
run of an admitted program never ends `malformed`.

The faults of names (unknown, twice declared, twice bound in one head) cannot be written in
`Program`; the reader in `Decode.lean` refuses them (CHOICE 5).
-/
namespace LoomE3

/-- The choices of a program.
SOURCE docs/spec/evaluator/CASE.md: "every program also has the built-in choices order (3), truth (2) and option (2)" -/
def Program.choices (P : Program) : List Choice := option :: order :: truth :: P.declared

/-- A case with this choice and number may stand in this program.
SOURCE docs/spec/evaluator/CASE.md: "It refuses the program when the name is neither declared nor built in, or when j is not below that choice's count." -/
def Program.tagOk (P : Program) (c : Choice) (j : Nat) : Bool := P.choices.contains c && decide (j < c.count)

mutual
/-- Every case at every depth is one of the program's.
SOURCE docs/spec/evaluator/CASE.md: "every case in a literal, the input or the starting state is checked against its own name, count and number, to every depth" -/
def Value.ok (P : Program) : Value → Bool
  | .nat _ => true
  | .tuple vs => Value.allOk P vs
  | .case c j v => P.tagOk c j && Value.ok P v
def Value.allOk (P : Program) : List Value → Bool
  | [] => true
  | v :: vs => Value.ok P v && Value.allOk P vs
end

/-- Number of variables of a pattern. -/
def Pattern.vars : Pattern → Nat
  | .var => 1
  | .con0 _ _ => 0
  | .con1 _ _ p => p.vars

/-- SOURCE reference/ocaml/PROGRAM-INPUT.md: "a constructor pattern whose choice is not one of the program's, or whose number is not below the count" -/
def Pattern.ok (P : Program) : Pattern → Bool
  | .var => true
  | .con0 c j => P.tagOk c j
  | .con1 c j p => P.tagOk c j && p.ok P

/-- A call names a definition with as many parameters as the call has arguments, at least one.
SOURCE compiler/m2/editions/E3/EDITION.md: "Check scope, unique resolution, tree shape and positive matching call arity." -/
def Program.callOk (P : Program) (f n : Nat) : Bool :=
  decide (0 < n) && ((P.defs[f]?).map (fun d => decide (d.arity = n))).getD false

/-- The numbers of the branches cover the choice, or there is an else.
SOURCE compiler/m2/editions/E3/EDITION.md: "If resolved and without else, count one incomplete coverage ground when the distinct valid numbers do not cover the choice." -/
def covered (c : Choice) (arms : List (Nat × Expr)) (els : Option Expr) : Bool :=
  els.isSome || (List.range c.count).all (fun j => (findArm j arms).isSome)

/-- No number twice.
SOURCE compiler/m2/editions/E3/EDITION.md: "Count each branch number after its first occurrence, and each resolved range fault independently." -/
def distinct : List Nat → Bool
  | [] => true
  | n :: ns => !ns.contains n && distinct ns

mutual
/-- An expression with `n` binders in scope.
SOURCE reference/ocaml/PROGRAM-INPUT.md: "At each visited site a local's written name must identify exactly one binder in scope" -/
def Expr.ok (P : Program) (n : Nat) : Expr → Bool
  | .loc _ i => decide (i < n)
  | .lit _ v => v.ok P
  | .letIn _ a b => a.ok P n && b.ok P (n + 1)
  | .call _ f es => P.callOk f es.length && Expr.allOk P n es
  | .tup _ es => Expr.allOk P n es
  | .cas _ c j e => P.tagOk c j && e.ok P n
  | .caseOf _ e c arms els =>
    P.choices.contains c && arms.all (fun a => decide (a.1 < c.count)) &&
    distinct (arms.map Prod.fst) && covered c arms els &&
    e.ok P n && Expr.armsOk P (n + 1) arms && Expr.elseOk P n els
  | .prim _ _ l r => l.ok P n && r.ok P n
  | .len _ t => t.ok P n
  | .get _ t i => t.ok P n && i.ok P n
def Expr.allOk (P : Program) (n : Nat) : List Expr → Bool
  | [] => true
  | e :: es => e.ok P n && Expr.allOk P n es
def Expr.armsOk (P : Program) (n : Nat) : List (Nat × Expr) → Bool
  | [] => true
  | (_, e) :: rest => e.ok P n && Expr.armsOk P n rest
def Expr.elseOk (P : Program) (n : Nat) : Option Expr → Bool
  | none => true
  | some e => e.ok P n
end

/-- SOURCE reference/ocaml/PROGRAM-INPUT.md: "a rule without exactly one pattern per parameter" -/
def Rule.ok (P : Program) (arity : Nat) (r : Rule) : Bool :=
  decide (r.patterns.length = arity) && r.patterns.all (Pattern.ok P) &&
  r.body.ok P (r.patterns.map Pattern.vars).sum

/-- SOURCE reference/ocaml/PROGRAM-INPUT.md: "a definition with an empty rule list" -/
def Def.ok (P : Program) (d : Def) : Bool :=
  match d.body with
  | .plain e => e.ok P d.arity
  | .ruled rs => !rs.isEmpty && rs.all (Rule.ok P d.arity)

/-- The program is admitted. The sites are assumed to be distinct: this check does not look at them. If two events
share a site, `visitOf` counts them together, and a schedule or an observer takes them for one place. Every program
from `Decode.lean` has distinct sites, but for the subtree that both positions of one `prim` name (CHOICE 3). No
theorem here needs it.
SOURCE compiler/m2/editions/E3/EDITION.md: "one plain unary entry"
SOURCE docs/spec/evaluator/CASE.md: "Declarations differ in name from each other and from the three built-ins" -/
def Program.admitted (P : Program) : Bool :=
  ((P.choices.map Choice.name).Pairwise (· ≠ ·)) && P.defs.all (Def.ok P) &&
  match P.defs[P.entry]? with
  | some ⟨_, 1, .plain _⟩ => true
  | _ => false

/-! ## The profile, the screen before entry, and the schedule

These belong to the edition's checks but no theorem needs them: the run is defined, and never
`malformed`, without them. -/

mutual
/-- Every expression inside e, e included. -/
def Expr.parts (e : Expr) : List Expr :=
  e :: match e with
  | .loc _ _ | .lit _ _ => []
  | .letIn _ a b => a.parts ++ b.parts
  | .call _ _ es | .tup _ es => Expr.allParts es
  | .cas _ _ _ e => e.parts
  | .caseOf _ e _ arms els => e.parts ++ Expr.armsParts arms ++ Expr.elseParts els
  | .prim _ _ l r => l.parts ++ r.parts
  | .len _ t => t.parts
  | .get _ t i => t.parts ++ i.parts
def Expr.allParts : List Expr → List Expr
  | [] => []
  | e :: es => e.parts ++ Expr.allParts es
def Expr.armsParts : List (Nat × Expr) → List Expr
  | [] => []
  | (_, e) :: rest => e.parts ++ Expr.armsParts rest
def Expr.elseParts : Option Expr → List Expr
  | none => []
  | some e => e.parts
end

def Def.bodies (d : Def) : List Expr :=
  match d.body with
  | .plain e => [e]
  | .ruled rs => rs.map Rule.body

/-- SOURCE reference/ocaml/PROGRAM-INPUT.md: "In a definition by rules, the live sites are those in the bodies through the first unconditional head, inclusive, or in all bodies if there is no such head." -/
def liveRules : List Rule → List Rule
  | [] => []
  | r :: rs => if r.patterns.all (fun p => p matches .var) then [r] else r :: liveRules rs

def Def.live (d : Def) : List Expr :=
  match d.body with
  | .plain e => e.parts
  | .ruled rs => (liveRules rs).flatMap (fun r => r.body.parts)

/-- What remains after peeling let bodies is an analysis. -/
def Expr.endsInAnalysis : Expr → Bool
  | .letIn _ _ b => b.endsInAnalysis
  | .caseOf .. => true
  | _ => false

/-- SOURCE compiler/m2/editions/E3/EDITION.md: "At each live Add, Sub, Compare and get inspect both operands, and at each live length inspect its operand, peeling any sequence of let bodies. A resulting analysis gives exit 2 and no records even with zero work." -/
def Expr.operandsOk : Expr → Bool
  | .prim _ _ l r => !l.endsInAnalysis && !r.endsInAnalysis
  | .len _ t => !t.endsInAnalysis
  | .get _ t i => !t.endsInAnalysis && !i.endsInAnalysis
  | _ => true

/-- Definitions reached from the entry through calls at live sites. -/
def Program.reached (P : Program) : List Nat :=
  let next (fs : List Nat) : List Nat :=
    let targets := fs.flatMap fun f => ((P.defs[f]?).map Def.live).getD [] |>.filterMap fun
      | .call _ g _ => some g
      | _ => none
    (fs ++ targets).eraseDups
  Nat.repeat next P.defs.length [P.entry]

/-- SOURCE compiler/m2/editions/E3/EDITION.md: "B14 starts at entry. Follow calls at live sites to a fixed point." -/
def Program.screened (P : Program) : Bool :=
  P.reached.all fun f => (((P.defs[f]?).map Def.live).getD []).all Expr.operandsOk

/-- The program has only forms of profile `a3a-pair`.
SOURCE compiler/m2/editions/E3/EDITION.md: "In a3a-pair count one missing row at each written analysis and one at each ruled definition, even when unused." -/
def Program.inA3a (P : Program) : Bool :=
  P.defs.all fun d => (d.body matches .plain _) &&
    d.bodies.all fun e => e.parts.all fun e => !(e matches .caseOf ..)

/-- The site of an event, if this form has one. -/
def Expr.priced? : Expr → Option Site
  | .loc s _ | .lit s _ | .call s _ _ | .tup s _ | .cas s _ _ _ | .prim s _ _ _ | .len s _ | .get s _ _ => some s
  | .letIn .. | .caseOf .. => none

/-- SOURCE compiler/m2/editions/E3/EDITION.md: "Require a known priced definition and occurrence, including the actual top entry, and a positive natural visit." -/
def Program.scheduleOk (P : Program) : Schedule → Bool
  | none => true
  | some i => decide (0 < i.visit) && (P.entrySite :: P.defs.flatMap fun d =>
      d.bodies.flatMap fun e => e.parts.filterMap Expr.priced?).contains i.site

/-- All checks of this file together, for `a3b-pair`; for `a3a-pair` add `inA3a`. -/
def Program.enters (P : Program) (σ : Schedule) (x : Value) : Bool :=
  P.admitted && x.ok P && P.screened && P.scheduleOk σ

/-! ## The invariant -/

theorem Value.allOk_iff {P : Program} {vs : List Value} :
    Value.allOk P vs = true ↔ ∀ v ∈ vs, v.ok P = true := by
  induction vs with
  | nil => simp [Value.allOk]
  | cons v vs ih => simp [Value.allOk, ih]

theorem Value.none_ok (P : Program) : Value.none.ok P = true := by
  simp [Value.none, Value.empty, Value.ok, Value.allOk, Program.tagOk, Program.choices, option]

theorem orderOf_ok (P : Program) (x y : Nat) : (orderOf x y).ok P = true := by
  simp only [orderOf, Value.empty, Value.ok, Value.allOk, Program.tagOk, Program.choices]
  repeat' split
  all_goals simp [order]

/-- The event of this form can take this many children. -/
def Op.ok (P : Program) (n : Nat) : Op → Bool
  | .call f => P.callOk f n
  | .tup => true
  | .cas c j => P.tagOk c j && decide (n = 1)
  | .prim _ => decide (n = 2)
  | .len => decide (n = 1)
  | .get => decide (n = 2)

def Control.ok (P : Program) : Control → Bool
  | .enter v => v.ok P
  | .eval env e => Value.allOk P env && e.ok P env.length
  | .obtain env _ op vs es =>
    Value.allOk P env && Value.allOk P vs && Expr.allOk P env.length es && op.ok P (vs.length + es.length)
  | .transfer f vs => P.callOk f vs.length && Value.allOk P vs
  | .ret v => v.ok P

def Frame.ok (P : Program) : Frame → Bool
  | .letBody env b => Value.allOk P env && b.ok P (env.length + 1)
  | .child env _ op vs es =>
    Value.allOk P env && Value.allOk P vs && Expr.allOk P env.length es &&
    op.ok P (vs.length + 1 + es.length)
  | .arms env c bs d =>
    Value.allOk P env && covered c bs d && Expr.armsOk P (env.length + 1) bs && Expr.elseOk P env.length d

theorem Pattern.fit_ok {P : Program} : ∀ {p : Pattern} {v : Value} {bs : List Value},
    p.fit v = some bs → v.ok P = true → Value.allOk P bs = true ∧ bs.length = p.vars := by
  intro p
  induction p with
  | var => intro v bs h hv; simp [Pattern.fit] at h; subst h; simp [Value.allOk, hv, Pattern.vars]
  | con0 c j =>
    intro v bs h _
    unfold Pattern.fit at h
    split at h <;> try (simp at h; done)
    all_goals simp_all [Pattern.vars]
    all_goals (obtain ⟨_, rfl⟩ := h; simp [Value.allOk])
  | con1 c j p ih =>
    intro v bs h hv
    cases v with
    | case c' j' v =>
      simp only [Pattern.fit] at h
      split at h
      · simp [Value.ok] at hv; exact ih h hv.2
      · simp at h
    | _ => simp [Pattern.fit] at h

theorem Value.allOk_append {P : Program} {vs ws : List Value} :
    Value.allOk P (vs ++ ws) = (Value.allOk P vs && Value.allOk P ws) := by
  induction vs with
  | nil => simp [Value.allOk]
  | cons v vs ih => simp [Value.allOk, ih, Bool.and_assoc]

theorem fitHead_ok {P : Program} : ∀ {ps : List Pattern} {vs bs : List Value},
    fitHead ps vs = some bs → Value.allOk P vs = true →
    Value.allOk P bs = true ∧ bs.length = (ps.map Pattern.vars).sum := by
  intro ps
  induction ps with
  | nil => intro vs bs h _; cases vs <;> simp [fitHead] at h; subst h; simp [Value.allOk]
  | cons p ps ih =>
    intro vs bs h hv
    cases vs with
    | nil => simp [fitHead] at h
    | cons v vs =>
      simp only [fitHead] at h
      split at h
      · rename_i b₁ b₂ h₁ h₂
        simp only [Option.some.injEq] at h; subst h
        simp only [Value.allOk, Bool.and_eq_true] at hv
        have a₁ := Pattern.fit_ok h₁ hv.1
        have a₂ := ih h₂ hv.2
        simp [Value.allOk_append, a₁, a₂]
      · simp at h

theorem firstMatch_ok {P : Program} {n : Nat} : ∀ {rs : List Rule} {vs bs : List Value} {e : Expr},
    firstMatch rs vs = some (bs, e) → rs.all (Rule.ok P n) = true → Value.allOk P vs = true →
    Value.allOk P bs = true ∧ e.ok P bs.length = true := by
  intro rs
  induction rs with
  | nil => intro vs bs e h; simp [firstMatch] at h
  | cons r rs ih =>
    intro vs bs e h hr hv
    simp only [List.all_cons, Bool.and_eq_true] at hr
    simp only [firstMatch] at h
    split at h
    · rename_i cs hf
      simp only [Option.some.injEq, Prod.mk.injEq] at h
      obtain ⟨rfl, rfl⟩ := h
      have := fitHead_ok hf hv
      simp only [Rule.ok, Bool.and_eq_true] at hr
      exact ⟨this.1, by rw [this.2]; exact hr.1.2⟩
    · exact ih h hr.2 hv

theorem findArm_ok {P : Program} {n j : Nat} {bs : List (Nat × Expr)} {e : Expr}
    (h : findArm j bs = some e) (hb : Expr.armsOk P n bs = true) : e.ok P n = true := by
  induction bs with
  | nil => simp [findArm] at h
  | cons b bs ih =>
    obtain ⟨i, e'⟩ := b
    simp only [Expr.armsOk, Bool.and_eq_true] at hb
    simp only [findArm] at h
    split at h
    · cases h; exact hb.1
    · exact ih h hb.2

theorem primEvent_ok (P : Program) (op : PrimOp) (v w : Value) : (primEvent op v w).2.ok P = true := by
  unfold primEvent
  split <;> first
    | exact Value.none_ok P
    | exact orderOf_ok P _ _
    | simp [Value.ok]

theorem getEvent_ok {P : Program} {t i : Value} (ht : t.ok P = true) : (getEvent t i).2.ok P = true := by
  unfold getEvent
  split
  · split
    · rename_i h
      simp only [Value.ok] at ht
      exact Value.allOk_iff.1 ht _ (List.mem_of_getElem? h)
    · exact Value.none_ok P
  · exact Value.none_ok P

theorem lengthEvent_ok {P : Program} {t : Value} : (lengthEvent t).2.ok P = true := by
  unfold lengthEvent
  split
  · simp [Value.ok]
  · exact Value.none_ok P

theorem Op.event_ok {P : Program} {op : Op} {vs : List Value}
    (h : op.ok P vs.length = true) (hv : Value.allOk P vs = true) :
    ∃ q c, op.event vs = some (q, c) ∧ c.ok P = true := by
  cases op with
  | call f => exact ⟨_, _, rfl, by simp only [Op.ok] at h; simp [Control.ok, hv, h]⟩
  | tup => exact ⟨_, _, rfl, by simpa [Control.ok, Value.ok] using hv⟩
  | cas c j =>
    simp only [Op.ok, Bool.and_eq_true, decide_eq_true_eq] at h
    match vs, h.2 with
    | [v], _ => exact ⟨_, _, rfl, by simp [Value.allOk] at hv; simp [Control.ok, Value.ok, h.1, hv]⟩
  | prim op =>
    simp only [Op.ok, decide_eq_true_eq] at h
    match vs, h with
    | [v, w], _ => exact ⟨_, _, rfl, primEvent_ok P op v w⟩
  | len =>
    simp only [Op.ok, decide_eq_true_eq] at h
    match vs, h with
    | [v], _ => exact ⟨_, _, rfl, lengthEvent_ok⟩
  | get =>
    simp only [Op.ok, decide_eq_true_eq] at h
    match vs, h with
    | [v, w], _ => exact ⟨_, _, rfl, getEvent_ok (by simp [Value.allOk] at hv; exact hv.1)⟩

/-- A state whose parts are all in scope and well formed. -/
def stateOk (P : Program) (c : Control) (k : List Frame) : Prop :=
  c.ok P = true ∧ ∀ f ∈ k, f.ok P = true

theorem callOk_iff {P : Program} {f n : Nat} :
    P.callOk f n = true ↔ 0 < n ∧ ∃ d, P.defs[f]? = some d ∧ d.arity = n := by
  unfold Program.callOk
  cases P.defs[f]? <;> simp

theorem analyse_ok {P : Program} {env : List Value} {c : Choice} {bs : List (Nat × Expr)}
    {d : Option Expr} {v : Value} (hv : v.ok P = true)
    (hf : (Frame.arms env c bs d).ok P = true) :
    ∃ c', analyse env c bs d v = some c' ∧ c'.ok P = true := by
  simp only [Frame.ok, Bool.and_eq_true] at hf
  obtain ⟨⟨⟨henv, hcov⟩, hbs⟩, hd⟩ := hf
  cases v with
  | nat _ => exact ⟨_, rfl, Value.none_ok P⟩
  | tuple _ => exact ⟨_, rfl, Value.none_ok P⟩
  | case c' j v =>
    simp only [Value.ok, Bool.and_eq_true] at hv
    by_cases hc : c' = c
    · subst hc
      simp only [analyse, ite_true]
      cases ha : findArm j bs with
      | some e => exact ⟨_, rfl, by simp [Control.ok, Value.allOk, hv, henv, findArm_ok ha hbs]⟩
      | none =>
        cases d with
        | some e => exact ⟨_, rfl, by simp only [Expr.elseOk] at hd; simp [Control.ok, henv, hd]⟩
        | none =>
          exfalso
          simp only [Program.tagOk, Bool.and_eq_true, decide_eq_true_eq] at hv
          simp only [covered, Option.isSome_none, Bool.false_or, List.all_eq_true, List.mem_range] at hcov
          have := hcov j hv.1.2
          simp [ha] at this
    · exact ⟨.ret .none, by simp only [analyse, ite_eq_right hc], Value.none_ok P⟩

/-- From a well formed state the plan is never `malformed`, and it leads to a well formed state. -/
theorem plan_ok {P : Program} (hP : P.defs.all (Def.ok P) = true)
    (he : P.callOk P.entry 1 = true) {c : Control} {k : List Frame} (h : stateOk P c k) :
    match plan P c k with
    | .move c' k' => stateOk P c' k'
    | .pay _ _ c' k' => stateOk P c' k'
    | .halt e => e ≠ .malformed := by
  obtain ⟨hc, hk⟩ := h
  cases c with
  | enter v => exact ⟨by simpa [Control.ok, Value.allOk, he] using hc, hk⟩
  | eval env e =>
    simp only [Control.ok, Bool.and_eq_true] at hc
    obtain ⟨henv, he⟩ := hc
    cases e with
    | loc s i =>
      simp only [Expr.ok, decide_eq_true_eq] at he
      have hi : env[i]? = some env[i] := List.getElem?_eq_getElem he
      simp only [plan, hi]
      exact ⟨Value.allOk_iff.1 henv _ (List.getElem_mem he), hk⟩
    | lit s v => exact ⟨he, hk⟩
    | letIn s a b =>
      simp only [Expr.ok, Bool.and_eq_true] at he
      refine ⟨by simp [Control.ok, henv, he], ?_⟩
      intro f hf
      rcases List.mem_cons.1 hf with rfl | hf
      · simp [Frame.ok, henv, he]
      · exact hk f hf
    | call s f es =>
      simp only [Expr.ok, Bool.and_eq_true] at he
      exact ⟨by simp [Control.ok, henv, Value.allOk, Op.ok, he], hk⟩
    | tup s es =>
      simp only [Expr.ok] at he
      exact ⟨by simp [Control.ok, henv, Value.allOk, Op.ok, he], hk⟩
    | cas s c j e =>
      simp only [Expr.ok, Bool.and_eq_true] at he
      exact ⟨by simp [Control.ok, henv, Value.allOk, Expr.allOk, Op.ok, he], hk⟩
    | caseOf s e c bs d =>
      simp only [Expr.ok, Bool.and_eq_true] at he
      refine ⟨by simp [Control.ok, henv, he], ?_⟩
      intro f hf
      rcases List.mem_cons.1 hf with rfl | hf
      · simp [Frame.ok, henv, he]
      · exact hk f hf
    | prim s op l r =>
      simp only [Expr.ok, Bool.and_eq_true] at he
      exact ⟨by simp [Control.ok, henv, Value.allOk, Expr.allOk, Op.ok, he], hk⟩
    | len s t =>
      simp only [Expr.ok] at he
      exact ⟨by simp [Control.ok, henv, Value.allOk, Expr.allOk, Op.ok, he], hk⟩
    | get s t i =>
      simp only [Expr.ok, Bool.and_eq_true] at he
      exact ⟨by simp [Control.ok, henv, Value.allOk, Expr.allOk, Op.ok, he], hk⟩
  | obtain env s op vs es =>
    simp only [Control.ok, Bool.and_eq_true] at hc
    obtain ⟨⟨⟨henv, hvs⟩, hes⟩, hop⟩ := hc
    cases es with
    | nil =>
      obtain ⟨q, c', hq, hc'⟩ := Op.event_ok (by simpa using hop) hvs
      simp only [plan, hq]
      exact ⟨hc', hk⟩
    | cons e es =>
      simp only [Expr.allOk, Bool.and_eq_true] at hes
      refine ⟨by simp [Control.ok, henv, hes], ?_⟩
      intro f hf
      rcases List.mem_cons.1 hf with rfl | hf
      · simp only [Frame.ok, henv, hvs, hes, Bool.and_self, Bool.true_and]
        rw [show vs.length + 1 + es.length = vs.length + (e :: es).length by simp; omega]
        exact hop
      · exact hk f hf
  | transfer f vs =>
    simp only [Control.ok, Bool.and_eq_true] at hc
    obtain ⟨_, d, hd, ha⟩ := callOk_iff.1 hc.1
    have hdo := List.all_eq_true.1 hP d (List.mem_of_getElem? hd)
    simp only [plan, hd]
    unfold Def.ok at hdo
    cases hb : d.body with
    | plain e =>
      simp only [hb] at hdo ⊢
      exact ⟨by simp [Control.ok, hc.2, ← ha, hdo], hk⟩
    | ruled rs =>
      simp only [hb, Bool.and_eq_true] at hdo ⊢
      cases hm : firstMatch rs vs with
      | none => simp
      | some m =>
        obtain ⟨bs, e⟩ := m
        have := firstMatch_ok hm hdo.2 hc.2
        exact ⟨by simp [Control.ok, this], hk⟩
  | ret v =>
    simp only [Control.ok] at hc
    cases k with
    | nil => simp [plan]
    | cons f k =>
      have hf := hk f (List.mem_cons_self ..)
      have hk' : ∀ g ∈ k, g.ok P = true := fun g hg => hk g (List.mem_cons_of_mem _ hg)
      cases f with
      | letBody env b =>
        simp only [Frame.ok, Bool.and_eq_true] at hf
        exact ⟨by simp [Control.ok, Value.allOk, hc, hf], hk'⟩
      | child env s op vs es =>
        simp only [Frame.ok, Bool.and_eq_true] at hf
        exact ⟨by simp [Control.ok, Value.allOk, Value.allOk_append, hc, hf], hk'⟩
      | arms env c bs d =>
        obtain ⟨c', h', hc'⟩ := analyse_ok hc hf
        simp only [plan, h']
        exact ⟨hc', hk'⟩

theorem run_ok {P : Program} (hP : P.defs.all (Def.ok P) = true) (he : P.callOk P.entry 1 = true)
    {σ : Schedule} {c c' : Config} (h : Reach P σ c c') (hc : stateOk P c.control c.stack) :
    stateOk P c'.control c'.stack := by
  induction h with
  | refl => exact hc
  | step hs _ ih =>
    apply ih
    have := plan_ok hP he hc
    unfold step at hs
    split at hs
    · rename_i hp; rw [hp] at this; cases hs; exact this
    · rename_i hp; rw [hp] at this; obtain ⟨_, _, rfl⟩ := pay_go hs; exact this
    · cases hs

/-- An admitted program on an admitted input never comes to a state for which the pages have no rule:
its run returns, fails at an unmatched call, is refused, or is stopped by the host. -/
theorem admitted_never_malformed {P : Program} {σ : Schedule} {x : Value} {k : Pair} {o : Outcome}
    (hP : P.admitted = true) (hx : x.ok P = true) (h : Runs P σ x k o) : o.result ≠ .malformed := by
  simp only [Program.admitted, Bool.and_eq_true] at hP
  obtain ⟨⟨_, hdefs⟩, hentry⟩ := hP
  have he : P.callOk P.entry 1 = true := by
    rw [callOk_iff]
    split at hentry
    · rename_i h; exact ⟨by decide, _, h, rfl⟩
    · simp at hentry
  obtain ⟨c, hr, hs⟩ := h
  have hc := plan_ok hdefs he (run_ok hdefs he hr (c := start x k) ⟨hx, by simp [start]⟩)
  unfold step at hs
  split at hs
  · cases hs
  · unfold pay at hs
    simp only at hs
    cases σ with
    | none =>
      simp only [Schedule.hits, Bool.false_eq_true, ite_false] at hs
      repeat' split at hs
      all_goals cases hs
      all_goals simp
    | some i =>
      simp only at hs
      repeat' split at hs
      all_goals cases hs
      all_goals simp
  · rename_i hp; rw [hp] at hc; cases hs; exact hc

end LoomE3
