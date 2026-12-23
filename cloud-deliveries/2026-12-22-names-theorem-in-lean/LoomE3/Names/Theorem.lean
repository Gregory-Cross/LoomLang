import LoomE3.Names.Translate
/-
The theorem on the two ways of naming values.
-/
namespace LoomE3.Names

/-- Each committed event with the balances after it, the oldest first, from the allowance on. -/
def ledger (k : Pair) : List NEvent → List (Event × Pair)
  | [] => []
  | x :: t => let k' : Pair := ⟨k.W - x.base.work, k.C - x.base.cons⟩; (x.base, k') :: ledger k' t

theorem ledger_congr {k : Pair} {t u : List NEvent} (h : t.map NEvent.base = u.map NEvent.base) :
    ledger k t = ledger k u := by
  induction t generalizing k u with
  | nil => cases u <;> simp at h; rfl
  | cons x t ih =>
    cases u with
    | nil => simp at h
    | cons y u => simp only [List.map_cons, List.cons.injEq] at h; simp [ledger, h.1, ih h.2]

/-- THE TRANSLATION. For every document and every allowance the translation of the new record is the old
record: names, `interned`, events, prices, balances, end. No hypothesis on the document is needed. -/
theorem translation_gives_old_record (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) :
    translate D (newRun D P σ x k).record = (oldRun D P σ x k).record := by
  have h := run_toOld (D := D) (P := P) (σ := σ) (fresh_start D x k 1)
  rw [start_toOld] at h
  rw [oldRun, h]; rfl

/-- The translation also gives what the old rule holds at the end, its counter and its table. -/
theorem translation_gives_old_table (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) :
    (back D (newRun D P σ x k).trace).table = (oldRun D P σ x k).names := by
  have h := run_toOld (D := D) (P := P) (σ := σ) (fresh_start D x k 1)
  rw [start_toOld] at h
  rw [oldRun, h]; rfl

/-- The old name of each value of a new run. -/
def oldName (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) : Name → Name :=
  (back D (newRun D P σ x k).trace).name

/-- THE THEOREM ON NAMES. For every document (program, input, schedule, names of its values) and every
allowance, the run of today and the run of the decided rule have

1. the same events in the same order, with the same sites, visits, rows and prices;
2. the same balances after each event, and at the end;
3. the same end up to names: one map of names, which leaves the names of the document alone, takes the
   new end to the old one, with every value in it and with the operands of a refusal;
4. the same end when the names are dropped, and it is the end of the evaluator without names. -/
theorem two_ways_one_run (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) :
    let o := oldRun D P σ x k
    let n := newRun D P σ x k
    o.trace.map NEvent.base = n.trace.map NEvent.base ∧
    ledger k o.trace.reverse = ledger k n.trace.reverse ∧
    o.bal = n.bal ∧
    o.result = n.result.rename (oldName D P σ x k) ∧
    (∀ d, oldName D P σ x k (.doc d) = .doc d) ∧
    o.erase = n.erase ∧ n.erase = outcome P σ x k := by
  have h := translation_gives_old_record D P σ x k
  have hr : _ = (oldRun D P σ x k).result := congrArg Record.result h
  have hb : _ = (oldRun D P σ x k).bal := congrArg Record.bal h
  have ht : _ = (oldRun D P σ x k).trace := congrArg Record.trace h
  have hbase : (oldRun D P σ x k).trace.map NEvent.base = (newRun D P σ x k).trace.map NEvent.base := by
    rw [← ht]; exact back_base D _
  exact ⟨hbase, ledger_congr (by simp [List.map_reverse, hbase]), hb.symm, hr.symm, fun _ => rfl,
    by rw [oldRun_erase, newRun_erase], newRun_erase D P σ x k⟩

/-- The same, step for step: after any number of steps both runs have ended, or both are in states that
differ in names only. So a run and its record agree at every moment, not just at the end. -/
theorem same_state_after (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) (n : Nat) :
    after oldRule D P σ n (nstart D D.table x k) =
      (after newRule D P σ n (nstart D 1 x k)).map (NConfig.toOld D) := by
  rw [← start_toOld D x k 1]; exact after_toOld n (fresh_start D x k 1)

/-- Two naming rules never differ in anything but names, whatever they are. -/
theorem any_two_rules {S T : Type} (R : Rule S) (Q : Rule T) (D E : Catalogue) (m : S) (m' : T) (P : Program)
    (σ : Schedule) (x : Value) (k : Pair) :
    (nrun R D P σ (nstart D m x k)).erase = (nrun Q E P σ (nstart E m' x k)).erase := by
  rw [run_erase, run_erase, nstart_erase, nstart_erase]

/-! ## The counter of the decided rule -/

/-- The rows whose payment forms a value. -/
def forms : Row → Bool
  | .addNatural | .subNatural | .compareSameWidth | .compareDifferentWidth | .lengthTuple
  | .tupleForm | .caseForm => true
  | _ => false

def Act.isFormed : Act → Bool
  | .formed .. => true
  | _ => false

def Effect.isForm : Effect → Bool
  | .form _ => true
  | .go .. => false

theorem prim_forms (D : Catalogue) (op : PrimOp) (x y : NValue) :
    forms (primEvent op x.erase y.erase).1.row = (primEffect D op x y).isForm := by
  cases op <;> cases x <;> cases y <;> try rfl
  simp only [NValue.erase, primEvent, primEffect, compareQuote]; split <;> rfl

theorem length_forms (D : Catalogue) (t : NValue) :
    forms (lengthEvent t.erase).1.row = (lengthEffect D t).isForm := by cases t <;> rfl

theorem get_forms (D : Catalogue) (t i : NValue) :
    forms (getEvent t.erase i.erase).1.row = (getEffect D t i).isForm := by
  cases t <;> cases i <;> try rfl
  rename_i a vs b n
  simp only [getEffect, NValue.erase, getEvent, eraseAll_eq, List.getElem?_map]
  cases vs[n]? <;> rfl

theorem event_forms {D : Catalogue} {op : Op} {vs : List NValue} {q : Quote} {e : Effect}
    (h : event D op vs = some (q, e)) : forms q.row = e.isForm := by
  unfold event at h
  split at h
  · rename_i q' c' e' hq he
    simp only [Option.some.injEq, Prod.mk.injEq] at h; obtain ⟨rfl, rfl⟩ := h
    unfold Op.event at hq
    simp only [Option.map_eq_some_iff] at hq
    obtain ⟨⟨r1, r2⟩, hr, hq⟩ := hq
    simp only [Prod.mk.injEq] at hq; obtain ⟨rfl, _⟩ := hq
    unfold effect at he
    split at he <;> simp only [Option.some.injEq, reduceCtorEq] at he <;> subst he <;>
      simp only [List.map_cons, List.map_nil, Op.priced, Option.some.injEq, Prod.mk.injEq] at hr <;>
      obtain ⟨rfl, _⟩ := hr
    · rfl
    · rfl
    · rfl
    · exact prim_forms D _ _ _
    · exact length_forms D _
    · exact get_forms D _ _
  · simp at h

theorem plan_forms {D : Catalogue} {P : Program} {c k s q ops e k'} (h : nplan D P c k = .pay s q ops e k') :
    forms q.row = e.isForm := by
  unfold nplan at h
  split at h
  all_goals try (simp at h; done)
  all_goals try (simp only [NPlan.pay.injEq] at h; obtain ⟨_, rfl, _, rfl, _⟩ := h; rfl)
  · split at h
    · simp only [NPlan.pay.injEq] at h; obtain ⟨_, rfl, _, rfl, _⟩ := h; rfl
    · simp at h
  · split at h
    · rename_i he; simp only [NPlan.pay.injEq] at h; obtain ⟨_, rfl, _, rfl, _⟩ := h; exact event_forms he
    · simp at h
  · split at h
    · simp at h
    · split at h
      · simp at h
      · split at h <;> simp at h
  · split at h <;> simp at h

/-- The counter is one more than the number of committed events whose row forms a value; so neither a
refused event nor one that only selects or enters moves it. And the act of each event fits its row. -/
def Counted (n : Nat) (t : List NEvent) : Prop :=
  n = t.countP (fun x => forms x.base.row) + 1 ∧ ∀ x ∈ t, x.act.isFormed = forms x.base.row

def NNext.Counted : NNext Nat → Prop
  | .go c => Names.Counted c.names c.trace
  | .stop o => Names.Counted o.names o.trace

theorem counted_commit {σ s q ops e k b t} {n : Nat} (hf : forms q.row = e.isForm)
    (hg : ∀ a c, e = .go a c → ∀ k x i, a ≠ .formed k x i) (h : Counted n t) :
    (npay newRule σ s q ops e k b t n).Counted := by
  have hx : Counted (e.commit newRule n).2.2
      (⟨⟨s, visitOf s (t.map NEvent.base), q.row, q.work, q.cons⟩, ops, (e.commit newRule n).1⟩ :: t) := by
    obtain ⟨h1, h2⟩ := h
    cases e with
    | go a c =>
      have : a.isFormed = false := by
        cases a with
        | formed k x i => exact absurd rfl (hg _ c rfl k x i)
        | _ => rfl
      refine ⟨by simp [Effect.commit, List.countP_cons, hf, Effect.isForm, ← h1], ?_⟩
      intro y hy; rcases List.mem_cons.1 hy with rfl | hy
      · simp [Effect.commit, hf, Effect.isForm, this]
      · exact h2 y hy
    | form w =>
      refine ⟨by simp [Effect.commit, newRule, List.countP_cons, hf, Effect.isForm, ← h1], ?_⟩
      intro y hy; rcases List.mem_cons.1 hy with rfl | hy
      · simp [Effect.commit, hf, Effect.isForm, Act.isFormed]
      · exact h2 y hy
  unfold npay
  cases σ <;> dsimp only <;> (repeat' split) <;> first | exact h | exact hx

theorem counted_run {D : Catalogue} {P : Program} {σ : Schedule} {c : NConfig Nat} (h : Counted c.names c.trace) :
    Counted (nrun newRule D P σ c).names (nrun newRule D P σ c).trace := by
  have hs : (nstep newRule D P σ c).Counted := by
    unfold nstep
    cases hp : nplan D P c.control c.stack with
    | move c' k => exact h
    | pay s q ops e k => exact counted_commit (plan_forms hp) (fun a c' ha => plan_go (ha ▸ hp)) h
    | halt e => exact h
  match hn : nstep newRule D P σ c with
  | .stop o => rw [nrun_stop hn]; rw [hn] at hs; exact hs
  | .go c' => rw [nrun_go hn]; rw [hn] at hs; exact counted_run hs
termination_by (c.erase.bal.W, measureOf P c.erase.control c.erase.stack)
decreasing_by exact step_down (nstep_go (by assumption))

/-- THE COUNTER. At the end of a new run the counter is 1 plus the number of committed events of the seven
forming rows. -/
theorem counter_counts (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) :
    (newRun D P σ x k).names = (newRun D P σ x k).trace.countP (fun x => forms x.base.row) + 1 :=
  (counted_run (D := D) (P := P) (σ := σ) (c := nstart D 1 x k) ⟨rfl, by simp [nstart]⟩).1

end LoomE3.Names
