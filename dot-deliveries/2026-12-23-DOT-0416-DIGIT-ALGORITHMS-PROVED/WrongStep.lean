import Faults
open Digit
-- False instance of remainder bound after requiring strict comparison.
example : (badStep 1 3 true).2 < 3 := by decide
