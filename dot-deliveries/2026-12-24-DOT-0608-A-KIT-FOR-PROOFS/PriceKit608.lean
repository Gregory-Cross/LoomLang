import Kit608
namespace LoomE4.Kit608
-- Use to compose separate conservative bounds for sequential charged work.
theorem add_bound {a b A B:Pair} (ha:a≤A) (hb:b≤B):a+b≤A+B :=
 ⟨Nat.add_le_add ha.1 hb.1,Nat.add_le_add ha.2 hb.2⟩
-- Use for a primitive whose two operands are obtained from local binding positions.
theorem local_prim {P:Program} {env:List Value} {s r t:Site} {i j:Nat} {v w:Value} {op:PrimOp}
    (hi:env[i]?=some v) (hj:env[j]?=some w) :
    Computes P env (.prim s op (.loc r i) (.loc t j)) (primEvent op v w).2
      (localQuote.price + localQuote.price + (primEvent op v w).1.price) :=
 computes_prim (computes_loc hi) (computes_loc hj)
#print axioms add_bound
#print axioms local_prim
end LoomE4.Kit608
