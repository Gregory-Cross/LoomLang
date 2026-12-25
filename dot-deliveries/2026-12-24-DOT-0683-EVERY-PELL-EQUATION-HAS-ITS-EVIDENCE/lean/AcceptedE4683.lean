import Evidence683
import Shelf4.Pell.Acceptance
namespace LoomE4.Pell683
open LoomE3.Pell LoomE3.Pell501 LoomE3.Pell683
theorem all_pell_e4_683 (d:Nat)(hn:∀ s:Nat,s*s≠d):
 ∃ s x y rs p, floorBound d s ∧ checkedRows d s (LoomE3.Pell.start s) rs ∧
   rs.length<2*d ∧ properSolution683 d x y ∧
   Returns ShelfPell.program (ShelfPell.inputV d s x y rs) ShelfPell.yes p ∧
   ∃ o,Runs ShelfPell.program none (ShelfPell.inputV d s x y rs) p o ∧ o.result=.returned ShelfPell.yes:=by
 obtain ⟨s,x,y,rs,hf,hrows,ha,hlen,hsol⟩:=evidence_exists683 d hn
 obtain ⟨p,hp⟩:=ShelfPell.acceptsAnswer d s x y rs (root_pos683 hf) hf hrows ha
 obtain ⟨o,ho,_,hret,_⟩:=hp p
 exact ⟨s,x,y,rs,p,hf,hrows,hlen,hsol,hp,o,ho,(hret ⟨Nat.le_refl _,Nat.le_refl _⟩).1⟩
#print axioms all_pell_e4_683
end LoomE4.Pell683
