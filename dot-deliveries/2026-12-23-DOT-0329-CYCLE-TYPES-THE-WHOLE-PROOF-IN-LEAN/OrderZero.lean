import OrderDefs
namespace SignedOrder
theorem zeroShift (r m i r' m' i' : Int) (h : zBefore r m i r' m' i') :
    zBefore (r-1) m i (r'-1) m' i' := by
  cases h with
  | inl h => exact Or.inl (Int.sub_lt_sub_right h 1)
  | inr h => exact Or.inr ⟨congrArg (fun v : Int => v-1) h.1,h.2⟩

theorem zeroLastToA (m i m' i' : Int) (h : zBefore 1 m i 1 m' i') :
    aBefore m i m' i' := by
  exact (h.resolve_left (Int.lt_irrefl 1)).2

#print axioms zeroShift
#print axioms zeroLastToA
end SignedOrder
