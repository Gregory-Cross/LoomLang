import Size
namespace LoomE4.Cost581
def mkcert (g : Nat) (rows : List Value) : Value :=
  .case pcertChoice 1 (.tuple [.nat g,.tuple rows])
def mkrow (q k t : Nat) (c : Value) : Value := .tuple [.nat q,.nat k,.nat t,c]
def mkclaim (n : Nat) (c : Value) : Value := .tuple [.nat n,.case claimChoice 0 c]
def reader1 : Value := mkclaim 11 (mkcert 2 [mkrow 2 1 5 leaf,mkrow 5 1 2 (mkcert 2 [mkrow 2 2 2 leaf])])
def reader2 : Value := .tuple [.nat 49,.case claimChoice 1 (.tuple [.nat 7,.nat 7])]
def reader3 : Value := mkclaim 17 (mkcert 3 [.tuple [.nat 2,.nat 4,.nat 8],mkrow 2 4 8 (.nat 65536)])
def reader4 : Value := .tuple [.nat 65536]
theorem reader1_size : size reader1=⟨4,0,⟨2,2,3⟩⟩ := by
  simp [reader1,mkcert,mkrow,mkclaim,leaf,size,D,width,widths,certSize,payloadSize,rowsSize,rowSize,cadd,coneLeaf,coneInternal,coneRow,czero,bits] <;> decide
theorem reader2_size : size reader2=⟨6,1,⟨0,0,0⟩⟩ := by
  simp [reader2,size,D,width,widths,certSize,payloadSize,rowsSize,rowSize,cadd,coneLeaf,coneInternal,coneRow,czero,bits] <;> decide
theorem reader3_size : size reader3=⟨17,0,⟨1,1,2⟩⟩ := by
  simp [reader3,mkcert,mkrow,mkclaim,size,D,width,widths,certSize,payloadSize,rowsSize,rowSize,cadd,coneLeaf,coneInternal,coneRow,czero,bits] <;> decide
theorem reader4_size : size reader4=⟨17,2,⟨0,0,0⟩⟩ := by
  simp [reader4,size,D,width,widths,czero,bits] <;> decide
theorem reader1_grant : bound reader1=⟨20409,1464⟩ := by rw [bound,reader1_size];rfl
theorem reader2_grant : bound reader2=⟨758,46⟩ := by rw [bound,reader2_size];rfl
theorem reader3_grant : bound reader3=⟨174127,10761⟩ := by rw [bound,reader3_size];rfl
theorem reader4_grant : bound reader4=⟨390,40⟩ := by rw [bound,reader4_size];rfl
#print axioms reader1_grant
#print axioms reader2_grant
#print axioms reader3_grant
#print axioms reader4_grant
end LoomE4.Cost581
