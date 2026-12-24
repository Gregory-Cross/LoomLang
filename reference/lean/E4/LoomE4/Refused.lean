import Borrow
import LoomE4.Allowance
import LoomE4.Width

borrow "E3/LoomE3/Refused.lean"

namespace LoomE4

/-- A left shift that is refused without a price: the amount alone shows that the work is short (`shl_certified`).
SOURCE compiler/m2/editions/E4/EDITION.md: "If x > 0 and b ≥ bits(W) + 2, with W as it is left at this event, the quote forms neither 2^b nor w." -/
def Refusal.certified (r : Refusal) : Bool :=
  match r.rows, r.axis, r.operands with
  | [.shlNatural], .work, [_, .nat y] => decide (bits r.before.W + 2 ≤ bits y)
  | _, _, _ => false

/-- Among the operations on two values only the left shift of a positive number has the row `shl.natural`. -/
theorem prim_shl {op : PrimOp} {v w : Value} (h : (primEvent op v w).1.row = .shlNatural) :
    ∃ x y, x ≠ 0 ∧ op = .shl ∧ v = .nat x ∧ w = .nat y := by
  cases op <;> cases v <;> cases w <;> try (exfalso; revert h; simp [primEvent, wrongQuote, Quote.known]; done)
  all_goals
    rename_i x y
    first
    | exact ⟨x, y, fun e => by subst e; exact absurd h (by simp [primEvent, shlQuote, Quote.known]), rfl, rfl, rfl⟩
    | (exfalso; revert h; simp only [primEvent, addQuote, subQuote, compareQuote, andQuote, orQuote, xorQuote, shrQuote, mulQuote, divmodQuote]
       repeat' split
       all_goals simp [Quote.known])

/-- The same of the events of a run. -/
theorem plan_shl {P : Program} {c c' : Control} {k k' : List Frame} {s : Site} {q : Quote}
    (h : plan P c k = .pay s q c' k') (hq : q.row = .shlNatural) :
    ∃ x y, x ≠ 0 ∧ q.operands = [.nat x, .nat y] ∧ q.work = (shlQuote x y).work := by
  have other : ∀ {op : Op} {vs : List Value} {r : Quote} {d : Control}, op.priced vs = some (r, d) → r.row = .shlNatural →
      ∃ x y, x ≠ 0 ∧ vs = [.nat x, .nat y] ∧ r = shlQuote x y := fun {op vs r d} h hr => by
    unfold Op.priced at h
    split at h
    all_goals try (simp at h; done)
    all_goals
      simp only [Option.some.injEq, Prod.mk.injEq] at h
      obtain ⟨rfl, _⟩ := h
    · simp [callQuote, Quote.known] at hr
    · simp [tupleQuote, Quote.known] at hr
    · simp [caseQuote, Quote.known] at hr
    · obtain ⟨x, y, h0, rfl, rfl, rfl⟩ := prim_shl hr
      exact ⟨x, y, h0, rfl, rfl⟩
    · revert hr; unfold lengthEvent; split <;> simp [Quote.known]
    · revert hr; unfold getEvent; split
      · split <;> simp [Quote.known]
      · simp [Quote.known]
  unfold plan at h
  split at h
  all_goals try (simp at h; done)
  · cases h; simp [entryQuote, Quote.known] at hq
  · split at h
    · cases h; simp [localQuote, Quote.known] at hq
    · simp at h
  · cases h; simp [literalQuote, Quote.known] at hq
  · split at h
    · rename_i ho
      cases h
      unfold Op.event at ho
      simp only [Option.map_eq_some_iff, Prod.mk.injEq] at ho
      obtain ⟨⟨r, d⟩, h', rfl, _⟩ := ho
      obtain ⟨x, y, h0, e, rfl⟩ := other h' hq
      exact ⟨x, y, h0, e, rfl⟩
    · simp at h
  · split at h
    · simp at h
    · split at h
      · simp at h
      · split at h <;> simp at h
  · split at h <;> simp at h

/-- THEOREM (the certified stop never meets 0). If a run ends in a certified stop, it was refused at a left shift of a positive number n by
some y. Its work asked for is that of `shl.natural`, it lies above 2^(b−1), with b the width of y, and the work that was left lies below. -/
theorem certified_stop {P σ x k o r} (h : Runs P σ x k o) (hr : o.result = .cut r) (hc : r.certified = true) :
    ∃ n y, n ≠ 0 ∧ r.operands = [.nat n, .nat y] ∧ r.work = (shlQuote n y).work ∧
      r.before.W < 2 ^ (bits y - 1) ∧ 2 ^ (bits y - 1) < r.work := by
  obtain ⟨c, _, hs⟩ := h
  obtain ⟨s, q, c', k', hp, _, _, _, _, hrow, hw, ho, _⟩ := cut_step hs hr
  unfold Refusal.certified at hc
  split at hc
  · next _ _ _ _ y h1 _ h3 =>
    have hq : q.row = .shlNatural := by
      rw [hrow] at h1; revert h1; cases q.row <;> simp [Row.ifRefused]
    obtain ⟨n, m, hn, h4, h5⟩ := plan_shl hp hq
    rw [ho, h4] at h3
    simp only [List.cons.injEq, Value.nat.injEq, and_true] at h3
    obtain ⟨_, rfl⟩ := h3
    have := shl_certified (W := r.before.W) hn (of_decide_eq_true hc)
    exact ⟨n, m, hn, ho.trans h4, hw.trans h5, this.1, by rw [hw, h5]; exact this.2⟩
  · cases hc

end LoomE4
