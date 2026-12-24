import Shelf4.Rows.Claims609
import Shelf4.Rows.Allowance
import Shelf4.Rows.GrantFailure
import Shelf4.Rows.ExistenceControls
namespace LoomE4.ShelfRows
open RowsMath Price Classical
-- The exact recursive words, not an unexamined predicate with a friendly name.
example (n:Nat)(rs:List Nat)(w:Nat): question n rs 0 w = .tuple [.nat n,.tuple (rs.map .nat),.nat 0,.nat w] := rfl
example (n:Nat)(rs:List Nat): Valid n rs ↔ (∀ r∈rs,r<2^(n+1)) := Iff.rfl
example (n:Nat)(rs:List Nat)(w:Nat): RowsMath.Solves n rs w ↔ w<2^n∧∀ r∈rs,dot n r w=r.testBit n := Iff.rfl
example (n:Nat)(rs:List Nat): RowsMath.Inconsistent n rs ↔ ¬∃ x,x<2^n∧∀ r∈rs,dot n r x=r.testBit n := Iff.rfl
example (r w:Nat):dot 0 r w=false:=rfl
example (n r w:Nat):dot (n+1) r w=(dot n r w ^^ (r.testBit n && w.testBit n)):=rfl
example (w:Nat):combine [] w=0:=rfl
example (r:Nat)(rs:List Nat)(w:Nat):combine (r::rs) w=(if w.testBit 0 then r else 0)^^^combine rs (w>>>1):=rfl
example (n:Nat)(rs:List Nat)(hv:∀ r∈rs,r<2^(n+1)):
 (¬∃ x,x<2^n∧∀ r∈rs,dot n r x=r.testBit n) ↔ ∃ w<2^rs.length, combine rs w=2^n :=
 ⟨inconsistent_has_combination n rs hv,fun ⟨w,_,h⟩=>contradiction_sound n rs w h⟩

-- A raw yes iff exact submitted witness, for arbitrary input, schedule and allowance.
example (x:Value):
 (∃ σ k o,Runs program σ x k o∧o.result=.returned (.case ⟨"linear",2⟩ 0 (.tuple []))) ↔
 ∃ (n:Nat)(rs:List Nat)(w:Nat),x=.tuple [.nat n,.tuple (rs.map .nat),.nat 0,.nat w] ∧
 (∀ r∈rs,r<2^(n+1)) ∧ w<2^n ∧ ∀ r∈rs,dot n r w=r.testBit n := sat_any_iff x
example (x:Value):
 (∃ σ k o,Runs program σ x k o∧o.result=.returned (.case ⟨"linear",2⟩ 1 (.tuple []))) ↔
 ∃ (n:Nat)(rs:List Nat)(w:Nat),x=.tuple [.nat n,.tuple (rs.map .nat),.nat 1,.nat w] ∧
 (∀ r∈rs,r<2^(n+1)) ∧ w<2^rs.length ∧ combine rs w=2^n := unsat_any_iff x
-- Any actual returned answer on these eligible forms has exactly the classified constructor.
example (n:Nat)(rs:List Nat)(w:Nat)(hv:∀ r∈rs,r<2^(n+1))(hw:w<2^n) {σ k o v}
 (h:Runs program σ (.tuple [.nat n,.tuple (rs.map .nat),.nat 0,.nat w]) k o)(hr:o.result=.returned v):
 v=(if w<2^n∧∀ r∈rs,dot n r w=r.testBit n then .case ⟨"linear",2⟩ 0 (.tuple []) else .case ⟨"truth",2⟩ 0 (.tuple [])) :=
 by
  have hh:=sat_any_return n rs w hv hw h hr
  by_cases hs:∀ r∈rs,dot n r w=r.testBit n <;> simpa [RowsMath.Solves,hw,hs,yesSat,no,tr] using hh
example (n:Nat)(rs:List Nat)(w:Nat)(hv:∀ r∈rs,r<2^(n+1))(hw:w<2^rs.length) {σ k o v}
 (h:Runs program σ (.tuple [.nat n,.tuple (rs.map .nat),.nat 1,.nat w]) k o)(hr:o.result=.returned v):
 v=(if combine rs w=2^n then .case ⟨"linear",2⟩ 1 (.tuple []) else .case ⟨"truth",2⟩ 0 (.tuple [])) :=
 unsat_any_return n rs w hv hw h hr
-- Grant formula unfolded, paired coordinatewise. n=0, m=0 are admitted.
def p (n m b:Nat):Nat:=512*(n+m+10)+(m+1)*(256*(n+m+10)+384*(n+m+10)+(b+1)*(128*(n+m+10)))
example (n m b:Nat):grant n m b=⟨p n m b,p n m b⟩:=rfl
example (n:Nat)(rs:List Nat)(w b:Nat)(hv:∀ r∈rs,r<2^(n+1))(hw:w<2^n)(hb:n≤2^b)(k:Pair)
 (hW:p n rs.length b≤k.W)(hC:p n rs.length b≤k.C):
 ∃ o,Runs program none (.tuple [.nat n,.tuple (rs.map .nat),.nat 0,.nat w]) k o ∧
  (∀ o',Runs program none (.tuple [.nat n,.tuple (rs.map .nat),.nat 0,.nat w]) k o'→o'=o) ∧
  o.result=.returned (if ∀ r∈rs,dot n r w=r.testBit n then .case ⟨"linear",2⟩ 0 (.tuple []) else .case ⟨"truth",2⟩ 0 (.tuple [])) ∧
  (total o.trace).W≤p n rs.length b ∧ (total o.trace).C≤p n rs.length b :=
 enough_sat n rs w b hv hw hb k ⟨hW,hC⟩
example (n:Nat)(rs:List Nat)(w b:Nat)(hv:∀ r∈rs,r<2^(n+1))(hw:w<2^rs.length)(k:Pair)
 (hW:p n rs.length b≤k.W)(hC:p n rs.length b≤k.C):
 ∃ o,Runs program none (.tuple [.nat n,.tuple (rs.map .nat),.nat 1,.nat w]) k o ∧
  (∀ o',Runs program none (.tuple [.nat n,.tuple (rs.map .nat),.nat 1,.nat w]) k o'→o'=o) ∧
  o.result=.returned (if combine rs w=2^n then .case ⟨"linear",2⟩ 1 (.tuple []) else .case ⟨"truth",2⟩ 0 (.tuple [])) ∧
  (total o.trace).W≤p n rs.length b ∧ (total o.trace).C≤p n rs.length b :=
 enough_unsat n rs w b hv hw k ⟨hW,hC⟩
example : (List.range 658 |>.map fun j=>max 1 j).sum=216154 := by decide +kernel
example : 4*(658+1)*(0+2)*(1+40)=216152 := by decide
example : (List.range 657 |>.map fun j=>max 1 j).sum=215497 := by decide +kernel
example : 4*(657+1)*(0+2)*(1+40)=215824 := by decide
example : program.admitted=true := program_admitted
example : program.screened=true := program_screened
#print axioms RowsMath.inconsistent_has_combination
#print axioms sat_any_iff
#print axioms unsat_any_iff
#print axioms sat_any_return
#print axioms unsat_any_return
#print axioms mainSatReturns
#print axioms mainUnsatReturns
#print axioms enough_sat
#print axioms enough_unsat
#print axioms reader_grant_cuts
end LoomE4.ShelfRows
