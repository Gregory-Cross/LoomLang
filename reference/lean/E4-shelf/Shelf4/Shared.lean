import Shelf4.Prim
/-
Lemmas that more than one program uses.
-/
namespace LoomE4
theorem value_mul_body {P:Program} {f:Nat} {s u v:Site} (a b:Nat)
    (h:P.value f [.nat a,.nat b] =
      ev P.value [.nat a,.nat b] (.prim s .mul (.loc u 0) (.loc v 1))) :
    P.value f [.nat a,.nat b]=some (.nat (a*b)) := by
  rw [h]
  rfl
theorem ev_cas {call:Nat→List Value→Option Value} {env:List Value} {s:Site} {c:Choice} {j:Nat} {e:Expr} :
    ev call env (.cas s c j e) = (ev call env e).bind (fun v=>some (.case c j v)) := by rw [ev]
end LoomE4
