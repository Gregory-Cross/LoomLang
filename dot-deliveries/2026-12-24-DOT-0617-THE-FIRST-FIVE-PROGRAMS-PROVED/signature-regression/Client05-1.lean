import Proved01
import Proved02
import Proved03
import Proved04
import Proved05
open LoomE4
example : ∀ {σ:Schedule} {x:Value} {k:Pair} {o:Outcome} {v:Value}, Runs First05.program σ x k o → o.result=.returned v → v=(match x with | .case c j p=>if c=⟨"option",2⟩ ∧ j=0 then p else .nat 0 | _=>.nat 0) := @First05.answer_run
