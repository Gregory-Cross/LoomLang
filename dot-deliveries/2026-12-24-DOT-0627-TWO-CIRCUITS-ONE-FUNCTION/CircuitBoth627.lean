import CircuitRaw627
namespace LoomE4.Circuit627
theorem no_exists_iff (n:Nat)(a b:List Gate):
 (∃ j,answer n a b=no j) ↔ ∃ j<2^n,bitOut n j a≠bitOut n j b := by
 constructor
 · rintro ⟨j,h⟩
   obtain ⟨hj,hd⟩:=answer_no n a b j h
   exact ⟨j,hj,hd⟩
 · rintro ⟨j,hj,hd⟩
   have hz:packedOut n a ^^^ packedOut n b≠0:=by
     intro hh
     have hEq:=congrArg (fun x=>x^^^packedOut n b) hh
     have he:packedOut n a=packedOut n b:=by simpa [Nat.xor_assoc] using hEq
     exact hd ((equal_iff n a b).1 he j hj)
   exact ⟨Network.findMask n (packedOut n a ^^^ packedOut n b) 0,by simp [answer,answerMask,hz,no]⟩
#print axioms no_exists_iff
end LoomE4.Circuit627
