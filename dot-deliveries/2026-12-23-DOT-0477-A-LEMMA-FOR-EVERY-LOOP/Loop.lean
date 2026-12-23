import LoomE3.Programs.TupleSumWrong

namespace LoomE3.Loop477

/-- The terminal state after exactly n verified successor steps. -/
def finishState {A : Type} (advance : A → A) : Nat → A → A
  | 0, a => a
  | n+1, a => finishState advance n (advance a)

/-- Exact sum of the real turn prices, including the final test and return. -/
def countdownPrice {A : Type} (advance : A → A)
    (testP argsP stopP : A → Pair) : Nat → A → Pair
  | 0, a => testP a + stopP a
  | n+1, a => testP a + (argsP a + callQuote.price + countdownPrice advance testP argsP stopP n (advance a))

/-- A reusable rule for a single plain self-tail-call inside a case analysis.
    The hypotheses are E3 Computes / Obtains / analyse judgments, not host-language
    value functions. I ties the finite countdown to the concrete loop state. -/
theorem countdown_computes {A : Type} {P : Program} {outer callSite : Site}
    {test : Expr} {choice : Choice} {arms : List (Nat × Expr)} {els : Option Expr}
    {f : Nat} {d : Def} {args : List Expr}
    (env : A → List Value) (I : Nat → A → Prop) (advance : A → A)
    (result : A → Value) (testP argsP stopP : A → Pair)
    (hd : P.defs[f]? = some d)
    (hb : d.body = .plain (.caseOf outer test choice arms els))
    (h0 : ∀ a, I 0 a → ∃ v benv e,
      Computes P (env a) test v (testP a) ∧
      analyse (env a) choice arms els v = some (.eval benv e) ∧
      Computes P benv e (result a) (stopP a))
    (hs : ∀ n a, I (n+1) a → ∃ v benv,
      Computes P (env a) test v (testP a) ∧
      analyse (env a) choice arms els v = some (.eval benv (.call callSite f args)) ∧
      Obtains P benv args (env (advance a)) (argsP a) ∧ I n (advance a)) :
    ∀ n a, I n a →
      Computes P (env a) (.caseOf outer test choice arms els)
        (result (finishState advance n a)) (countdownPrice advance testP argsP stopP n a) := by
  intro n
  induction n with
  | zero =>
    intro a ha
    obtain ⟨v, benv, e, ht, hb', he⟩ := h0 a ha
    exact computes_caseOf ht hb' he
  | succ n ih =>
    intro a ha
    obtain ⟨v, benv, ht, hb', ha', hi⟩ := hs n a ha
    exact computes_caseOf ht hb' (computes_call ha' hd hb (ih (advance a) hi))

/-- A short allowance locates the next event in an exact-price funded run.
    Construction is only bounded at a pre-look refusal; not necessarily exact. -/
theorem short_next {P : Program} {x v : Value} {p k : Pair} {o : Outcome}
    (h : Returns P x v p) (hr : Runs P none x k o) (hk : ¬ p ≤ k) :
    ∃ r full e later,
      o.result = .cut r ∧ Runs P none x (k.sup p) full ∧ full.result = .returned v ∧
      full.trace = later ++ e :: o.trace ∧ e.site = r.site ∧ e.visit = r.visit ∧
      e.row ∈ r.rows ∧ e.work = r.work ∧ r.lo ≤ e.cons ∧ e.cons ≤ r.hi := by
  obtain ⟨o', _, hu, _, hc⟩ := h k
  obtain rfl := hu o hr
  obtain ⟨r, hcut, _⟩ := hc hk
  obtain ⟨full, hf, _, hgood, _⟩ := h (k.sup p)
  have hret := (hgood (Pair.le_sup_right k p)).1
  obtain ⟨_, hg⟩ := refused_agrees hr hcut (Pair.le_sup_left k p) hf
  rcases hg with hnext | hsame | hint
  · obtain ⟨e,later,he,hs,hv,hrw,hw,hlo,hhi⟩ := hnext
    exact ⟨r,full,e,later,hcut,hf,hret,he,hs,hv,hrw,hw,hlo,hhi⟩
  · obtain ⟨r', h', _⟩ := hsame
    rw [hret] at h'; cases h'
  · obtain ⟨i,out,h',_⟩ := hint
    rw [hret] at h'; cases h'

/-- Whole-program exact return/cut behavior for the bound tuple sum, all grants. -/
theorem tuple_sum_all (l : List Nat) : Returns TupleSum.program (.tuple (l.map .nat))
    (.nat l.sum) (TupleSum.fullPrice (l.map .nat)) := TupleSum.correct l

theorem tuple_sum_first_unpaid (l : List Nat) {k : Pair} {o : Outcome}
    (hr : Runs TupleSum.program none (.tuple (l.map .nat)) k o)
    (hk : ¬ TupleSum.fullPrice (l.map .nat) ≤ k) :
    ∃ r full e later,
      o.result = .cut r ∧ Runs TupleSum.program none (.tuple (l.map .nat)) (k.sup (TupleSum.fullPrice (l.map .nat))) full ∧
      full.result = .returned (.nat l.sum) ∧ full.trace = later ++ e :: o.trace ∧
      e.site = r.site ∧ e.visit = r.visit ∧ e.row ∈ r.rows ∧
      e.work = r.work ∧ r.lo ≤ e.cons ∧ e.cons ≤ r.hi :=
  short_next (tuple_sum_all l) hr hk

/-- Negative control: no increasing index violates the all-allowance claim. -/
theorem no_progress : ¬ TupleSumWrong.Correct TupleSumWrong.noStep :=
  TupleSumWrong.noStep_fails

/-- Negative control: even on the empty tuple a claimed extra work unit is false. -/
theorem wrong_price : ¬ Returns TupleSum.program (.tuple []) (.nat 0)
    (TupleSum.fullPrice [] + ⟨1,0⟩) := by
  intro h
  have e := ((TupleSum.correct []).unique h).2
  have := congrArg Pair.W e
  change (TupleSum.fullPrice []).W = (TupleSum.fullPrice []).W + 1 at this
  omega

#print axioms countdown_computes
#print axioms short_next
#print axioms tuple_sum_all
#print axioms tuple_sum_first_unpaid
#print axioms no_progress
#print axioms wrong_price
end LoomE3.Loop477
