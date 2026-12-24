import Shelf4.Rows.Claims609
namespace LoomE4.ShelfRows.Claims609
open RowsMath Classical
example (n:Nat) (rs:List Nat) : ValidClaim n rs ↔ (∀ r∈rs,r<2^(n+1)) := Iff.rfl
example (r w:Nat):DotClaim 0 r w=false:=rfl
example (n r w:Nat):DotClaim (n+1) r w=(DotClaim n r w ^^ (r.testBit n && w.testBit n)):=rfl
example (v:Value):
 (∃ σ k o,Runs program σ v k o∧o.result=.returned (.case ⟨"linear",2⟩ 0 (.tuple []))) ↔
 ∃ (n:Nat) (rs:List Nat) (w:Nat),v=.tuple [.nat n,.tuple (rs.map .nat),.nat 0,.nat w] ∧ (∀ r∈rs,r<2^(n+1)) ∧ w<2^n ∧ ∀ r∈rs, dot n r w=r.testBit n := satClaim v
example (v:Value):
 (∃ σ k o,Runs program σ v k o∧o.result=.returned (.case ⟨"linear",2⟩ 1 (.tuple []))) ↔
 ∃ (n:Nat) (rs:List Nat) (w:Nat),v=.tuple [.nat n,.tuple (rs.map .nat),.nat 1,.nat w] ∧ (∀ r∈rs,r<2^(n+1)) ∧ w<2^rs.length ∧ combine rs w=2^n := unsatClaim v
example (n:Nat) (rs:List Nat) (w:Nat) (hv:∀ r∈rs,r<2^(n+1)) (hw:w<2^n):
 Returns program (.tuple [.nat n,.tuple (rs.map .nat),.nat 0,.nat w])
 (if ∀ r∈rs,dot n r w=r.testBit n then .case ⟨"linear",2⟩ 0 (.tuple []) else .case ⟨"truth",2⟩ 0 (.tuple []))
 (entryQuote.price+Price.mainSatPrice n rs w) := priceClaim n rs w hv hw
example (n:Nat) (rs:List Nat) (w:Nat) (hv:∀ r∈rs,r<2^(n+1)) (hw:w<2^rs.length) {σ k o v}
 (h:Runs program σ (.tuple [.nat n,.tuple (rs.map .nat),.nat 1,.nat w]) k o) (hr:o.result=.returned v):
 v=(if combine rs w=2^n then .case ⟨"linear",2⟩ 1 (.tuple []) else .case ⟨"truth",2⟩ 0 (.tuple [])) :=
 returnedClaim n rs w hv hw h hr
example (w:Nat):combine [] w=0:=rfl
example (r:Nat) (rs:List Nat) (w:Nat):combine (r::rs) w=(if w.testBit 0 then r else 0)^^^combine rs (w>>>1):=rfl
example (n:Nat) (rs:List Nat) (hv:∀ r∈rs,r<2^(n+1)) (h:¬∃ x,x<2^n∧∀ r∈rs,dot n r x=r.testBit n):
 ∃ w<2^rs.length, combine rs w=2^n := inconsistent_has_combination n rs hv h
end LoomE4.ShelfRows.Claims609
