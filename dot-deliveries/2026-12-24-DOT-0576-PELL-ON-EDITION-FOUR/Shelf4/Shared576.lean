import Shelf4.Prim
namespace LoomE4
-- No program name or number occurs here; one resolved call or arithmetic primitive.
theorem value_mul_body {P:Program} {f:Nat} {s u v:Site} (a b:Nat)
    (h:P.value f [.nat a,.nat b] =
      ev P.value [.nat a,.nat b] (.prim s .mul (.loc u 0) (.loc v 1))) :
    P.value f [.nat a,.nat b]=some (.nat (a*b)) := by
  rw [h]
  rfl
theorem ev_cas {call:Nat→List Value→Option Value} {env:List Value} {s:Site} {c:Choice} {j:Nat} {e:Expr} :
    ev call env (.cas s c j e) = (ev call env e).bind (fun v=>some (.case c j v)) := by rw [ev]
theorem call_value_nat {P:Program} {f:Nat} {x y:Nat} {s u v:Site}
    (h:P.value f [.nat x,.nat y]=some (.nat (x*y))) :
    ev P.value [] (.call s f [(.lit u (.nat x)),(.lit v (.nat y))])=some (.nat (x*y)) := by
  simp [ev_call,evs,ev_lit,h]
end LoomE4
