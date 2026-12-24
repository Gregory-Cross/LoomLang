import Shelf.DoubleJSON
namespace LoomE3.ShelfDouble
open LoomE3

/-- Direct, unfactored local proof. No assumptions on the obtained values. -/
theorem look_direct (x n q : Value) :
    Computes program [q,n,x] look (lookAnswer n q) (lookPrice n q) := by
  have ht : Computes program [q,n,x] compareDouble
      (primEvent .compare (primEvent .add q q).2 n).2 (testPrice n q) :=
    computes_prim (computes_prim (computes_loc rfl) (computes_loc rfl)) (computes_loc rfl)
  cases n <;> cases q
  all_goals try exact computes_caseOf_outside ht rfl
  case nat.nat n q =>
    have ht' : Computes program [.nat q,.nat n,x] compareDouble (orderOf (q+q) n) (testPrice (.nat n) (.nat q)) := ht
    by_cases h : q+q=n
    · rw [show orderOf (q+q) n = .case order 1 .empty by simp [orderOf,h]] at ht'
      simp only [lookAnswer,h,ite_true,lookPrice,branchPrice]
      exact computes_caseOf ht' rfl computes_lit
    · simp only [lookAnswer,h,ite_false,lookPrice,branchPrice]
      by_cases hlt : q+q<n
      · rw [show orderOf (q+q) n = .case order 0 .empty by simp [orderOf,hlt]] at ht'
        exact computes_caseOf ht' rfl computes_lit
      · rw [show orderOf (q+q) n = .case order 2 .empty by simp [orderOf,h,hlt]] at ht'
        exact computes_caseOf ht' rfl computes_lit

theorem full_direct (x : Value) : Returns program x (answer x) (fullPrice x) := by
  have hn : Computes program [x] readN (fieldN x) (getPrice x 0) :=
    computes_get (computes_loc rfl) computes_lit
  have hq : Computes program [fieldN x,x] readQ (fieldQ x) (getPrice x 1) :=
    computes_get (computes_loc rfl) computes_lit
  have hl := look_direct x (fieldN x) (fieldQ x)
  have hbody : Computes program [x] body (answer x) (getPrice x 0 + (getPrice x 1 + lookPrice (fieldN x) (fieldQ x))) := by
    exact computes_let hn (computes_let hq hl)
  exact program_returns_whole rfl rfl hbody

theorem answer_yes_iff (x : Value) : answer x = yes ↔ YesOn x := by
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

theorem any_return_direct (x : Value) (σ : Schedule) (k : Pair) (o : Outcome) (v : Value)
    (h : Runs program σ x k o) (hv : o.result = .returned v) :
    v = answer x ∧ total o.trace = fullPrice x := by
  rcases runs_without_schedule h with ⟨i,out,hi⟩|h0
  · rw [hv] at hi; cases hi
  · obtain ⟨o', ho', hu, hgood, hbad⟩ := full_direct x k
    obtain rfl := hu o h0
    by_cases hk : fullPrice x ≤ k
    · have hg := hgood hk
      rw [hv] at hg
      exact ⟨End.returned.inj hg.1,hg.2.1⟩
    · obtain ⟨r,hr,_⟩ := hbad hk
      rw [hv] at hr; cases hr

theorem entered (n q : Nat) : program.enters none (input n q) = true := by
  simp only [Program.enters,Bool.and_eq_true]
  exact ⟨⟨⟨by decide,rfl⟩,by decide⟩,rfl⟩

theorem price_closed (n q : Nat) : fullPrice (input n q) = closedPrice n q := by
  apply Pair.ext'
  · simp [fullPrice,input,getPrice,fieldN,fieldQ,getEvent,lookPrice,testPrice,sumPrice,branchPrice,
      primEvent,entryQuote,localQuote,literalQuote,addQuote,compareQuote,Quote.price,Quote.known,Pair.add_W,closedPrice]
    split <;> simp [show bits 0=1 from rfl,show bits 1=1 from rfl] <;> omega
  · simp [fullPrice,input,getPrice,fieldN,fieldQ,getEvent,lookPrice,testPrice,sumPrice,branchPrice,
      primEvent,entryQuote,localQuote,literalQuote,addQuote,compareQuote,Quote.price,Quote.known,Pair.add_C,closedPrice]
    split <;> simp <;> omega

theorem exists_yes_direct (n q : Nat) :
    n=q+q ↔ ∃ k o, Runs program none (input n q) k o ∧ o.result = .returned yes := by
  constructor
  · intro h
    have ha : answer (input n q) = yes := (answer_yes_iff _).2 ⟨n,q,[],rfl,h⟩
    obtain ⟨o,ho,_,hg,_⟩ := full_direct (input n q) (fullPrice (input n q))
    have hr := (hg ⟨Nat.le_refl _,Nat.le_refl _⟩).1
    exact ⟨_,o,ho,by rwa [ha] at hr⟩
  · rintro ⟨k,o,ho,hy⟩
    have h := (any_return_direct (input n q) none k o yes ho hy).1.symm
    rcases (answer_yes_iff _).1 h with ⟨n',q',tail,he,hn⟩
    have heq : [.nat n,.nat q] = .nat n' :: .nat q' :: tail := Value.tuple.inj he
    simp at heq
    omega

theorem expanded : ThirdTheorem :=
  ⟨full_direct,answer_yes_iff,any_return_direct,fun n q => ⟨entered n q,price_closed n q⟩,exists_yes_direct⟩

end LoomE3.ShelfDouble
