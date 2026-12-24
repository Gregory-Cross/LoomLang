import Borrow
import LoomE4.Names.Invariant
borrow "E3/LoomE3/Names/Count.lean" until forms

/-- How many values the payment of a row forms: none, one, or for a division by a positive number three. -/
def formedBy : Row → Nat
  | .addNatural | .subNatural | .compareSameWidth | .compareDifferentWidth | .lengthTuple
  | .tupleForm | .caseForm | .andNatural | .orNatural | .xorNatural | .shlZero | .shlNatural | .shrNatural | .mulNatural | .divmodZero => 1
  | .divmodShort | .divmodFunded => 3
  | _ => 0

/-- The rows whose payment forms a value. -/
def forms (r : Row) : Bool := formedBy r != 0

/-- How many values an effect forms. -/
def Effect.count : Effect → Nat
  | .form _ => 1
  | .divide .. => 3
  | .go .. => 0

theorem prim_forms (D : Catalogue) (op : PrimOp) (x y : NValue) :
    formedBy (primEvent op x.erase y.erase).1.row = (primEffect D op x y).count := by
  cases op <;> cases x <;> cases y <;> try rfl
  · simp only [NValue.erase, primEvent, primEffect, compareQuote]; split <;> rfl
  · simp only [NValue.erase, primEvent, primEffect, shl_row]; split <;> rfl
  · simp only [NValue.erase, primEvent, primEffect, divmodQuote]
    split
    · rfl
    · split <;> rfl

theorem length_forms (D : Catalogue) (t : NValue) :
    formedBy (lengthEvent t.erase).1.row = (lengthEffect D t).count := by cases t <;> rfl

theorem get_forms (D : Catalogue) (t i : NValue) :
    formedBy (getEvent t.erase i.erase).1.row = (getEffect D t i).count := by
  cases t <;> cases i <;> try rfl
  rename_i a vs b n
  simp only [getEffect, NValue.erase, getEvent, eraseAll_eq, List.getElem?_map]
  cases vs[n]? <;> rfl

theorem event_forms {D : Catalogue} {op : Op} {vs : List NValue} {q : Quote} {e : Effect}
    (h : event D op vs = some (q, e)) : formedBy q.row = e.count := by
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
    formedBy q.row = e.count := by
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

/-- The counter is one more than the number of values that the rows of the committed events form; so neither a refused event nor one
that only selects or enters moves it. And each event formed as many values as its row says. -/
def Counted (n : Nat) (t : List NEvent) : Prop :=
  n = (t.map fun x => formedBy x.base.row).sum + 1 ∧ ∀ x ∈ t, x.act.made.length = formedBy x.base.row

def NNext.Counted : NNext Nat → Prop
  | .go c => Names.Counted c.names c.trace
  | .stop o => Names.Counted o.names o.trace

theorem counted_commit {σ s q ops e k b t} {n : Nat} (hf : formedBy q.row = e.count)
    (hg : ∀ a c, e = .go a c → a.made = []) (h : Counted n t) :
    (npay newRule σ s q ops e k b t n).Counted := by
  have hx : Counted (e.commit newRule n).2.2
      (⟨⟨s, visitOf s (t.map NEvent.base), q.row, q.work, q.cons⟩, ops, (e.commit newRule n).1⟩ :: t) := by
    obtain ⟨h1, h2⟩ := h
    have hm : (e.commit newRule n).1.made.length = e.count ∧ (e.commit newRule n).2.2 = n + e.count := by
      cases e with
      | go a c => exact ⟨by simp [Effect.commit, hg a c rfl, Effect.count], rfl⟩
      | form w => exact ⟨rfl, rfl⟩
      | divide q r => exact ⟨rfl, rfl⟩
    refine ⟨by rw [hm.2, List.map_cons, List.sum_cons, hf]; omega, ?_⟩
    intro y hy; rcases List.mem_cons.1 hy with rfl | hy
    · exact hm.1.trans hf.symm
    · exact h2 y hy
  unfold npay
  cases σ <;> dsimp only <;> (repeat' split) <;> first | exact h | exact hx

borrow "E3/LoomE3/Names/Count.lean" from counted_run until counter_counts

/-- THE COUNTER. At the end of a run the counter is 1 plus the number of values formed: the sum, over the committed events, of what
their rows form, 0, 1 or 3. -/
theorem counter_counts (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) :
    (newRun D P σ x k).names = ((newRun D P σ x k).trace.map fun x => formedBy x.base.row).sum + 1 :=
  (counted_run (D := D) (P := P) (σ := σ) (c := nstart D 1 x k) ⟨rfl, by simp [nstart]⟩).1

/-- Each event of a run formed as many values as its row says. -/
theorem event_forms_its_row (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) :
    ∀ e ∈ (newRun D P σ x k).trace, e.act.made.length = formedBy e.base.row :=
  (counted_run (D := D) (P := P) (σ := σ) (c := nstart D 1 x k) ⟨rfl, by simp [nstart]⟩).2

/-- Without a division by a positive number each event forms at most one value, and the counter is 1 plus the number of the events
of a forming row, as in edition 3. -/
theorem counter_counts_one (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair)
    (h : ∀ e ∈ (newRun D P σ x k).trace, formedBy e.base.row ≤ 1) :
    (newRun D P σ x k).names = (newRun D P σ x k).trace.countP (fun x => forms x.base.row) + 1 := by
  rw [counter_counts]
  congr 1
  generalize (newRun D P σ x k).trace = t at h
  induction t with
  | nil => rfl
  | cons e t ih =>
    have h1 := h e (List.mem_cons_self ..)
    rw [List.map_cons, List.sum_cons, List.countP_cons, ih fun e he => h e (List.mem_cons_of_mem _ he)]
    have : formedBy e.base.row = if forms e.base.row = true then 1 else 0 := by
      unfold forms; generalize formedBy e.base.row = n at h1 ⊢
      match n, h1 with
      | 0, _ | 1, _ => rfl
    omega

end LoomE4.Names
