import Read596
namespace LoomE4.Kit608
-- Use these only on obtained natural operands.
theorem shl_nat (a b:Nat):(primEvent .shl (.nat a) (.nat b)).2=.nat (a<<<b):=rfl
theorem shr_nat (a b:Nat):(primEvent .shr (.nat a) (.nat b)).2=.nat (a>>>b):=rfl
theorem bor_nat (a b:Nat):(primEvent .bor (.nat a) (.nat b)).2= .nat (a&&&b):=rfl
theorem band_nat (a b:Nat):(primEvent .band (.nat a) (.nat b)).2=.nat (a&&&b):=rfl
theorem bxor_nat (a b:Nat):(primEvent .bxor (.nat a) (.nat b)).2=.nat (a^^^b):=rfl
theorem mul_nat (a b:Nat):(primEvent .mul (.nat a) (.nat b)).2=.nat (a*b):=rfl
theorem one_shl (n:Nat):1<<<n=2^n:=by rw [Nat.shiftLeft_eq];simp
theorem divmod_nat (k p:Nat):(primEvent .divmod (.nat k) (.nat p)).2=.tuple [.nat (k/p),.nat (k%p)]:=rfl
theorem rem_get (k p:Nat):(getEvent (.tuple [.nat (k/p),.nat (k%p)]) (.nat 1)).2=.nat (k%p):=rfl

def onOrder (w:Value) (a:Value→Option Value) (b:Option Value):Option Value := match w with | .case c j p => if c=⟨"order",3⟩ then if 1=j then a p else b else some .none | _=>some .none

-- Use for equality of a natural bit with 1; yes branch carries empty payload.
theorem guard_nat (a:Nat) (yes no:Option Value):
  onOrder (primEvent .compare (.nat a) (.nat 1)).2 (fun _=>yes) no = if a=1 then yes else no := by
  by_cases h:a<1
  · simp [primEvent,orderOf,order,onOrder,h,Nat.ne_of_lt h]
  · by_cases he:a=1 <;> simp [primEvent,orderOf,order,onOrder,h,he]

-- Use when a raw value pair chooses one of three natural comparisons.
macro "order_cases608" x:ident y:ident extra:ident : tactic => `(tactic|
  (cases $x:ident <;> cases $y:ident <;> try rfl
   rename_i a b
   by_cases h:a<b
   · simp [primEvent,orderOf,order,Value.empty,Pattern.fit,fitHead,firstMatch,ev,$extra:ident,h,Nat.ne_of_lt h]
   · by_cases he:a=b <;> simp [primEvent,orderOf,order,Value.empty,Pattern.fit,fitHead,firstMatch,ev,$extra:ident,h,he]))

-- Use after stating an explicit base and step for a decreasing natural rank.
theorem decreasing {S:Type} (rank:S→Nat) (Inv:S→Prop)
    (step:∀ s,(∀ t,rank t<rank s→Inv t)→Inv s) (s:S):Inv s :=
  (measure rank).wf.induction s fun s ih=>step s ih

-- Use after obtaining a concrete successful value, for actual logical returned Runs.
theorem with_result {P:Program} {x v:Value} {σ k o}
    (run:Runs P σ x k o) (ret:o.result=.returned v) :
    P.value P.entry [x]=some v := value_of_run run ret
end LoomE4.Kit608

#print axioms LoomE4.Kit608.guard_nat
#print axioms LoomE4.Kit608.decreasing
#print axioms LoomE4.Kit608.with_result
