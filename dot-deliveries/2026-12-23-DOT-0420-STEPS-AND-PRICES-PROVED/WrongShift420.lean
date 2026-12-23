import Faults420
open Digit
example : (badLeftOrder [true] [false,true]).1 = shl [true] [false,true] := by decide
