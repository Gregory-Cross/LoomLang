import LoomE3.Admission
import LoomE3.Rules
/-
Lemmas about every program that were missing when single programs were to be proved. They use the text in
`LoomE3` as it is. PROPOSED for the text: the first section beside `finishes_iff_covers` in Allowance.lean and
`refused_below_price` in Refused.lean, `Returns` at the end of Rules.lean, `runFor` in Total.lean, the lemmas on
digits in Width.lean.
-/
namespace LoomE3

/-! ## A run that is short of the price is cut, and on which side -/

/-- If the program has a price on this input, a run is cut exactly if its allowance does not cover the price.
For every schedule: where a price exists, the schedule stops no run. -/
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

/-- What a refusal records of its axis is true of the state in which it happens. -/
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

theorem total_append_le (l t : List Event) : total t ≤ total (l ++ t) := by
  induction l with
  | nil => exact ⟨Nat.le_refl _, Nat.le_refl _⟩
  | cons e l ih => exact ⟨Nat.le_trans ih.1 (Nat.le_add_right ..), Nat.le_trans ih.2 (Nat.le_add_right ..)⟩

/-- The axis that a refusal names is one in which the allowance lies below the price. -/
theorem cut_axis {P σ x p k o r} (hp : Price P σ x p) (h : Runs P σ x k o) (hr : o.result = .cut r) :
    (r.axis = .work ∧ k.W < p.W) ∨ (r.axis = .construction ∧ k.C < p.C) := by
  have ha := account h
  obtain ⟨o', h', hf⟩ := (finishes_iff_covers hp (k.sup p)).2 (Pair.le_sup_right k p)
  obtain rfl := price_unique hp ⟨_, o', h', hf, rfl⟩
  obtain ⟨⟨c, _, _, hs, _⟩, ⟨e, later, ht, _, _, _, hw, hlo, _⟩ | ⟨r', hr', _⟩ | ⟨i, out, hi, _⟩⟩ :=
    refused_agrees h hr (Pair.le_sup_left k (total o'.trace)) h'
  · have hle := total_append_le later (e :: o.trace)
    rw [← ht] at hle
    obtain ⟨h₁, h₂⟩ := hle
    simp only [total] at h₁ h₂
    rcases cut_step_axis hs hr with ⟨hx, hb⟩ | ⟨hx, hb⟩
    · exact .inl ⟨hx, by omega⟩
    · exact .inr ⟨hx, by omega⟩
  · rw [hr'] at hf; cases hf
  · rw [hi] at hf; cases hf

/-- Every price has a unit of work in it: the entry. -/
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

/-! ## The whole behaviour of a program on one input, in one statement -/

/-- The program P returns v on the input x at the price p, said without a gap. For every allowance k there is
exactly one outcome. If k covers p in both kinds, the outcome is the value v, the events cost p together and
k − p is left. Otherwise the run is cut, for a kind in which k lies below p. No host interruption. -/
def Returns (P : Program) (x v : Value) (p : Pair) : Prop :=
  ∀ k, ∃ o, Runs P none x k o ∧ (∀ o', Runs P none x k o' → o' = o) ∧
    (p ≤ k → o.result = .returned v ∧ total o.trace = p ∧ k = p + o.bal) ∧
    (¬ p ≤ k → ∃ r, o.result = .cut r ∧
      ((r.axis = .work ∧ k.W < p.W) ∨ (r.axis = .construction ∧ k.C < p.C)))

theorem returns_of_price {P : Program} {x v : Value} {p : Pair}
    (h : Price P none x p ∧
      ∀ k o, Runs P none x k o → p ≤ k → o.result = .returned v ∧ total o.trace = p) :
    Returns P x v p := by
  intro k
  obtain ⟨o, ho, hu⟩ := run_exactly_one P none x k
  refine ⟨o, ho, hu, ?_, ?_⟩
  · intro hk
    obtain ⟨hr, ht⟩ := h.2 k o ho hk
    have ha := account ho
    rw [ht] at ha
    exact ⟨hr, ht, Pair.ext' ha.1 ha.2⟩
  · intro hk
    have hc := (cut_iff_short h.1 ho).2 hk
    cases hr : o.result with
    | cut r => exact ⟨r, rfl, cut_axis h.1 ho hr⟩
    | _ => rw [hr] at hc; cases hc

/-- From what the entry's body computes to the whole behaviour. -/
theorem program_returns_whole {P : Program} {x v : Value} {d : Def} {e : Expr} {p : Pair}
    (hd : P.defs[P.entry]? = some d) (hb : d.body = .plain e) (h : Computes P [x] e v p) :
    Returns P x v (entryQuote.price + p) := returns_of_price (program_returns hd hb h)

theorem Returns.price {P x v p} (h : Returns P x v p) : Price P none x p := by
  obtain ⟨o, ho, _, h₁, _⟩ := h p
  obtain ⟨hr, ht, _⟩ := h₁ ⟨Nat.le_refl _, Nat.le_refl _⟩
  exact ⟨p, o, ho, by rw [hr]; rfl, ht⟩

/-- One program returns one value at one price on one input. So one concrete run refutes a wrong claim. -/
theorem Returns.unique {P x v v' p p'} (h : Returns P x v p) (h' : Returns P x v' p') : v = v' ∧ p = p' := by
  obtain rfl := price_unique h.price h'.price
  obtain ⟨o, ho, _, h₁, _⟩ := h p
  obtain ⟨o', ho', _, h₁', _⟩ := h' p
  obtain rfl := runs_unique ho ho'
  have a := (h₁ ⟨Nat.le_refl _, Nat.le_refl _⟩).1
  have b := (h₁' ⟨Nat.le_refl _, Nat.le_refl _⟩).1
  rw [a] at b
  exact ⟨by injection b, rfl⟩

/-- One unit of work below the price: cut, for want of work. -/
theorem Returns.one_work_less {P x v p o} (h : Returns P x v p) (ho : Runs P none x ⟨p.W - 1, p.C⟩ o) :
    ∃ r, o.result = .cut r ∧ r.axis = .work := by
  have hpos := price_work_pos h.price
  obtain ⟨o', _, hu, _, h₂⟩ := h ⟨p.W - 1, p.C⟩
  obtain rfl := hu o ho
  obtain ⟨r, hr, ⟨hx, _⟩ | ⟨_, hc⟩⟩ := h₂ (fun hk => by have : p.W ≤ p.W - 1 := hk.1; omega)
  · exact ⟨r, hr, hx⟩
  · exact absurd hc (Nat.lt_irrefl _)

/-- One unit of construction below a price that has one: cut, for want of construction. -/
theorem Returns.one_construction_less {P x v p o} (h : Returns P x v p) (hpos : 0 < p.C)
    (ho : Runs P none x ⟨p.W, p.C - 1⟩ o) : ∃ r, o.result = .cut r ∧ r.axis = .construction := by
  obtain ⟨o', _, hu, _, h₂⟩ := h ⟨p.W, p.C - 1⟩
  obtain rfl := hu o ho
  obtain ⟨r, hr, ⟨_, hc⟩ | ⟨hx, _⟩⟩ := h₂ (fun hk => by have : p.C ≤ p.C - 1 := hk.2; omega)
  · exact absurd hc (Nat.lt_irrefl _)
  · exact ⟨r, hr, hx⟩

/-! ## Concrete runs, computed by the kernel -/

/-- At most n steps from c. `run` is defined by a well-founded recursion, which the kernel does not unfold in
practice; this one it does. -/
def runFor (P : Program) (σ : Schedule) : Nat → Config → Option Outcome
  | 0, _ => none
  | n + 1, c => match step P σ c with
    | .stop o => some o
    | .go c' => runFor P σ n c'

theorem runFor_ends {P σ} : ∀ {n c o}, runFor P σ n c = some o → Ends P σ c o
  | 0, _, _, h => by cases h
  | n + 1, c, o, h => by
    simp only [runFor] at h
    split at h
    · rename_i hs; cases h; exact ⟨c, .refl _, hs⟩
    · rename_i hs
      obtain ⟨d, hr, hd⟩ := runFor_ends h
      exact ⟨d, .step hs hr, hd⟩

/-- One computed run that returned: the value and the price of the program on this input. -/
theorem returns_of_runFor {P : Program} {x v : Value} {n : Nat} {k b : Pair} {t : List Event}
    (h : runFor P none n (start x k) = some ⟨.returned v, b, t⟩) : Returns P x v (total t) := by
  have hr : Runs P none x k ⟨.returned v, b, t⟩ := runFor_ends h
  refine returns_of_price ⟨⟨k, _, hr, rfl, rfl⟩, fun k' o ho hk => ?_⟩
  obtain ⟨o', h', hf⟩ := (finishes_iff_covers ⟨k, _, hr, rfl, rfl⟩ k').2 hk
  obtain rfl := runs_unique ho h'
  obtain ⟨h₁, _, h₃⟩ := price_independent ho hr hf rfl
  exact ⟨h₁, h₃⟩

/-- The same with the end and the sum of the prices only, as one reads them off. -/
theorem returns_of_computed {P : Program} {x v : Value} {n : Nat} {k p : Pair}
    (h : (runFor P none n (start x k)).map (fun o => (o.result, total o.trace)) = some (.returned v, p)) :
    Returns P x v p := by
  cases hr : runFor P none n (start x k) with
  | none => rw [hr] at h; cases h
  | some o =>
    rw [hr] at h
    obtain ⟨e, b, t⟩ := o
    simp only [Option.map_some, Option.some.injEq, Prod.mk.injEq] at h
    obtain ⟨rfl, rfl⟩ := h
    exact returns_of_runFor hr

/-- One computed run that was cut at p or above refutes the price p, whatever the value. For a program that
never ends this is the way to say so. -/
theorem not_returns_of_cut {P : Program} {x v : Value} {n : Nat} {k p : Pair} (hk : p ≤ k)
    (h : (runFor P none n (start x k)).map (fun o => o.result.isCut) = some true) : ¬ Returns P x v p := by
  intro hr
  cases ho : runFor P none n (start x k) with
  | none => rw [ho] at h; cases h
  | some o =>
    rw [ho] at h
    obtain ⟨o', _, hu, h₁, _⟩ := hr k
    obtain rfl := hu o (runFor_ends ho)
    simp only [Option.map_some, Option.some.injEq, (h₁ hk).1, End.isCut] at h
    cases h

/-! ## Digits and quotes -/

theorem compareQuote_cons (x y : Nat) : (compareQuote x y).price.C = 2 := by
  simp only [compareQuote]; split <;> rfl

/-- A binary digit appended. -/
theorem bits_double {j r : Nat} (hj : 1 ≤ j) (hr : r < 2) : bits (2 * j + r) = bits j + 1 := by
  have h := two_pow_le (n := j) (by omega)
  have h' := lt_two_pow_bits j
  have hp := bits_pos j
  apply bits_eq
  · have : 2 ^ bits j = 2 ^ (bits j - 1) * 2 := by
      rw [← Nat.pow_succ]; congr 1; omega
    omega
  · rw [Nat.pow_succ]; omega

/-- f 1 + … + f m. -/
def sumFrom1 (f : Nat → Nat) : Nat → Nat
  | 0 => 0
  | m + 1 => sumFrom1 f m + f (m + 1)

theorem sumFrom1_le {f : Nat → Nat} {b : Nat} : ∀ {m}, (∀ j, 1 ≤ j → j ≤ m → f j ≤ b) → sumFrom1 f m ≤ m * b
  | 0, _ => by simp [sumFrom1]
  | m + 1, h => by
    have h₁ := sumFrom1_le (m := m) (fun j a c => h j a (by omega))
    have h₂ := h (m + 1) (by omega) (by omega)
    rw [Nat.succ_mul]; simp only [sumFrom1]; omega

/-- The digits of 1, …, m together: (m+1)·L − 2^L + 1 with L the digits of m. -/
theorem sum_bits (m : Nat) (hm : 1 ≤ m) : sumFrom1 bits m + 2 ^ bits m = (m + 1) * bits m + 1 := by
  induction m with
  | zero => omega
  | succ m ih =>
    by_cases h0 : m = 0
    · subst h0; rfl
    have ih := ih (by omega)
    simp only [sumFrom1]
    have hlt := lt_two_pow_bits m
    by_cases hc : m + 1 = 2 ^ bits m
    · have hb : bits (m + 1) = bits m + 1 := bits_eq (by omega) (by rw [Nat.pow_succ]; omega)
      rw [hb, Nat.pow_succ, Nat.mul_add, Nat.add_mul (m + 1) 1 (bits m)]
      omega
    · have hb : bits (m + 1) = bits m := by
        have h₁ := bits_mono (Nat.le_succ m)
        have h₂ := (lt_two_pow_iff_bits_le (n := m + 1) (bits_pos m)).1 (by omega)
        simp only [Nat.succ_eq_add_one] at h₁; omega
      rw [hb, Nat.add_mul (m + 1) 1 (bits m)]
      omega

end LoomE3
