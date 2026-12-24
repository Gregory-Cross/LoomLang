import LoomE3.Programs.Increasing
import LoomE3.Programs.SearchShort
open LoomE3
def cases525 : List (List Nat) := [[],[4],[1,2,3],[2,2,3],[3,1],[0,1],[1,3,3,5]]
#eval cases525.map fun xs =>
  let p := Increasing.price xs
  let result := (runFor Increasing.program none 10000 (start (Search.encode xs) p)).map fun o => (o.result,total o.trace)
  (xs, p, result)
#eval (runFor Increasing.program none 10000 (start (Search.encode [1,2,3]) ⟨99,4⟩)).map fun o => match o.result with | .cut _ => true | _ => false
#eval (runFor Increasing.program none 10000 (start (Search.encode [1,2,3]) ⟨100,3⟩)).map fun o => match o.result with | .cut _ => true | _ => false
