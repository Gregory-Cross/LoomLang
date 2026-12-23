import OrderDefs
namespace SignedOrder
theorem aToBReverses (m i m' i' : Int) (h : aBefore m i m' i') :
    bBefore m' i' m i := by
  cases h with
  | inl h => exact Or.inl h
  | inr h => exact Or.inr ⟨h.1.symm,h.2⟩

theorem bToZeroReverses (m i m' i' : Int) (h : bBefore m i m' i') :
    zBefore (m'-2) m' i' (m-2) m i := by
  cases h with
  | inl h => exact Or.inl (Int.sub_lt_sub_right h 2)
  | inr h => exact Or.inr ⟨congrArg (fun v : Int => v-2) h.1.symm, Or.inr ⟨h.1.symm,h.2⟩⟩
#print axioms aToBReverses
#print axioms bToZeroReverses
end SignedOrder
