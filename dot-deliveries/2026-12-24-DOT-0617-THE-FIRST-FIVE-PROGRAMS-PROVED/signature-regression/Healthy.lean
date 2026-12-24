import Proved01
import Proved02
import Proved03
import Proved04
import Proved05
open LoomE4
example : ∀ {σ:Schedule} {x:Value} {k:Pair} {o:Outcome} {v:Value}, Runs First01.program σ x k o → o.result=.returned v → v=(match x with | .nat n=>.nat (n+2) | _=>.case ⟨"option",2⟩ 0 (.tuple [])) := @First01.answer_run
example : ∀ {σ:Schedule} {x:Value} {k:Pair} {o:Outcome} {v:Value}, Runs First02.program σ x k o → o.result=.returned v → v=(match x with | .nat n=>.nat (max n 6) | _=>.case ⟨"option",2⟩ 0 (.tuple [])) := @First02.answer_run
example : ∀ {σ:Schedule} {x:Value} {k:Pair} {o:Outcome} {v:Value}, Runs First03.program σ x k o → o.result=.returned v → v=(match x with | .nat n=>.nat (First03.total n) | _=>.case ⟨"option",2⟩ 0 (.tuple [])) := @First03.answer_run
example : ∀ {σ:Schedule} {x:Value} {k:Pair} {o:Outcome} {v:Value}, Runs First04.program σ x k o → o.result=.returned v → v=(match x with | .tuple vs=>First04.sumFields vs | _=>.case ⟨"option",2⟩ 0 (.tuple [])) := @First04.answer_run
example : ∀ {σ:Schedule} {x:Value} {k:Pair} {o:Outcome} {v:Value}, Runs First05.program σ x k o → o.result=.returned v → v=(match x with | .case c j p=>if c=⟨"option",2⟩ ∧ j=1 then p else .nat 0 | _=>.nat 0) := @First05.answer_run
#print axioms First01.answer_run
#print axioms First02.answer_run
#print axioms First03.answer_run
#print axioms First04.answer_run
#print axioms First05.answer_run
