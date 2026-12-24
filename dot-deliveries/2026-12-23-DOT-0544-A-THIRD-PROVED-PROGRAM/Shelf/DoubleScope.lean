import Shelf.DoubleCompact
namespace LoomE3.ShelfDouble

def NatPrefix (x : Value) : Prop :=
  ∃ (n q : Nat) (tail : List Value), x = .tuple (.nat n :: .nat q :: tail)

theorem answer_none_iff (x : Value) : answer x = .none ↔ ¬ NatPrefix x := by
  cases x with
  | nat n => simp [answer,fieldN,fieldQ,getEvent,lookAnswer,NatPrefix,Value.none]
  | case c j v => simp [answer,fieldN,fieldQ,getEvent,lookAnswer,NatPrefix,Value.none]
  | tuple vs =>
    cases vs with
    | nil => simp [answer,fieldN,fieldQ,getEvent,lookAnswer,NatPrefix,Value.none]
    | cons a vs =>
      cases vs with
      | nil => cases a <;> simp [answer,fieldN,fieldQ,getEvent,lookAnswer,NatPrefix,Value.none]
      | cons b tail =>
        cases a <;> cases b <;> simp [answer,fieldN,fieldQ,getEvent,lookAnswer,NatPrefix,yes,no,Value.none,option,truth]
        case nat.nat n q =>
          split <;> simp

theorem exact_admission_boundary (x : Value) :
    program.enters none x = x.ok program := by
  have ha : program.admitted=true := by decide
  have hs : program.screened=true := by decide
  simp [Program.enters,ha,hs,Program.scheduleOk]

/-- If the task is existence of a correct witness, rather than testing a
given witness, then n must be even. The actual program still does not search. -/
theorem some_yes_iff_even (n : Nat) :
    n % 2 = 0 ↔ ∃ q k o, Runs program none (input n q) k o ∧ o.result = .returned yes := by
  constructor
  · intro h
    have he : n = n/2 + n/2 := by omega
    obtain ⟨k,o,hr,hy⟩ := (exists_compact n (n/2)).1 he
    exact ⟨n/2,k,o,hr,hy⟩
  · rintro ⟨q,k,o,hr,hy⟩
    have he := (exists_compact n q).2 ⟨k,o,hr,hy⟩
    omega

theorem one_work_short (n q : Nat) (o : Outcome)
    (h : Runs program none (input n q) ⟨(fullPrice (input n q)).W-1,(fullPrice (input n q)).C⟩ o) :
    ∃ r, o.result = .cut r ∧ r.axis = .work :=
  (full_compact (input n q)).one_work_less h

theorem one_construction_short (n q : Nat) (o : Outcome)
    (h : Runs program none (input n q) ⟨(fullPrice (input n q)).W,(fullPrice (input n q)).C-1⟩ o) :
    ∃ r, o.result = .cut r ∧ r.axis = .construction := by
  have hp : 0 < (fullPrice (input n q)).C := by rw [price_closed_compact]; simp [closedPrice]
  exact (full_compact (input n q)).one_construction_less hp h

end LoomE3.ShelfDouble
