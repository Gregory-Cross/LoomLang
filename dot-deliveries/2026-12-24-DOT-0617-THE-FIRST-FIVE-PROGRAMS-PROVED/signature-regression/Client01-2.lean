import Proved01
import Proved02
import Proved03
import Proved04
import Proved05
open LoomE4
example : ∀ {σ:Schedule} {x:Value} {k:Pair} {o:Outcome} {v:Value}, Runs First01.program σ x k o → o.result=.returned v → v=(match x with | .nat n=>.nat (n+2) | _=>.nat 0) := @First01.answer_run
