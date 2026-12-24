import Program02
namespace LoomE3.First02
def answer : Value → Value
 | .nat n => .nat (max n 6)
 | _ => .none
def price (x:Value) : Pair :=
 match x with
 | .nat n => entryQuote.price + (localQuote.price + literalQuote.price + (primEvent .compare (.nat n) (.nat 6)).1.price + literalQuote.price)
 | _ => entryQuote.price + (localQuote.price + literalQuote.price + (primEvent .compare x (.nat 6)).1.price)
theorem answer_value (x:Value) : program.value 0 [x]=some (answer x) := by
 rw [main_value]
 cases x <;> try rfl
 rename_i n
 by_cases h:n<6
 · simp [body_main,ev,evArms,evElse,primEvent,orderOf,order,h,answer,Nat.max_eq_right (by omega : n≤6)]
 · by_cases e:n=6
   · subst n;rfl
   · simp [body_main,ev,evArms,evElse,primEvent,orderOf,order,h,e,answer,Nat.max_eq_left (by omega : 6≤n)]
theorem answer_run {σ x k o v}(h:Runs program σ x k o)(hr:o.result=.returned v):v=answer x :=
 Option.some.inj ((value_of_run h hr).symm.trans (answer_value x))
theorem whole (x:Value):Returns program x (answer x) (price x) := by
 have hc : Computes program [x] (.prim ⟨"main","test"⟩ .compare (.loc ⟨"main","a"⟩ 0) (.lit ⟨"main","b"⟩ (.nat 6))) (primEvent .compare x (.nat 6)).2
   (localQuote.price + literalQuote.price + (primEvent .compare x (.nat 6)).1.price) := computes_prim (computes_loc rfl) computes_lit
 cases x with
 | tuple vs =>
   exact program_returns_whole rfl rfl (computes_caseOf_outside hc rfl)
 | case c j v =>
   exact program_returns_whole rfl rfl (computes_caseOf_outside hc rfl)
 | nat n =>
   by_cases h:n<6
   · have he : analyse [.nat n] order [(0,.lit ⟨"main","low"⟩ (.nat 6))] (some (.loc ⟨"main","rest"⟩ 0)) (primEvent .compare (.nat n) (.nat 6)).2
          =some (.eval [.tuple [],.nat n] (.lit ⟨"main","low"⟩ (.nat 6))) := by simp [primEvent,orderOf,h,order,analyse,findArm,Value.empty]
     have hh:=program_returns_whole (P:=program) (e:=body_main) rfl rfl (computes_caseOf hc he computes_lit)
     simpa [answer,Nat.max_eq_right (by omega: n≤6),price,localQuote,literalQuote,Quote.price,Quote.known] using hh
   · have he : analyse [.nat n] order [(0,.lit ⟨"main","low"⟩ (.nat 6))] (some (.loc ⟨"main","rest"⟩ 0)) (primEvent .compare (.nat n) (.nat 6)).2
          =some (.eval [.nat n] (.loc ⟨"main","rest"⟩ 0)) := by
       by_cases e:n=6 <;> simp [primEvent,orderOf,h,e,order,analyse,findArm]
     have hh:=program_returns_whole (P:=program) (e:=body_main) rfl rfl (computes_caseOf hc he (computes_loc rfl))
     simpa [answer,Nat.max_eq_left (by omega:6≤n),price,localQuote,literalQuote,Quote.price,Quote.known] using hh
#print axioms answer_run
#print axioms whole
end LoomE3.First02
