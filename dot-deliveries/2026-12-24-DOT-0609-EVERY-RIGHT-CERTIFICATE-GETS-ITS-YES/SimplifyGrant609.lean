import Shelf4.Rows.Allowance
namespace LoomE4.ShelfRows.Price
set_option maxRecDepth 100000
set_option maxHeartbeats 2000000
theorem grant_simple (n m b:Nat):
    grant n m b = ⟨128*(n+m+10)*(4+(m+1)*(b+6)),128*(n+m+10)*(4+(m+1)*(b+6))⟩ := by
  let D:=n+m+10
  have h:256*D+384*D+(b+1)*(128*D)=(b+6)*(128*D):=by
    calc
      _=5*(128*D)+(b+1)*(128*D) := by rw [←Nat.mul_assoc 5 128 D];omega
      _=(5+(b+1))*(128*D) := (Nat.add_mul 5 (b+1) (128*D)).symm
      _=_ := by congr 1;omega
  have h2:512*D=4*(128*D):=by rw [←Nat.mul_assoc]
  have he:512*D+(m+1)*(256*D+384*D+(b+1)*(128*D))=128*D*(4+(m+1)*(b+6)):=by
    calc
      _=4*(128*D)+(m+1)*((b+6)*(128*D)) := by rw [h,h2]
      _=(4+(m+1)*(b+6))*(128*D) := by simp only [Nat.add_mul,Nat.mul_assoc]
      _=_ := Nat.mul_comm _ _
  apply Pair.ext' <;> exact he
#print axioms grant_simple
end LoomE4.ShelfRows.Price
