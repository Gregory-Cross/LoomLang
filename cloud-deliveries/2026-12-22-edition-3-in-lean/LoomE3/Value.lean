/-
Values of edition 3, and the size that a header shows.

Convention of these files. A sentence after `SOURCE` is copied from a page of the repository, whose
name stands before it; `scripts/check_quotes.py` looks each one up. `CHOICE n` points to entry n of
CHOICES.md, where the pages left something open or where the model leaves something out.
-/
namespace LoomE3

/-- A choice.
SOURCE docs/spec/evaluator/CASE.md: "A *choice* is declared as `name has k cases`, numbered from zero, and its identity is its name and its count together" -/
structure Choice where
  name : String
  count : Nat
deriving DecidableEq, Repr

/-- The values.
SOURCE reference/ocaml/PROGRAM-INPUT.md: "the finite set of values the document writes: naturals, tuples and cases"
SOURCE docs/spec/evaluator/GET.md: "A *tuple* is several values in fixed positions; it never changes and is read by position"
SOURCE docs/spec/evaluator/CASE.md: "A *case* `name.j(v)` is one value marked as case j of a declared choice"
CHOICE 1: a value here is its content; the names of nodes are left out. -/
inductive Value where
  | nat (n : Nat)
  | tuple (fields : List Value)
  | case (choice : Choice) (number : Nat) (payload : Value)
deriving Repr

/-- SOURCE compiler/m2/editions/E3/EDITION.md: "Resolve option/2, order/3, truth/2 then unique declarations in UTF-8 byte order, indices from zero." -/
def option : Choice := ⟨"option", 2⟩
@[inherit_doc option] def order : Choice := ⟨"order", 3⟩
@[inherit_doc option] def truth : Choice := ⟨"truth", 2⟩

/-- The empty tuple `⟨⟩`. -/
def Value.empty : Value := .tuple []

/-- The built-in none.
SOURCE docs/spec/evaluator/GET.md: "The *built-in none* is `none`, the built-in `option.none` holding the empty tuple (L04, decided), case 0 of option (L05), written `option.0(⟨⟩)`." -/
def Value.none : Value := .case option 0 .empty

/-- Number of binary digits.
SOURCE compiler/m2/editions/E3/EDITION.md: "For natural x let bits(x) be binary length with bits(0)=1." -/
def bits (n : Nat) : Nat := if n = 0 then 1 else Nat.log2 n + 1

/-- What a value adds to the price of an event that receives it.
SOURCE compiler/m2/editions/E3/EDITION.md: "h for natural width or one on every tuple and every case" -/
def Value.h : Value → Nat
  | .nat n => bits n
  | .tuple _ => 1
  | .case _ _ _ => 1

end LoomE3
