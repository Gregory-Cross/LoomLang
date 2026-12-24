import Proved01
import Proved02
import Proved03
import Proved04
import Proved05
open LoomE4
example : ∀ {σ:Schedule} {x:Value} {k:Pair} {o:Outcome} {v:Value}, Runs First02.program σ x k o → o.result=.returned v → v=(match x with | .nat n=>.nat (max n 7) | _=>.case ⟨"option",2⟩ 0 (.tuple [])) := @First02.answer_run
