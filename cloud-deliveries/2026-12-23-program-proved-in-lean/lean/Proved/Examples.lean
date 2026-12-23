import Proved.General
import LoomE3.Programs.Sum
import LoomE3.Programs.Gcd
import LoomE3.Programs.Search
/-
The three programs of the text, with the whole behaviour in one statement: existence and uniqueness of the
outcome, the answer and the price for a grant that covers it, a cut for every other.
-/
namespace LoomE3

theorem Sum.whole (n : Nat) : Returns Sum.program (.nat n) (.nat (Sum.sumTo n)) (entryQuote.price + Sum.price n) :=
  returns_of_price (Sum.correct n)

theorem Gcd.whole (a b : Nat) : Returns Gcd.program (.tuple [.nat a, .nat b]) (.nat (Nat.gcd a b))
    (entryQuote.price + Gcd.entryPrice a b) := returns_of_price (Gcd.correct a b)

theorem Search.whole (x : Nat) (l : List Nat) : Returns Search.program (.tuple [.nat x, Search.encode l])
    (Search.answer (l.idxOf? x)) (entryQuote.price + Search.entryPrice x l) := returns_of_price (Search.correct x l)

end LoomE3
