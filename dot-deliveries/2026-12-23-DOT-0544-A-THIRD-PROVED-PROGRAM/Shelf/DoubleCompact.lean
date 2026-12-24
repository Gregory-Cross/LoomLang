import Shelf.DoubleLemmas
import Shelf.DoubleJSON
namespace LoomE3.ShelfDouble

theorem full_compact (x : Value) : Returns program x (answer x) (fullPrice x) :=
  program_returns_whole rfl rfl (twoFieldLets (doubleEqLocals rfl rfl))

theorem answer_yes_compact (x : Value) : answer x = yes ↔ YesOn x := by
  cases x with
  | nat n => simp [answer,fieldN,fieldQ,getEvent,lookAnswer,yes,Value.none,option,truth,YesOn]
  | case c j v => simp [answer,fieldN,fieldQ,getEvent,lookAnswer,yes,Value.none,option,truth,YesOn]
  | tuple vs =>
    cases vs with
    | nil => simp [answer,fieldN,fieldQ,getEvent,lookAnswer,yes,Value.none,option,truth,YesOn]
    | cons a vs =>
      cases vs with
      | nil => cases a <;> simp [answer,fieldN,fieldQ,getEvent,lookAnswer,yes,Value.none,option,truth,YesOn]
      | cons b tail =>
        cases a <;> cases b <;> simp [answer,fieldN,fieldQ,getEvent,lookAnswer,yes,no,Value.none,option,truth,YesOn] 
        case nat.nat n q =>
          by_cases h : q+q=n
          · simp only [h,true_iff]
            exact ⟨n,q,⟨rfl,rfl⟩,h.symm⟩
          · simp only [h,false_iff]
            rintro ⟨n',q',⟨rfl,rfl⟩,he⟩
            exact h he.symm

theorem entered_compact (n q : Nat) : program.enters none (input n q) = true := by
  simp only [Program.enters,Bool.and_eq_true]
  exact ⟨⟨⟨by decide,rfl⟩,by decide⟩,rfl⟩

theorem price_closed_compact (n q : Nat) : fullPrice (input n q) = closedPrice n q := by
  apply Pair.ext'
  · simp [fullPrice,input,getPrice,fieldN,fieldQ,getEvent,lookPrice,testPrice,sumPrice,branchPrice,
      primEvent,entryQuote,localQuote,literalQuote,addQuote,compareQuote,Quote.price,Quote.known,Pair.add_W,closedPrice]
    split <;> simp [show bits 0=1 from rfl,show bits 1=1 from rfl] <;> omega
  · simp [fullPrice,input,getPrice,fieldN,fieldQ,getEvent,lookPrice,testPrice,sumPrice,branchPrice,
      primEvent,entryQuote,localQuote,literalQuote,addQuote,compareQuote,Quote.price,Quote.known,Pair.add_C,closedPrice]
    split <;> simp <;> omega


theorem exists_compact (n q : Nat) :
    n=q+q ↔ ∃ k o, Runs program none (input n q) k o ∧ o.result = .returned yes := by
  rw [(returnProtocol (full_compact (input n q))).2 yes]
  change n=q+q ↔ yes = (if q+q=n then yes else no)
  by_cases h : q+q=n
  · subst n; simp
  · simp [h,yes,no,Ne.symm h]

theorem compact : ThirdTheorem :=
  ⟨full_compact,answer_yes_compact,fun x => (returnProtocol (full_compact x)).1,
    fun n q => ⟨entered_compact n q,price_closed_compact n q⟩,exists_compact⟩

end LoomE3.ShelfDouble
