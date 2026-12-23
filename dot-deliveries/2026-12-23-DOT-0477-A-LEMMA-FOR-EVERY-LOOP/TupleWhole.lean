import UseTuple

namespace LoomE3.Loop477
open TupleSum

theorem sum_finish (done rest : List Value) (acc : Value) :
  (finishState sumStep rest.length ⟨done,rest,acc⟩).acc = rest.foldl plus acc := by
  induction rest generalizing done acc with
  | nil => rfl
  | cons v rest ih =>
    change (finishState sumStep rest.length ⟨done ++ [v],rest,plus acc v⟩).acc = rest.foldl plus (plus acc v)
    exact ih _ _

theorem sum_price (vs done rest : List Value) (acc : Value) :
    countdownPrice sumStep (sumTest vs) sumArgs (fun _ => read) rest.length ⟨done,rest,acc⟩ =
    goPrice vs.length rest done.length acc := by
  induction rest generalizing done acc with
  | nil => rfl
  | cons v rest ih =>
    change testPrice vs.length done.length + ((sumArgs ⟨done,v::rest,acc⟩) + callQuote.price +
      countdownPrice sumStep (sumTest vs) sumArgs (fun _ => read) rest.length ⟨done ++ [v],rest,plus acc v⟩) =
      testPrice vs.length done.length + (nextPrice done.length acc v + goPrice vs.length rest (done.length+1) (plus acc v))
    rw [ih, show (done ++ [v]).length = done.length+1 by simp]
    rfl

theorem sum_via_rule (vs : List Value) :
    Returns program (.tuple vs) (vs.foldl plus (.nat 0)) (fullPrice vs) := by
  have h := sum_countdown vs vs.length ⟨[],vs,.nat 0⟩ (by simp [sumInv])
  rw [sum_finish, sum_price] at h
  exact program_returns_whole rfl rfl (computes_call (obtains_cons (computes_loc rfl)
    (obtains_two computes_lit computes_lit)) rfl rfl h)

theorem natural_sum_via_rule (l : List Nat) :
    Returns program (.tuple (l.map .nat)) (.nat l.sum) (fullPrice (l.map .nat)) := by
  have h := sum_via_rule (l.map .nat)
  rwa [foldl_nats, Nat.zero_add] at h

theorem sum_admitted_and_returns : Solves program (fun l : List Nat => .tuple (l.map .nat))
    (fun l => .nat l.sum) (fun l => fullPrice (l.map .nat)) :=
  ⟨⟨[]⟩,fun l => ⟨enters l, natural_sum_via_rule l⟩⟩

#print axioms sum_finish
#print axioms sum_price
#print axioms sum_via_rule
#print axioms natural_sum_via_rule
#print axioms sum_admitted_and_returns
end LoomE3.Loop477
