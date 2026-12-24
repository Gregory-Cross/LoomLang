import Program01
namespace LoomE4.First01
def answer : Value → Value
 | .nat n => .nat (n+2)
 | _ => .none
def price (x:Value) : Pair := entryQuote.price + (localQuote.price + literalQuote.price + (primEvent .add x (.nat 2)).1.price)
theorem answer_value (x:Value) : program.value 0 [x]=some (answer x) := by
 rw [main_value]
 cases x <;> rfl
theorem answer_run {σ x k o v}(h:Runs program σ x k o)(hr:o.result=.returned v):v=answer x :=
 Option.some.inj ((value_of_run h hr).symm.trans (answer_value x))
theorem whole (x:Value):Returns program x (answer x) (price x) := by
 have h:=program_returns_whole (P:=program) (x:=x) (e:=body_main) rfl rfl
   (computes_prim (op:=.add) (computes_loc (i:=0) rfl) (computes_lit (v:=.nat 2)))
 cases x <;> exact h
#print axioms answer_run
#print axioms whole
end LoomE4.First01
