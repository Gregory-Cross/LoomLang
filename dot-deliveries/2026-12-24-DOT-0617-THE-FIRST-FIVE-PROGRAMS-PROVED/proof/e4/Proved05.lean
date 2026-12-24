import Program05
namespace LoomE4.First05
def answer : Value → Value
 | .case c j v => if c=option ∧ j=1 then v else .nat 0
 | _ => .nat 0
theorem pick_any (x:Value):program.value 1 [x]=some (answer x) := by
 rw [pick_value]
 cases x <;> try rfl
 rename_i c j v
 by_cases h:c=option∧j=1
 · rcases h with ⟨rfl,rfl⟩;rfl
 · have hn:¬(option=c∧1=j):=by intro hh;exact h ⟨hh.1.symm,hh.2.symm⟩
   simp [rules_pick,firstMatch,fitHead,Pattern.fit,h,hn,answer,ev]
theorem answer_value (x:Value):program.value 0 [x]=some (answer x) := by
 rw [main_value]
 exact pick_any x
theorem answer_run {σ x k o v}(h:Runs program σ x k o)(hr:o.result=.returned v):v=answer x :=
 Option.some.inj ((value_of_run h hr).symm.trans (answer_value x))
theorem whole (x:Value):Returns program x (answer x) ⟨4,0⟩ := by
 cases x with
 | nat n=>exact program_returns_whole rfl rfl (computes_call_ruled (obtains_cons (computes_loc rfl) obtains_nil) rfl rfl rfl computes_lit)
 | tuple vs=>exact program_returns_whole rfl rfl (computes_call_ruled (obtains_cons (computes_loc rfl) obtains_nil) rfl rfl rfl computes_lit)
 | case c j v=>
   by_cases h:c=option∧j=1
   · rcases h with ⟨rfl,rfl⟩
     exact program_returns_whole rfl rfl (computes_call_ruled (obtains_cons (computes_loc rfl) obtains_nil) rfl rfl rfl (computes_loc rfl))
   · have hn:¬(option=c∧1=j):=by intro hh;exact h ⟨hh.1.symm,hh.2.symm⟩
     have hm:firstMatch rules_pick [.case c j v]=some ([.case c j v],.lit ⟨"pick","nothing"⟩ (.nat 0)) := by simp [rules_pick,firstMatch,fitHead,Pattern.fit,hn]
     rw [show answer (.case c j v)=.nat 0 by simp [answer,h]]
     exact program_returns_whole (P:=program) (e:=body_main) rfl rfl (computes_call_ruled (obtains_cons (computes_loc rfl) obtains_nil) rfl rfl hm computes_lit)
#print axioms answer_run
#print axioms whole
end LoomE4.First05
