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
    rw [← ht, ← hl]
    induction l with
    | nil => exact ⟨Nat.le_refl _, Nat.le_refl _⟩
    | cons e l ih =>
      have : total o.trace ≤ total (l ++ o.trace) := by
        clear ih hl
        induction l with
        | nil => exact ⟨Nat.le_refl _, Nat.le_refl _⟩
        | cons e l ih =>
          exact ⟨Nat.le_trans ih.1 (Nat.le_add_right ..), Nat.le_trans ih.2 (Nat.le_add_right ..)⟩
      exact ⟨Nat.le_trans this.1 (Nat.le_add_right ..), Nat.le_trans this.2 (Nat.le_add_right ..)⟩
  · apply Classical.byContradiction
    intro hn
    obtain ⟨o', h', hf⟩ := (finishes_iff_covers hp k).2 (by omega)
    obtain rfl := runs_unique h h'
    rw [hr] at hf; simp [End.finished] at hf

/-- A refused `get` does not tell its route: on a tuple and a natural, the request and the rows left possible
are the same whatever the length of the tuple, so whether the position is inside or not. -/
theorem get_route_hidden (vs ws : List Value) (i : Nat) :
    let q := (getEvent (.tuple vs) (.nat i)).1
    let q' := (getEvent (.tuple ws) (.nat i)).1
    q.row.ifRefused = q'.row.ifRefused ∧ q.work = q'.work ∧ q.cons = q'.cons ∧ q.lo = q'.lo ∧ q.hi = q'.hi := by
  simp only [getEvent]
  cases vs[i]? <;> cases ws[i]? <;> simp [Quote.known, Row.ifRefused, Value.h] <;> omega

end LoomE3
