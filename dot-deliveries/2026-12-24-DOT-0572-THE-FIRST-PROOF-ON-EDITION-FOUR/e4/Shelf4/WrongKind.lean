import Shelf4.Prim
namespace LoomE4
theorem wrongKind_none (op:PrimOp) (x y:Value)
    (h:¬∃ a b:Nat, x=.nat a ∧ y=.nat b) : (primEvent op x y).2=Value.none := by
  cases x <;> cases y <;> cases op <;> simp_all [primEvent]
#print axioms and_nat
#print axioms divmod_zero
#print axioms wrongKind_none
end LoomE4
