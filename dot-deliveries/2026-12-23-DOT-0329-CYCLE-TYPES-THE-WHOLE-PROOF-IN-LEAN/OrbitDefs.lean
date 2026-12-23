import Init
namespace SignedOrder

-- Abstract period transport for labeling and inverse; no assumption of target theorem.
def iterate {α : Type} (f : α → α) : Nat → α → α
  | 0,x => x
  | k+1,x => f (iterate f k x)

end SignedOrder
