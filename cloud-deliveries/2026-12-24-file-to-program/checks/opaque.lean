import LoomE4.Decode
open LoomE4.Decode
-- the smallest cases
example : (J.str "b" == J.str "b") = true := by decide +kernel
example : (J.null == J.null) = true := by rfl
example : ((none : Option J) == none) = true := by rfl
example : (Entry.nat 3 == Entry.nat 3) = true := by decide +kernel
