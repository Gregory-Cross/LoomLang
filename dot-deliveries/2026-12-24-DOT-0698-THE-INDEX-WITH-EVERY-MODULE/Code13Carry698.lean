import Shelf.Code.Price.Allowance
import Shelf4.Carry
namespace LoomE3.CodeAllowance
open Bounds ShelfCode BothEditions
/-- Actual E3 program, not the rewritten E4 XOR program. -/
theorem enough_on4 {n m d : Nat} {G W : List (List Nat)} {c w : List Nat}
    (h : Formed n m G W c w) (k : LoomE4.Pair)
    (hk : (allowance n m d).on4 ≤ k) :
    ∃ o v, LoomE4.Runs program.on4 none (lift (mainInput n d G c w W)) k o ∧
      (∀ o', LoomE4.Runs program.on4 none (lift (mainInput n d G c w W)) k o' → o' = o) ∧
      o.result = .returned (lift v) ∧ LoomE4.total o.trace ≤ (allowance n m d).on4 := by
  obtain ⟨v,p,hp,hb⟩ := returns_within n m d G W c w h
  have hprice : p ≤ allowance n m d := leT hb (sharp_le n m d)
  have hprice4 : p.on4 ≤ (allowance n m d).on4 := ⟨hprice.1,hprice.2⟩
  have hp4 := Behaves.carry hp
  obtain ⟨o,ho,hu,hfinish,_⟩ := hp4 k
  obtain ⟨hr,ht,_⟩ := hfinish ⟨Nat.le_trans hprice4.1 hk.1,Nat.le_trans hprice4.2 hk.2⟩
  exact ⟨o,v,ho,hu,hr,ht ▸ hprice4⟩
end LoomE3.CodeAllowance
#print axioms LoomE3.CodeAllowance.enough_on4
