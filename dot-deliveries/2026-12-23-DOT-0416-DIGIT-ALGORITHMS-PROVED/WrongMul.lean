import Faults
open Digit
-- False instance of candidate correctness after discarding column carry.
example : value (badMul [true,true] [true,true]) = 9 := by decide
