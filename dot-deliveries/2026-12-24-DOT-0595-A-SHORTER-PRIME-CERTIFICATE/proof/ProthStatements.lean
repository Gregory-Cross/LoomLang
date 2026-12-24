import Shelf4.Proth.Cost
open LoomE4 ProthGenerated LoomE4.ProthShelf LoomE4.ProthShelf.Price

example {x σ k o} (h : Runs program σ x k o) (hr : o.result=.returned (.nat 1)) :
    ∃ n c e a:Nat,x=input n c e a ∧ Good n c e a ∧ LoomE3.ShelfPrime.PrimeNat n :=
  prothYes h hr
example (x:Value) :
    (∃ σ k o,Runs program σ x k o ∧ o.result=.returned (.nat 1)) ↔
    ∃ n c e a:Nat,x=input n c e a ∧ Good n c e a := yes_iff_good x
example (x:Value) : ∃ v,Returns program x v (allowance x) := allowance_returns x
example {x v p} (hr:Returns program x v p) : p=allowance x := allowance_unique hr
example {n k e a:Nat} (h:Good n k e a) :
    Returns program (input n k e a) (.nat 1) (certificatePrice n k e a) := exactGoodPrice h
#print axioms prothYes
#print axioms yes_iff_good
#print axioms allowance_returns
#print axioms allowance_unique
