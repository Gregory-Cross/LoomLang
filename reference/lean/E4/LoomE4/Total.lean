import Borrow
import LoomE4.Run
import LoomE4.Width
borrow "E3/LoomE3/Total.lean" until Op.priced_work

theorem Op.priced_work {op : Op} {vs : List Value} {q : Quote} {c : Control}
    (h : op.priced vs = some (q, c)) : 1 ≤ q.work := by
  unfold Op.priced at h
  split at h
  all_goals try (simp at h; done)
  all_goals
    simp only [Option.some.injEq, Prod.mk.injEq] at h
    obtain ⟨rfl, _⟩ := h
  · simp [callQuote, Quote.known]
  · simp [tupleQuote, Quote.known]
  · simp [caseQuote, Quote.known]
  · exact prim_work ..
  · unfold lengthEvent; split <;> simp [Quote.known]
  · unfold getEvent; split
    · split <;> simp [Quote.known] <;> omega
    · simp [Quote.known]

borrow "E3/LoomE3/Total.lean" from Op.event_priced
