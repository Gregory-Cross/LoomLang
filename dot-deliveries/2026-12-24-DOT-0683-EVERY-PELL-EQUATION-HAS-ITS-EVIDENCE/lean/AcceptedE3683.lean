import Evidence683
import Shelf.Pell.Least
namespace LoomE3.Pell683
open Pell Pell501
theorem all_pell_e3_683 (d:Nat)(hn:∀ s:Nat,s*s≠d):
 ∃ s x y rs p, floorBound d s ∧ checkedRows d s (LoomE3.Pell.start s) rs ∧
   rs.length<2*d ∧ properSolution683 d x y ∧
   Returns Shelf10.shelf (Shelf10.inputV d s x y rs) ShelfPell.least p ∧
   ∃ o,Runs Shelf10.shelf none (Shelf10.inputV d s x y rs) p o ∧ o.result=.returned ShelfPell.least:=by
 obtain ⟨s,x,y,rs,hf,hrows,ha,hlen,hsol⟩:=evidence_exists683 d hn
 have hyes:Shelf10.shelf.value Shelf10.shelf.entry [Shelf10.inputV d s x y rs]=some ShelfPell.least:=
   (ShelfPell.least_iff d s x y rs).2 ⟨hf,hrows,ha⟩
 obtain ⟨p,hp⟩:=returns_of_value hyes
 obtain ⟨o,ho,_,hret,_⟩:=hp p
 exact ⟨s,x,y,rs,p,hf,hrows,hlen,hsol,hp,o,ho,(hret ⟨Nat.le_refl _,Nat.le_refl _⟩).1⟩
#print axioms all_pell_e3_683
end LoomE3.Pell683
