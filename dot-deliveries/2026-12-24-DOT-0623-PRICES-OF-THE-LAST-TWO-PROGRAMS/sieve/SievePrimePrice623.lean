import SievePrice623
import Shelf4.Count.Proved
namespace LoomE4.SievePrice623
open CountGenerated
theorem whole_prime (n:Nat) :
 Returns program (.nat n) (.nat (Count.primesBelow n).length) (price (.nat n)) := by
 obtain ⟨p,h⟩ := ShelfCount.countReturns n
 have hu := Behaves.unique (whole (.nat n)) h
 have he := End.returned.inj hu.1
 rw [← he]
 exact whole (.nat n)

theorem every_covering_grant (n:Nat) (k:Pair) (hk:price (.nat n)≤k) :
 ∃ o, Runs program none (.nat n) k o ∧
    (∀ o', Runs program none (.nat n) k o'→o'=o) ∧
    o.result=.returned (.nat (Count.primesBelow n).length) ∧
    total o.trace=price (.nat n) ∧ k=price (.nat n)+o.bal := by
 obtain ⟨o,hr,hu,hret,_⟩ := whole_prime n k
 exact ⟨o,hr,hu,hret hk⟩
#print axioms ShelfCount.countReturns
#print axioms whole_prime
#print axioms every_covering_grant
end LoomE4.SievePrice623
