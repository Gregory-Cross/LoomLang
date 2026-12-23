import LoomE3.Allowance
import LoomE3.Width
/-
A refused run beside the run with a larger allowance.
-/
namespace LoomE3

/-! ## A run only adds events -/

theorem step_trace_go {P σ c c'} (h : step P σ c = .go c') : c.trace <:+ c'.trace := by
  unfold step at h
  split at h
  · cases h; exact List.suffix_refl _
  · obtain ⟨_, _, rfl⟩ := pay_go h; exact List.suffix_cons _ _
  · cases h

theorem step_trace_stop {P σ c o} (h : step P σ c = .stop o) : c.trace <:+ o.trace := by
  unfold step at h
  split at h
  · cases h
  · unfold pay at h
    simp only at h
    cases σ <;> simp only at h
    all_goals
      repeat' split at h
      all_goals cases h
      all_goals first
        | exact List.suffix_refl _
        | exact List.suffix_cons _ _
  · cases h; exact List.suffix_refl _

theorem reach_trace {P σ c c'} (h : Reach P σ c c') : c.trace <:+ c'.trace := by
  induction h with
  | refl => exact List.suffix_refl _
  | step hs _ ih => exact (step_trace_go hs).trans ih

theorem ends_trace {P σ c o} (h : Ends P σ c o) : c.trace <:+ o.trace := by
  obtain ⟨c', hr, hs⟩ := h
  exact (reach_trace hr).trans (step_trace_stop hs)

/-! ## What the headers say about the construction is true -/

theorem Op.priced_range {op : Op} {vs : List Value} {q : Quote} {c : Control}
    (h : op.priced vs = some (q, c)) : q.lo ≤ q.cons ∧ q.cons ≤ q.hi := by
  unfold Op.priced at h
  split at h
  all_goals try (simp at h; done)
  all_goals
    simp only [Option.some.injEq, Prod.mk.injEq] at h
    obtain ⟨rfl, _⟩ := h
  · simp [callQuote, Quote.known]
  · simp [tupleQuote, Quote.known]
  · simp [caseQuote, Quote.known]
  · exact LoomE3.event_range _ _ _
  · unfold lengthEvent; split <;> simp [Quote.known]
  · unfold getEvent; split
    · split <;> simp [Quote.known]
    · simp [Quote.known]

theorem Op.event_range {op : Op} {vs : List Value} {q : Quote} {c : Control}
    (h : op.event vs = some (q, c)) : q.lo ≤ q.cons ∧ q.cons ≤ q.hi := by
  obtain ⟨_, h', _, hc, hl, hh⟩ := Op.event_priced h
  rw [hc, hl, hh]; exact Op.priced_range h'

theorem plan_range {P : Program} {c c' : Control} {k k' : List Frame} {s : Site} {q : Quote}
    (h : plan P c k = .pay s q c' k') : q.lo ≤ q.cons ∧ q.cons ≤ q.hi := by
  unfold plan at h
  split at h
  all_goals try (simp at h; done)
  · cases h; decide
  · split at h
    · cases h; decide
    · simp at h
  · cases h; decide
  · split at h
    · rename_i q' c'' ho
      cases h; exact Op.event_range ho
    · simp at h
  · split at h
    · simp at h
    · split at h
      · simp at h
      · split at h <;> simp at h
  · split at h <;> simp at h

/-- A refusal comes from an event at this very state, and records its request truly. -/
theorem cut_step {P σ c o r} (h : step P σ c = .stop o) (hr : o.result = .cut r) :
    ∃ s q c' k', plan P c.control c.stack = .pay s q c' k' ∧
      o.trace = c.trace ∧ o.bal = c.bal ∧
      r.site = s ∧ r.visit = visitOf s c.trace ∧ r.rows = q.row.ifRefused ∧ r.work = q.work ∧ r.operands = q.operands ∧
      r.before = c.bal ∧ r.lo ≤ q.cons ∧ q.cons ≤ r.hi ∧
      σ.hits s (visitOf s c.trace) .beforeQuote = false ∧
      (c.bal.W < q.work ∨ c.bal.C < q.cons) := by
  unfold step at h
  split at h
  · cases h
  · rename_i s q c' k' hp
    have hq := plan_range hp
    refine ⟨s, q, c', k', hp, ?_⟩
    unfold pay at h
    simp only at h
    split at h
    · cases σ <;> simp only at h <;> cases h <;> simp at hr
    · rename_i hb
      split at h
      · rename_i hw
        cases h; simp only [End.cut.injEq] at hr; subst hr
        exact ⟨rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, hq.1, hq.2, by simpa using hb, .inl hw⟩
      · split at h
        · rename_i hc
          cases h; simp only [End.cut.injEq] at hr; subst hr
          exact ⟨rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, Nat.le_refl _, Nat.le_refl _,
            by simpa using hb, .inr hc⟩
        · split at h
          · cases σ <;> simp only at h <;> cases h <;> simp at hr
          · split at h
            · cases σ <;> simp only at h <;> cases h <;> simp at hr
            · cases h
  · rename_i e hp
    cases h
    -- a refusal is never a plan
    exfalso
    simp only at hr; subst hr
    unfold plan at hp
    split at hp
    all_goals try (simp at hp; done)
    all_goals
      repeat' split at hp
      all_goals simp at hp

/-- THEOREM 3, second half. Let a run be refused, and take a larger allowance. The larger run passes
through the state in which the smaller one was refused, with the same control, the same waiting frames
and the same events, and only the balances larger. There it comes to the same event at the same visit,
and one of three things happens.
(a) It pays that event: the next event of its record has the site, visit and work of the refusal, one of the
    rows that the refusal left possible, and a construction within the bounds that the refusal recorded.
(b) It is refused at the same place too, with the same operands and the same work asked for.
(c) The schedule stops it there after the full hold. -/
theorem refused_agrees {P σ x k k' o o' r} (h : Runs P σ x k o) (hr : o.result = .cut r)
    (hk : k ≤ k') (h' : Runs P σ x k' o') :
    (∃ c d, Reach P σ (start x k) c ∧ step P σ c = .stop o ∧ Reach P σ (start x k') (c.up d)) ∧
    ((∃ e later, o'.trace = later ++ e :: o.trace ∧ e.site = r.site ∧ e.visit = r.visit ∧
        e.row ∈ r.rows ∧ e.work = r.work ∧ r.lo ≤ e.cons ∧ e.cons ≤ r.hi) ∨
     (∃ r', o'.result = .cut r' ∧ o'.trace = o.trace ∧ r'.site = r.site ∧ r'.visit = r.visit ∧
        r'.rows = r.rows ∧ r'.work = r.work ∧ r'.operands = r.operands) ∨
     (∃ i out, o'.result = .interrupted i out ∧ o'.trace = o.trace ∧ i.site = r.site ∧
        i.visit = r.visit ∧ i.after = .hold)) := by
  obtain ⟨d, rfl⟩ := Pair.exists_add hk
  obtain ⟨c, hreach, hstep⟩ := h
  have hup : Reach P σ (start x (k + d)) (c.up d) := reach_up d hreach
  refine ⟨⟨c, d, hreach, hstep, hup⟩, ?_⟩
  obtain ⟨s, q, c', k', hp, ht, _, h₁, h₂, h₃, h₄, hops, _, h₅, h₆, hb, _⟩ := cut_step hstep hr
  -- the larger run continues from `c.up d`
  have hends : Ends P σ (c.up d) o' := by
    rw [ends_iff, ← run_reach hup]; exact runs_iff.1 h'
  have hs : step P σ (c.up d) = pay σ s q c' k' (c.bal + d) c.trace := by
    unfold step; simp only [Config.up, hp]
  rw [h₁, h₂, h₃, h₄, hops, ht]
  cases hn : step P σ (c.up d) with
  | go c₁ =>
    left
    have hgo := hn
    rw [hs] at hn
    obtain ⟨_, _, rfl⟩ := pay_go hn
    have hrun := ends_iff.1 hends
    rw [run_go hgo] at hrun
    obtain ⟨later, hl⟩ := ends_trace (ends_iff.2 hrun)
    exact ⟨_, later, hl.symm, rfl, rfl, Row.mem_ifRefused _, rfl, h₅, h₆⟩
  | stop o₁ =>
    have : o₁ = o' := by rw [← ends_iff.1 hends, run_stop hn]
    subst this
    rw [hs] at hn
    unfold pay at hn
    simp only [hb] at hn
    rw [ite_eq_right (by simp)] at hn
    split at hn
    · cases hn; right; left; exact ⟨_, rfl, rfl, rfl, rfl, rfl, rfl, rfl⟩
    · split at hn
      · cases hn; right; left; exact ⟨_, rfl, rfl, rfl, rfl, rfl, rfl, rfl⟩
      · cases σ with
        | none => simp [Schedule.hits] at hn
        | some i =>
          simp only at hn
          split at hn
          · rename_i hh
            simp [Schedule.hits] at hh
            cases hn; right; right; exact ⟨_, _, rfl, rfl, hh.1, hh.2.1, rfl⟩
          · split at hn
            · cases hn; left
              exact ⟨_, [], rfl, rfl, rfl, Row.mem_ifRefused _, rfl, h₅, h₆⟩
            · cases hn

/-- With a larger allowance a run has all the events of the smaller one, in the same order, first. -/
theorem events_grow {P σ x k k' o o'} (h : Runs P σ x k o) (h' : Runs P σ x k' o') (hk : k ≤ k') :
    o.trace <:+ o'.trace := by
  cases hc : o.result.isCut with
  | false =>
    obtain ⟨o₂, h₂, _, ht⟩ := larger_allowance h hc hk
    obtain rfl := runs_unique h' h₂
    rw [ht]; exact List.suffix_refl _
  | true =>
    cases hr : o.result with
    | cut r =>
      obtain ⟨_, ⟨e, later, ht, _⟩ | ⟨_, _, ht, _⟩ | ⟨_, _, _, ht, _⟩⟩ := refused_agrees h hr hk h'
      · rw [ht]; exact ⟨later ++ [e], by simp⟩
      · rw [ht]; exact List.suffix_refl _
      · rw [ht]; exact List.suffix_refl _
    | _ => simp [hr, End.isCut] at hc

/-- For any two allowances, one of the two records of events begins with the other. -/
theorem events_comparable {P σ x k k' o o'} (h : Runs P σ x k o) (h' : Runs P σ x k' o') :
    o.trace <:+ o'.trace ∨ o'.trace <:+ o.trace := by
  have hs : Runs P σ x (k.sup k') (outcome P σ x (k.sup k')) := runs_iff.2 rfl
  exact List.suffix_or_suffix_of_suffix (events_grow h hs (Pair.le_sup_left ..))
    (events_grow h' hs (Pair.le_sup_right ..))

theorem total_append_le (l t : List Event) : total t ≤ total (l ++ t) := by
  induction l with
  | nil => exact ⟨Nat.le_refl _, Nat.le_refl _⟩
  | cons e l ih => exact ⟨Nat.le_trans ih.1 (Nat.le_add_right ..), Nat.le_trans ih.2 (Nat.le_add_right ..)⟩

/-- If the program has a price on this input, then a refused run has paid no more than that price in
each kind, and its allowance lies below the price in at least one kind. -/
theorem refused_below_price {P σ x k o r p} (h : Runs P σ x k o) (hr : o.result = .cut r)
    (hp : Price P σ x p) : total o.trace ≤ p ∧ (k.W < p.W ∨ k.C < p.C) := by
  constructor
  · obtain ⟨k₀, o₀, h₀, hf, rfl⟩ := hp
    have hs : Runs P σ x (k.sup k₀) (outcome P σ x (k.sup k₀)) := runs_iff.2 rfl
    obtain ⟨o₁, h₁, _, ht⟩ := larger_allowance h₀ (finished_not_cut hf) (Pair.le_sup_right k k₀)
    obtain rfl := runs_unique hs h₁
    obtain ⟨l, hl⟩ := events_grow h hs (Pair.le_sup_left ..)
    rw [← ht, ← hl]; exact total_append_le ..
  · apply Classical.byContradiction
    intro hn
    obtain ⟨o', h', hf⟩ := (finishes_iff_covers hp k).2 (by omega)
    obtain rfl := runs_unique h h'
    rw [hr] at hf; simp [End.finished] at hf

/-! ## What a program with a price does with every allowance -/

/-- If the program has a price on this input, a run is refused exactly if its allowance does not cover the price.
This holds for every schedule: where there is a price, the schedule stops no run. -/
theorem cut_iff_short {P σ x p k o} (hp : Price P σ x p) (h : Runs P σ x k o) :
    o.result.isCut = true ↔ ¬ p ≤ k := by
  constructor
  · intro hc hk
    obtain ⟨o', h', hf⟩ := (finishes_iff_covers hp k).2 hk
    obtain rfl := runs_unique h h'
    rw [finished_not_cut hf] at hc; cases hc
  · intro hk
    cases hc : o.result.isCut with
    | true => rfl
    | false =>
      exfalso
      obtain ⟨o₁, h₁, hr₁, _⟩ := larger_allowance h hc (Pair.le_sup_left k p)
      obtain ⟨o₂, h₂, hf₂⟩ := (finishes_iff_covers hp (k.sup p)).2 (Pair.le_sup_right k p)
      obtain rfl := runs_unique h₁ h₂
      rw [hr₁] at hf₂
      exact hk ((finishes_iff_covers hp k).1 ⟨o, h, hf₂⟩)

/-- The kind that a refusal names was short at the event refused. -/
theorem cut_step_axis {P σ c o r} (h : step P σ c = .stop o) (hr : o.result = .cut r) :
    (r.axis = .work ∧ o.bal.W < r.work) ∨ (r.axis = .construction ∧ o.bal.C < r.lo) := by
  obtain ⟨s, q, c', k', hp, rest⟩ := cut_step h hr
  clear rest
  unfold step at h
  rw [hp] at h
  unfold pay at h
  simp only at h
  repeat' split at h
  all_goals cases h
  all_goals simp only [End.cut.injEq, reduceCtorEq] at hr
  all_goals subst hr
  · rename_i hw; exact .inl ⟨rfl, hw⟩
  · rename_i hc; exact .inr ⟨rfl, hc⟩

/-- The kind that a refusal names is one in which the allowance lies below the price. If it lies below in both, nothing
is said about which of them is named. -/
theorem cut_axis {P σ x p k o r} (hp : Price P σ x p) (h : Runs P σ x k o) (hr : o.result = .cut r) :
    (r.axis = .work ∧ k.W < p.W) ∨ (r.axis = .construction ∧ k.C < p.C) := by
  have ha := account h
  obtain ⟨o', h', hf⟩ := (finishes_iff_covers hp (k.sup p)).2 (Pair.le_sup_right k p)
  obtain rfl := price_unique hp ⟨_, o', h', hf, rfl⟩
  obtain ⟨⟨c, _, _, hs, _⟩, ⟨e, later, ht, _, _, _, hw, hlo, _⟩ | ⟨r', hr', _⟩ | ⟨i, out, hi, _⟩⟩ :=
    refused_agrees h hr (Pair.le_sup_left k (total o'.trace)) h'
  · obtain ⟨h₁, h₂⟩ := total_append_le later (e :: o.trace)
    rw [← ht] at h₁ h₂
    simp only [total] at h₁ h₂
    rcases cut_step_axis hs hr with ⟨hx, hb⟩ | ⟨hx, hb⟩
    · exact .inl ⟨hx, by omega⟩
    · exact .inr ⟨hx, by omega⟩
  · rw [hr'] at hf; cases hf
  · rw [hi] at hf; cases hf

/-- Every price has a unit of work in it, that of the entry. -/
theorem price_work_pos {P σ x p} (hp : Price P σ x p) : 1 ≤ p.W := by
  obtain ⟨o, h, hf⟩ := (finishes_iff_covers hp p).2 ⟨Nat.le_refl _, Nat.le_refl _⟩
  apply Classical.byContradiction
  intro h0
  have hs : ∃ o', step P σ (start x p) = .stop o' ∧ o'.result.finished = false := by
    simp only [step, start, plan, pay, entryQuote, Quote.known]
    have hw : p.W < 1 := by omega
    cases σ with
    | none => simp only [Schedule.hits, hw]; exact ⟨_, rfl, rfl⟩
    | some i =>
      simp only [hw, ite_true]
      split <;> exact ⟨_, rfl, rfl⟩
  obtain ⟨o', hs, hf'⟩ := hs
  obtain rfl := runs_unique h ⟨_, .refl _, hs⟩
  rw [hf] at hf'; cases hf'

/-- What a program does on one input under one schedule, for every allowance k: there is exactly one outcome. If k
covers p in both kinds, the run ends with e, its events cost p together, and k − p is left. Otherwise it is refused, for a
kind in which k lies below p. If e is a return or a failure, p is the price (`Behaves.price`).
Not every run can be described so. An interruption under the hold can't: what it needs is more than what it pays. And
the text allows for e also `malformed` or an interruption, which have no price. Whether the edition lets the program and
the input in is not said here; `Solves` in Rules.lean says it. -/
def Behaves (P : Program) (σ : Schedule) (x : Value) (e : End) (p : Pair) : Prop :=
  ∀ k, ∃ o, Runs P σ x k o ∧ (∀ o', Runs P σ x k o' → o' = o) ∧
    (p ≤ k → o.result = e ∧ total o.trace = p ∧ k = p + o.bal) ∧
    (¬ p ≤ k → ∃ r, o.result = .cut r ∧
      ((r.axis = .work ∧ k.W < p.W) ∨ (r.axis = .construction ∧ k.C < p.C)))

/-- It is enough to know the price, and the end of the runs whose allowance covers it. -/
theorem behaves_of_price {P σ x e p} (h : Price P σ x p ∧
    ∀ k o, Runs P σ x k o → p ≤ k → o.result = e ∧ total o.trace = p) : Behaves P σ x e p := by
  intro k
  obtain ⟨o, ho, hu⟩ := run_exactly_one P σ x k
  refine ⟨o, ho, hu, fun hk => ?_, fun hk => ?_⟩
  · obtain ⟨hr, ht⟩ := h.2 k o ho hk
    have ha := account ho
    rw [ht] at ha
    exact ⟨hr, ht, Pair.ext' ha.1 ha.2⟩
  · have hc := (cut_iff_short h.1 ho).2 hk
    cases hr : o.result with
    | cut r => exact ⟨r, rfl, cut_axis h.1 ho hr⟩
    | _ => rw [hr] at hc; cases hc

/-- It is enough to know one run that finished. -/
theorem behaves_of_finished {P σ x k o} (h : Runs P σ x k o) (hf : o.result.finished = true) :
    Behaves P σ x o.result (total o.trace) := by
  have hp : Price P σ x (total o.trace) := ⟨k, o, h, hf, rfl⟩
  refine behaves_of_price ⟨hp, fun k' o' h' hk => ?_⟩
  obtain ⟨o₁, h₁, hf₁⟩ := (finishes_iff_covers hp k').2 hk
  obtain rfl := runs_unique h' h₁
  exact ⟨(price_independent h' h hf₁ hf).1, (price_independent h' h hf₁ hf).2.2⟩

/-- The same said of the computed outcome, so without "there is" and "exactly one". A change of `Behaves` that changes its
meaning breaks this. -/
theorem behaves_iff {P σ x e p} : Behaves P σ x e p ↔ ∀ k,
    (p ≤ k → (outcome P σ x k).result = e ∧ total (outcome P σ x k).trace = p ∧ k = p + (outcome P σ x k).bal) ∧
    (¬ p ≤ k → ∃ r, (outcome P σ x k).result = .cut r ∧
      ((r.axis = .work ∧ k.W < p.W) ∨ (r.axis = .construction ∧ k.C < p.C))) := by
  constructor
  · intro h k
    obtain ⟨o, ho, _, h'⟩ := h k
    obtain rfl := runs_iff.1 ho
    exact h'
  · intro h k
    exact ⟨_, runs_iff.2 rfl, fun _ h' => (runs_iff.1 h').symm, h k⟩

theorem Behaves.price {P σ x e p} (h : Behaves P σ x e p) (hf : e.finished = true := by rfl) : Price P σ x p := by
  obtain ⟨o, ho, _, h₁, _⟩ := h p
  obtain ⟨hr, ht, _⟩ := h₁ ⟨Nat.le_refl _, Nat.le_refl _⟩
  exact ⟨p, o, ho, by rw [hr]; exact hf, ht⟩

/-- A program finishes in one way at one price on one input. So one computed run refutes a wrong claim. -/
theorem Behaves.unique {P σ x e e' p p'} (h : Behaves P σ x e p) (h' : Behaves P σ x e' p')
    (hf : e.finished = true := by rfl) (hf' : e'.finished = true := by rfl) : e = e' ∧ p = p' := by
  obtain rfl := price_unique (h.price hf) (h'.price hf')
  obtain ⟨o, ho, _, h₁, _⟩ := h p
  obtain ⟨o', ho', _, h₁', _⟩ := h' p
  obtain rfl := runs_unique ho ho'
  have hp : p ≤ p := ⟨Nat.le_refl _, Nat.le_refl _⟩
  exact ⟨by rw [← (h₁ hp).1, (h₁' hp).1], rfl⟩

/-- One unit of work below the price the run is refused for want of work. -/
theorem Behaves.one_work_less {P σ x e p o} (h : Behaves P σ x e p) (ho : Runs P σ x ⟨p.W - 1, p.C⟩ o)
    (hf : e.finished = true := by rfl) : ∃ r, o.result = .cut r ∧ r.axis = .work := by
  have hpos := price_work_pos (h.price hf)
  obtain ⟨o', _, hu, _, h₂⟩ := h ⟨p.W - 1, p.C⟩
  obtain rfl := hu o ho
  obtain ⟨r, hr, ⟨hx, _⟩ | ⟨_, hc⟩⟩ := h₂ (fun hk => by have : p.W ≤ p.W - 1 := hk.1; omega)
  · exact ⟨r, hr, hx⟩
  · exact absurd hc (Nat.lt_irrefl _)

/-- One unit of construction below a price that has one, it is refused for want of construction. -/
theorem Behaves.one_construction_less {P σ x e p o} (h : Behaves P σ x e p) (hpos : 0 < p.C)
    (ho : Runs P σ x ⟨p.W, p.C - 1⟩ o) : ∃ r, o.result = .cut r ∧ r.axis = .construction := by
  obtain ⟨o', _, hu, _, h₂⟩ := h ⟨p.W, p.C - 1⟩
  obtain rfl := hu o ho
  obtain ⟨r, hr, ⟨_, hc⟩ | ⟨hx, _⟩⟩ := h₂ (fun hk => by have : p.C ≤ p.C - 1 := hk.2; omega)
  · exact absurd hc (Nat.lt_irrefl _)
  · exact ⟨r, hr, hx⟩

/-- A refused `get` does not tell its route: on a tuple and a natural, the request and the rows left possible
are the same whatever the length of the tuple, so whether the position is inside or not. -/
theorem get_route_hidden (vs ws : List Value) (i : Nat) :
    let q := (getEvent (.tuple vs) (.nat i)).1
    let q' := (getEvent (.tuple ws) (.nat i)).1
    q.row.ifRefused = q'.row.ifRefused ∧ q.work = q'.work ∧ q.cons = q'.cons ∧ q.lo = q'.lo ∧ q.hi = q'.hi := by
  simp only [getEvent]
  cases vs[i]? <;> cases ws[i]? <;> simp [Quote.known, Row.ifRefused, Value.h] <;> omega

end LoomE3
