import Shelf4.Rows.Allowance
namespace LoomE4.ShelfRows.Price
open RowsMath Classical
example : ∃ o,Runs program none (question 0 [] 0 0) (grant 0 0 0) o ∧ o.result=.returned yesSat := by
 obtain ⟨o,h,_,hr,_⟩:=enough_sat 0 [] 0 0 (by simp [Valid]) (by decide) (by decide) _ ⟨Nat.le_refl _,Nat.le_refl _⟩
 exact ⟨o,h,by simpa using hr⟩
example : ∃ o,Runs program none (question 0 [] 1 0) (grant 0 0 0) o ∧ o.result=.returned no := by
 obtain ⟨o,h,_,hr,_⟩:=enough_unsat 0 [] 0 0 (by simp [Valid]) (by decide) _ ⟨Nat.le_refl _,Nat.le_refl _⟩
 exact ⟨o,h,by simpa [combine] using hr⟩
example : ∃ o,Runs program none (question 0 [1] 1 1) (grant 0 1 0) o ∧ o.result=.returned yesUnsat := by
 obtain ⟨o,h,_,hr,_⟩:=enough_unsat 0 [1] 1 0 (by simp [Valid]) (by decide) _ ⟨Nat.le_refl _,Nat.le_refl _⟩
 exact ⟨o,h,by simpa [combine] using hr⟩
example : ∃ o,Runs program none (question 1 [1] 0 1) (grant 1 1 0) o ∧ o.result=.returned no := by
 obtain ⟨o,h,_,hr,_⟩:=enough_sat 1 [1] 1 0 (by simp [Valid]) (by decide) (by decide) _ ⟨Nat.le_refl _,Nat.le_refl _⟩
 exact ⟨o,h,by simpa [dot,show (1:Nat).testBit 1=false by decide] using hr⟩
end LoomE4.ShelfRows.Price
