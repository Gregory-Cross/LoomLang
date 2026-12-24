import PrimeProgram
namespace LoomE3.ShelfPrime
def children : Expr → List Expr
  | .loc .. | .lit .. => []
  | .letIn _ a b | .prim _ _ a b | .get _ a b => [a,b]
  | .call _ _ xs | .tup _ xs => xs
  | .cas _ _ _ x | .len _ x => [x]
  | .caseOf _ x _ arms fallback => x :: (arms.map Prod.snd ++ fallback.toList)
def walkPath (e : Expr) : List Nat → Option Expr
  | [] => some e
  | j::js => (children e)[j]?.bind (fun x => walkPath x js)
def sourceAt (e : Expr) (path : List Nat) : Expr :=
  (walkPath e path).getD (.lit ⟨"missing","missing"⟩ .empty)
end LoomE3.ShelfPrime
