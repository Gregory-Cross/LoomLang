import Shelf4.Rows.Whole
import Shelf4.Rows.MainSatCost
import Shelf4.Rows.MainUnsatCost
namespace LoomE4.ShelfRows.Claims609
open RowsMath Classical
def ValidClaim (n:Nat) (rs:List Nat):Prop:=Valid n rs
def DotClaim (n r w:Nat):Bool:=RowsMath.dot n r w
theorem satClaim (v:Value):
 (∃ σ k o,Runs program σ v k o ∧ o.result=.returned yesSat) ↔
 ∃ n rs w,v=question n rs 0 w ∧ Valid n rs ∧ RowsMath.Solves n rs w :=
 sat_any_iff v
theorem unsatClaim (v:Value):
 (∃ σ k o,Runs program σ v k o ∧ o.result=.returned yesUnsat) →
 ∃ n rs w,v=question n rs 1 w ∧ Valid n rs ∧ w<2^rs.length := by
  intro h
  obtain ⟨n,rs,w,e,hv,hw,_⟩:=(unsat_any_iff v).1 h
  exact ⟨n,rs,w,e,hv,hw⟩
theorem priceClaim (n:Nat) (rs:List Nat) (w:Nat) (hv:Valid n rs) (hw:w<2^n):
 Returns program (question n rs 0 w) (if ∀ r∈rs,dot n r w=r.testBit n then yesSat else no)
   (entryQuote.price+Price.mainSatPrice n rs w) :=
 Price.mainSatReturns n rs w hv hw
theorem returnedClaim (n:Nat) (rs:List Nat) (w:Nat) (hv:Valid n rs) (hw:w<2^rs.length)
 {σ k o v} (h:Runs program σ (question n rs 1 w) k o) (hr:o.result=.returned v):
 v=(if combine rs w=2^n then yesUnsat else no) :=
 unsat_any_return n rs w hv hw h hr
end LoomE4.ShelfRows.Claims609
