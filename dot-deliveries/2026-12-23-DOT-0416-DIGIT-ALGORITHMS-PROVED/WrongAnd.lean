import Faults
open Digit
-- False instance of candidate correctness after replacement of AND by OR.
example : value (badAnd [false] [true]) = 0 := by decide
