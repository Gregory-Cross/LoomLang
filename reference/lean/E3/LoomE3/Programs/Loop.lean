import LoomE3.Rules
/-
A loop by a call in last place: its answer, its exact price, and where it ends when the allowance is too small.

A *turn* is one stay in the body of the loop. It begins when the body begins in some environment, and it ends when the
body begins again in the next one, or with an answer. The call stands in last place if nothing new waits then: the frames
are those with which the turn began. `Passes` says this of the run, so it needs no look at the written form.
-/
namespace LoomE3

/-- With p in the balances beside any b, the run comes from e in env to e' in env', the same frames waiting, and b is left. -/
def Passes (P : Program) (env : List Value) (e : Expr) (env' : List Value) (e' : Expr) (p : Pair) : Prop :=
  ∀ k b t, ∃ t', Reach P none ⟨.eval env e, k, b + p, t⟩ ⟨.eval env' e', k, b, t'⟩

/-! ## One turn is put together from these -/

theorem Passes.trans {P env e env' e' env'' e'' p q} (h : Passes P env e env' e' p) (h' : Passes P env' e' env'' e'' q) :
    Passes P env e env'' e'' (p + q) := by
  intro k r t
  rw [Pair.split]
  obtain ⟨t₁, h₁⟩ := h k (r + q) t
  obtain ⟨t₂, h₂⟩ := h' k r t₁
  exact ⟨t₂, h₁.trans h₂⟩

theorem Passes.computes {P env e env' e' v p q} (h : Passes P env e env' e' p) (h' : Computes P env' e' v q) :
    Computes P env e v (p + q) := by
  intro k r t
  rw [Pair.split]
  obtain ⟨t₁, h₁⟩ := h k (r + q) t
  obtain ⟨t₂, h₂⟩ := h' k r t₁
  exact ⟨t₂, h₁.trans h₂⟩

/-- Into the body of a let. -/
theorem passes_let {P env s a b v p} (ha : Computes P env a v p) : Passes P env (.letIn s a b) (v :: env) b p := by
  intro k r t
  obtain ⟨t₁, h₁⟩ := ha (.letBody env b :: k) r t
  exact ⟨t₁, reach_move rfl (h₁.trans (reach_move rfl (.refl _)))⟩

/-- Into the branch or the else that is selected. -/
theorem passes_caseOf {P env s e c arms els v env' e' p} (h : Computes P env e v p)
    (ha : analyse env c arms els v = some (.eval env' e')) : Passes P env (.caseOf s e c arms els) env' e' p := by
  intro k r t
  obtain ⟨t₁, h₁⟩ := h (.arms env c arms els :: k) r t
  exact ⟨t₁, reach_move rfl (h₁.trans (reach_move (by simp only [plan, ha]) (.refl _)))⟩

/-- Into the body of the definition that is called. -/
theorem passes_call {P env s f es vs d e p} (hs : Obtains P env es vs p) (hd : P.defs[f]? = some d)
    (hb : d.body = .plain e) : Passes P env (.call s f es) vs e (p + callQuote.price) := by
  intro k r t
  obtain ⟨t₁, h₁⟩ := obtains_event (s := s) (op := .call f) hs rfl k r t
  exact ⟨t₁, reach_move rfl (h₁.trans (reach_move (by simp only [plan, hd, hb]) (.refl _)))⟩

/-- Into the body of the first rule that matches. -/
theorem passes_call_ruled {P env s f es vs d rs bs e p} (hs : Obtains P env es vs p) (hd : P.defs[f]? = some d)
    (hb : d.body = .ruled rs) (hm : firstMatch rs vs = some (bs, e)) :
    Passes P env (.call s f es) bs e (p + callQuote.price) := by
  intro k r t
  obtain ⟨t₁, h₁⟩ := obtains_event (s := s) (op := .call f) hs rfl k r t
  exact ⟨t₁, reach_move rfl (h₁.trans (reach_move (by simp only [plan, hd, hb, hm]) (.refl _)))⟩

/-! ## The loop -/

/-- c 0 + … + c (n − 1). -/
def upTo (c : Nat → Pair) : Nat → Pair
  | 0 => ⟨0, 0⟩
  | n + 1 => upTo c n + c n

/-- n turns one after the other. `env j` is the environment with which turn j begins, counted from 0. -/
theorem turns {P e} {env : Nat → List Value} {cost : Nat → Pair} : ∀ {n},
    (∀ j, j < n → Passes P (env j) e (env (j + 1)) e (cost j)) → Passes P (env 0) e (env n) e (upTo cost n)
  | 0, _ => fun _ _ t => ⟨t, .refl _⟩
  | n + 1, h => (turns fun j hj => h j (by omega)).trans (h n (by omega))

/-- THE LOOP. If each of the turns 0, …, n − 1 leads into the next at the price `cost j`, and the body gives v at the price
q in the environment that turn n finds, then the loop gives v, and its price is the sum of all these. The number n depends
on the data as the user says; nothing else is asked, since each turn is proved by itself and no turn speaks of the rest. -/
theorem loop {P e v q} {env : Nat → List Value} {cost : Nat → Pair} {n : Nat}
    (turn : ∀ j, j < n → Passes P (env j) e (env (j + 1)) e (cost j)) (last : Computes P (env n) e v q) :
    Computes P (env 0) e v (upTo cost n + q) := (turns turn).computes last

/-! ## Where it ends when the allowance is too small -/

/-- Take away a from the allowance of a run that came from c to d. It still comes there, or it is refused on the way. -/
theorem reach_or_cut {P a c₀ d} (h : Reach P none c₀ d) : ∀ {c : Config}, c₀ = c.up a →
    (∃ d', Reach P none c d' ∧ d = d'.up a) ∨ ∃ o r, Ends P none c o ∧ o.result = .cut r ∧ o.trace <:+ d.trace := by
  induction h with
  | refl => rintro c rfl; exact .inl ⟨c, .refl _, rfl⟩
  | step hs hr ih =>
    rintro c rfl
    cases hc : step P none c with
    | go c' =>
      rw [step_up_go a hc] at hs
      cases hs
      rcases ih rfl with ⟨d', h₁, h₂⟩ | ⟨o, r, ⟨c₂, h₁, h₂⟩, h₃⟩
      · exact .inl ⟨d', .step hc h₁, h₂⟩
      · exact .inr ⟨o, r, ⟨c₂, .step hc h₁, h₂⟩, h₃⟩
    | stop o =>
      cases ho : o.result with
      | cut r =>
        obtain ⟨_, _, _, _, _, ht, _⟩ := cut_step hc ho
        exact .inr ⟨o, r, ⟨c, .refl _, hc⟩, ho, by rw [ht]; exact (reach_trace (.step hs hr) : (c.up a).trace <:+ _)⟩
      | _ => rw [step_up_stop a hc (by rw [ho]; rfl)] at hs; cases hs

/-- A way that costs p, begun with an allowance that doesn't cover p, is refused before its end: the events paid on it cost
some q within p in both kinds, and less than p in one. `Passes` and `Computes` are such ways. -/
theorem cut_on_the_way {P c d p a} (h : ∀ k b t, ∃ t', Reach P none ⟨c, k, b + p, t⟩ ⟨d, k, b, t'⟩) (ha : ¬ p ≤ a)
    (k : List Frame) (t : List Event) :
    ∃ o r q, Ends P none ⟨c, k, a, t⟩ o ∧ o.result = .cut r ∧ total o.trace = total t + q ∧ q ≤ p ∧ ¬ p ≤ q := by
  obtain ⟨b, hb⟩ := Pair.exists_add (Pair.le_sup_right a p)
  obtain ⟨x, hx⟩ := Pair.exists_add (Pair.le_sup_left a p)
  obtain ⟨t', hr⟩ := h k b t
  have he : b + p = a + x := by rw [Pair.add_comm', ← hb, hx]
  have hw := congrArg Pair.W he
  have hc := congrArg Pair.C he
  simp only [Pair.add_W, Pair.add_C] at hw hc
  have acc := reach_account hr
  rcases reach_or_cut (a := x) (c := ⟨c, k, a, t⟩) hr (by rw [he]; rfl) with ⟨d', h₁, h₂⟩ | ⟨o, r, h₁, h₂, h₃⟩
  · have hd := congrArg Config.bal h₂
    simp only [Config.up] at hd
    subst hd
    simp only [Pair.add_W, Pair.add_C] at hw hc
    exact absurd ⟨by omega, by omega⟩ ha
  · have ao := ends_account h₁
    obtain ⟨l, hl⟩ := h₃
    obtain ⟨m, hm⟩ := ends_trace h₁
    obtain ⟨u₁, u₂⟩ := total_append_le m t
    obtain ⟨l₁, l₂⟩ := total_append_le l o.trace
    simp only at hm hl acc ao
    rw [hm] at u₁ u₂
    rw [hl] at l₁ l₂
    have ao₁ := congrArg Pair.W ao
    have ao₂ := congrArg Pair.C ao
    have ac₁ := congrArg Pair.W acc
    have ac₂ := congrArg Pair.C acc
    simp only [Pair.add_W, Pair.add_C] at ao₁ ao₂ ac₁ ac₂
    refine ⟨o, r, ⟨(total o.trace).W - (total t).W, (total o.trace).C - (total t).C⟩, h₁, h₂,
      Pair.ext' (by simp only [Pair.add_W]; omega) (by simp only [Pair.add_C]; omega),
      ⟨by simp only; omega, by simp only; omega⟩, fun hq => ha ?_⟩
    obtain ⟨q₁, q₂⟩ := hq
    simp only at q₁ q₂
    exact ⟨by omega, by omega⟩

/-- The same after a part of the way that is paid: c to d at the price p, then d to d' at the price p'. -/
theorem cut_after {P c d d' p p' a} (h : ∀ k b t, ∃ t', Reach P none ⟨c, k, b + p, t⟩ ⟨d, k, b, t'⟩)
    (h' : ∀ k b t, ∃ t', Reach P none ⟨d, k, b + p', t⟩ ⟨d', k, b, t'⟩) (ha : p ≤ a) (ha' : ¬ p + p' ≤ a)
    (k : List Frame) (t : List Event) :
    ∃ t' b o r q, a = p + b ∧ Reach P none ⟨c, k, a, t⟩ ⟨d, k, b, t'⟩ ∧ Ends P none ⟨d, k, b, t'⟩ o ∧ o.result = .cut r ∧
      total o.trace = total t + p + q ∧ q ≤ p' ∧ ¬ p' ≤ q := by
  obtain ⟨b, rfl⟩ := Pair.exists_add ha
  obtain ⟨t', hr⟩ := h k b t
  have hb : ¬ p' ≤ b := fun ⟨h₁, h₂⟩ => ha' ⟨by simp only [Pair.add_W]; omega, by simp only [Pair.add_C]; omega⟩
  obtain ⟨o, r, q, h₁, h₂, h₃, h₄, h₅⟩ := cut_on_the_way h' hb k t'
  have acc := reach_account hr
  have ac₁ := congrArg Pair.W acc
  have ac₂ := congrArg Pair.C acc
  simp only [Pair.add_W, Pair.add_C] at ac₁ ac₂
  refine ⟨t', b, o, r, q, rfl, by rw [Pair.add_comm']; exact hr, h₁, h₂, ?_, h₄, h₅⟩
  rw [h₃]
  exact Pair.ext' (by simp only [Pair.add_W]; omega) (by simp only [Pair.add_C]; omega)

/-- WHERE IT ENDS, for an allowance given at the start of the body. One that covers the first j turns and not the turn
after them is refused in turn j: the run comes to the start of turn j with what is left, pays a part of it that costs q,
and ends there. -/
theorem loop_cut {P e} {env : Nat → List Value} {cost : Nat → Pair} {n j : Nat} {a : Pair}
    (turn : ∀ j, j < n → Passes P (env j) e (env (j + 1)) e (cost j)) (hj : j < n) (h : upTo cost j ≤ a)
    (h' : ¬ upTo cost (j + 1) ≤ a) (k : List Frame) (t : List Event) :
    ∃ t' b o r q, a = upTo cost j + b ∧ Reach P none ⟨.eval (env 0) e, k, a, t⟩ ⟨.eval (env j) e, k, b, t'⟩ ∧
      Ends P none ⟨.eval (env j) e, k, b, t'⟩ o ∧ o.result = .cut r ∧
      total o.trace = total t + upTo cost j + q ∧ q ≤ cost j ∧ ¬ cost j ≤ q :=
  cut_after (turns fun i hi => turn i (by omega)) (turn j hj) h h' k t

/-- One that covers all n turns and not the rest, again given at the start of the body, is refused in the last stay there. -/
theorem loop_cut_last {P e v p} {env : Nat → List Value} {cost : Nat → Pair} {n : Nat} {a : Pair}
    (turn : ∀ j, j < n → Passes P (env j) e (env (j + 1)) e (cost j)) (last : Computes P (env n) e v p)
    (h : upTo cost n ≤ a) (h' : ¬ upTo cost n + p ≤ a) (k : List Frame) (t : List Event) :
    ∃ t' b o r q, a = upTo cost n + b ∧ Reach P none ⟨.eval (env 0) e, k, a, t⟩ ⟨.eval (env n) e, k, b, t'⟩ ∧
      Ends P none ⟨.eval (env n) e, k, b, t'⟩ o ∧ o.result = .cut r ∧
      total o.trace = total t + upTo cost n + q ∧ q ≤ p ∧ ¬ p ≤ q := cut_after (turns turn) last h h' k t

/-- One of the two holds of every allowance, given at the start of the body, that doesn't cover the whole price. -/
theorem which_turn {cost : Nat → Pair} {n : Nat} {p a : Pair} (h : ¬ upTo cost n + p ≤ a) :
    (∃ j, j < n ∧ upTo cost j ≤ a ∧ ¬ upTo cost (j + 1) ≤ a) ∨ (upTo cost n ≤ a ∧ ¬ upTo cost n + p ≤ a) := by
  by_cases hn : upTo cost n ≤ a
  · exact .inr ⟨hn, h⟩
  · left
    clear h
    induction n with
    | zero => exact absurd ⟨Nat.zero_le _, Nat.zero_le _⟩ hn
    | succ n ih =>
      by_cases hm : upTo cost n ≤ a
      · exact ⟨n, by omega, hm, hn⟩
      · obtain ⟨j, hj, h⟩ := ih hm
        exact ⟨j, by omega, h⟩

/-- From the input to the start of the loop: the unit of work of the entry, then p₀. -/
theorem way_in {P : Program} {x : Value} {d : Def} {e₀ e : Expr} {p₀ : Pair} {env : List Value}
    (hd : P.defs[P.entry]? = some d) (hb : d.body = .plain e₀) (head : Passes P [x] e₀ env e p₀) (k : List Frame) (b : Pair)
    (t : List Event) :
    ∃ t', Reach P none ⟨.enter x, k, b + (entryQuote.price + p₀), t⟩ ⟨.eval env e, k, b, t'⟩ := by
  rw [Pair.split]
  obtain ⟨t₁, h₁⟩ := reach_paid (P := P) (c := .enter x) (k := k) (b := b + p₀) (t := t)
    (s := P.entrySite) (q := entryQuote) (c' := .transfer P.entry [x]) (k' := k) rfl
  obtain ⟨t₂, h₂⟩ := head k b t₁
  exact ⟨t₂, h₁.trans (reach_move (by simp only [plan, hd, hb]) h₂)⟩

/-- `loop_cut` for a run of a whole program, whose entry reaches the loop at the price p₀ after its own unit of work. It speaks
only of an allowance that pays this way in and the first j turns, and not turn j after them, with j < n. Refusals on the way
in and in the last stay are not in it. -/
theorem program_loop_cut {P : Program} {x : Value} {d : Def} {e₀ e : Expr} {p₀ : Pair} {env : Nat → List Value}
    {cost : Nat → Pair} {n j : Nat} {k : Pair} {o : Outcome} (hd : P.defs[P.entry]? = some d) (hb : d.body = .plain e₀)
    (head : Passes P [x] e₀ (env 0) e p₀) (turn : ∀ j, j < n → Passes P (env j) e (env (j + 1)) e (cost j)) (hj : j < n)
    (h : entryQuote.price + p₀ + upTo cost j ≤ k) (h' : ¬ entryQuote.price + p₀ + upTo cost (j + 1) ≤ k)
    (ho : Runs P none x k o) :
    ∃ t' b r q, k = entryQuote.price + p₀ + upTo cost j + b ∧
      Reach P none (start x k) ⟨.eval (env j) e, [], b, t'⟩ ∧ o.result = .cut r ∧
      total o.trace = entryQuote.price + p₀ + upTo cost j + q ∧ q ≤ cost j ∧ ¬ cost j ≤ q := by
  have ⟨h₁, h₂⟩ := h
  simp only [Pair.add_W, Pair.add_C] at h₁ h₂
  have hle : upTo cost j ≤ ⟨k.W - (entryQuote.price + p₀).W, k.C - (entryQuote.price + p₀).C⟩ := by
    constructor <;> simp only [Pair.add_W, Pair.add_C] <;> omega
  have hk : k = ⟨k.W - (entryQuote.price + p₀).W, k.C - (entryQuote.price + p₀).C⟩ + (entryQuote.price + p₀) :=
    Pair.ext' (by simp only [Pair.add_W]; omega) (by simp only [Pair.add_C]; omega)
  obtain ⟨t₀, h₀⟩ := way_in hd hb head [] ⟨k.W - (entryQuote.price + p₀).W, k.C - (entryQuote.price + p₀).C⟩ []
  rw [← hk] at h₀
  obtain ⟨t', b, o', r, q, h₃, h₄, ⟨c, h₅, h₆⟩, h₇, h₈, h₉, h₁₀⟩ := loop_cut turn hj hle
    (fun hx => h' (by
      obtain ⟨x₁, x₂⟩ := hx
      constructor <;> simp only [Pair.add_W, Pair.add_C] at * <;> omega)) [] t₀
  obtain rfl := runs_unique ho ⟨c, (h₀.trans h₄).trans h₅, h₆⟩
  have acc := reach_account h₀
  have b₁ := congrArg Pair.W h₃
  have b₂ := congrArg Pair.C h₃
  have ac₁ := congrArg Pair.W acc
  have ac₂ := congrArg Pair.C acc
  simp only [total, Pair.add_W, Pair.add_C] at ac₁ ac₂ b₁ b₂
  refine ⟨t', b, r, q, ?_, h₀.trans h₄, h₇, ?_, h₉, h₁₀⟩
  · exact Pair.ext' (by simp only [Pair.add_W]; omega) (by simp only [Pair.add_C]; omega)
  · rw [h₈]
    exact Pair.ext' (by simp only [Pair.add_W]; omega) (by simp only [Pair.add_C]; omega)

/-- The very event. Let one run be refused and another finish, on one input. The events of the first are the longest
beginning of the events of the second that its allowance covers, and the event after them is the one refused. -/
theorem first_unpaid {P σ x k k' o o' r} (h : Runs P σ x k o) (hr : o.result = .cut r) (h' : Runs P σ x k' o')
    (hf : o'.result.finished = true) :
    ∃ e later, o'.trace = later ++ e :: o.trace ∧ total o.trace ≤ k ∧ ¬ total (e :: o.trace) ≤ k ∧
      e.site = r.site ∧ e.visit = r.visit ∧ e.work = r.work ∧ e.row ∈ r.rows := by
  obtain ⟨o₂, h₂, hr₂, ht₂⟩ := larger_allowance h' (finished_not_cut hf) (Pair.le_sup_right k k')
  have ha := account h
  obtain ⟨_, ⟨e, later, ht, h₃, h₄, h₅, h₆, h₇, _⟩ | ⟨r', hc, _⟩ | ⟨i, out, hi, _⟩⟩ :=
    refused_agrees h hr (Pair.le_sup_left k k') h₂
  · obtain ⟨c, _, hs⟩ := h
    refine ⟨e, later, by rw [← ht₂, ht], ⟨by omega, by omega⟩, fun ⟨hw, hk⟩ => ?_, h₃, h₄, h₆, h₅⟩
    simp only [total] at hw hk
    rcases cut_step_axis hs hr with ⟨_, hx⟩ | ⟨_, hx⟩ <;> omega
  · rw [← hr₂, hc] at hf; cases hf
  · rw [← hr₂, hi] at hf; cases hf

/-! ## What the loop refuses -/

/-- An expression has one answer and one price in an environment. -/
theorem Computes.unique {P env e v v' p p'} (h : Computes P env e v p) (h' : Computes P env e v' p') : v = v' ∧ p = p' := by
  obtain ⟨t, h₁⟩ := h [] p' []
  obtain ⟨t', h₂⟩ := h' [] p []
  rw [Pair.add_comm'] at h₂
  have e₁ := ends_iff.1 ⟨_, h₁, rfl⟩
  rw [ends_iff.1 ⟨_, h₂, rfl⟩] at e₁
  simp only [Outcome.mk.injEq, End.returned.injEq] at e₁
  exact ⟨e₁.1.symm, e₁.2.1⟩

/-- What lies on the way to an answer costs no more than the answer. -/
theorem Passes.price_le {P env e env' e' v p q} (h : Passes P env e env' e' p) (hc : Computes P env e v q) : p ≤ q :=
  Classical.byContradiction fun hn => by
    obtain ⟨o, r, _, h₁, h₂, _⟩ := cut_on_the_way h hn [] []
    obtain ⟨t', h₃⟩ := hc [] ⟨0, 0⟩ []
    have hq : (⟨0, 0⟩ + q : Pair) = q := Pair.ext' (Nat.zero_add _) (Nat.zero_add _)
    rw [hq] at h₃
    have := ends_iff.1 h₁
    rw [ends_iff.1 ⟨_, h₃, rfl⟩] at this
    subst this
    cases h₂

theorem upTo_work {c : Nat → Pair} (h : ∀ j, 1 ≤ (c j).W) (n : Nat) : n ≤ (upTo c n).W := by
  induction n with
  | zero => exact Nat.le_refl _
  | succ n ih => have := h n; simp only [upTo, Pair.add_W]; omega

/-- If for every j turn j leads into the next one and costs work, the loop has no answer, at whatever price. That the index
stays the same is not enough for this: something else may count down. The version `noStep` in `TupleSumLoop.lean` has such
turns for every j on every tuple with a field. -/
theorem endless {P e} {env : Nat → List Value} {cost : Nat → Pair}
    (turn : ∀ j, Passes P (env j) e (env (j + 1)) e (cost j)) (hw : ∀ j, 1 ≤ (cost j).W) (v : Value) (q : Pair) :
    ¬ Computes P (env 0) e v q := fun hc => by
  have := ((turns (n := q.W + 1) fun j _ => turn j).price_le hc).1
  have := upTo_work hw (q.W + 1)
  omega

/-- The program with such a loop is refused with every allowance. -/
theorem program_endless {P : Program} {x : Value} {d : Def} {e₀ e : Expr} {p₀ : Pair} {env : Nat → List Value}
    {cost : Nat → Pair} {k : Pair} {o : Outcome} (hd : P.defs[P.entry]? = some d) (hb : d.body = .plain e₀)
    (head : Passes P [x] e₀ (env 0) e p₀) (turn : ∀ j, Passes P (env j) e (env (j + 1)) e (cost j))
    (hw : ∀ j, 1 ≤ (cost j).W) (ho : Runs P none x k o) : ∃ r, o.result = .cut r := by
  have hk : ¬ entryQuote.price + (p₀ + upTo cost (k.W + 1)) ≤ k := fun hx => by
    have h₁ : (entryQuote.price + (p₀ + upTo cost (k.W + 1))).W ≤ k.W := hx.1
    have := upTo_work hw (k.W + 1)
    simp only [Pair.add_W] at h₁
    omega
  obtain ⟨o', r, _, h₁, h₂, _⟩ :=
    cut_on_the_way (way_in hd hb (head.trans (turns (n := k.W + 1) fun j _ => turn j))) hk [] []
  obtain rfl := runs_unique ho h₁
  exact ⟨r, h₂⟩

/-- A turn has one price, if the loop has an answer after it. (Without an answer it may come by the same state again, and then
at several prices.) -/
theorem Passes.one_price {P env e env' e' v p p' q} (h : Passes P env e env' e' p) (h' : Passes P env e env' e' p')
    (hc : Computes P env' e' v q) : p = p' := by
  have := ((h.computes hc).unique (h'.computes hc)).2
  exact Pair.ext' (by have := congrArg Pair.W this; simp only [Pair.add_W] at this; omega)
    (by have := congrArg Pair.C this; simp only [Pair.add_C] at this; omega)

/-! ## Comparisons, whose answer decides the turn -/

theorem orderOf_lt {x y : Nat} (h : x < y) : orderOf x y = .case order 0 .empty := by simp [orderOf, h]
theorem orderOf_eq (x : Nat) : orderOf x x = .case order 1 .empty := by simp [orderOf]
theorem orderOf_gt {x y : Nat} (h : y < x) : orderOf x y = .case order 2 .empty := by
  simp only [orderOf]; rw [ite_eq_right (by omega), ite_eq_right (by omega)]

end LoomE3
