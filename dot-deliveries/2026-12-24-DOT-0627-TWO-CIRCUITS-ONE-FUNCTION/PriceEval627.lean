import CircuitRaw627
open LoomE4 LoomE4.Circuit627
set_option maxRecDepth 100000
set_option maxHeartbeats 40000000
def pc (x:Value):Nat × Nat := let p:=(rawExact x).2; (p.W,p.C)
-- carry
#eval pc (.tuple [(.nat 3),(.tuple [(.tuple [(.nat 0),(.nat 0),(.nat 1)]),(.tuple [(.nat 2),(.nat 0),(.nat 1)]),(.tuple [(.nat 0),(.nat 2),(.nat 4)]),(.tuple [(.nat 1),(.nat 3),(.nat 5)])]),(.tuple [(.tuple [(.nat 0),(.nat 0),(.nat 1)]),(.tuple [(.nat 0),(.nat 0),(.nat 2)]),(.tuple [(.nat 0),(.nat 1),(.nat 2)]),(.tuple [(.nat 1),(.nat 3),(.nat 4)]),(.tuple [(.nat 1),(.nat 6),(.nat 5)])])])
-- mux
#eval pc (.tuple [(.nat 3),(.tuple [(.tuple [(.nat 3),(.nat 0),(.nat 0)]),(.tuple [(.nat 0),(.nat 3),(.nat 1)]),(.tuple [(.nat 0),(.nat 0),(.nat 2)]),(.tuple [(.nat 1),(.nat 4),(.nat 5)])]),(.tuple [(.tuple [(.nat 2),(.nat 1),(.nat 2)]),(.tuple [(.nat 0),(.nat 0),(.nat 3)]),(.tuple [(.nat 2),(.nat 1),(.nat 4)])])])
-- one-of-65536
#eval pc (.tuple [(.nat 16),(.tuple [(.tuple [(.nat 0),(.nat 0),(.nat 1)]),(.tuple [(.nat 0),(.nat 16),(.nat 2)]),(.tuple [(.nat 0),(.nat 17),(.nat 3)]),(.tuple [(.nat 0),(.nat 18),(.nat 4)]),(.tuple [(.nat 0),(.nat 19),(.nat 5)]),(.tuple [(.nat 0),(.nat 20),(.nat 6)]),(.tuple [(.nat 0),(.nat 21),(.nat 7)]),(.tuple [(.nat 0),(.nat 22),(.nat 8)]),(.tuple [(.nat 0),(.nat 23),(.nat 9)]),(.tuple [(.nat 0),(.nat 24),(.nat 10)]),(.tuple [(.nat 0),(.nat 25),(.nat 11)]),(.tuple [(.nat 0),(.nat 26),(.nat 12)]),(.tuple [(.nat 0),(.nat 27),(.nat 13)]),(.tuple [(.nat 0),(.nat 28),(.nat 14)]),(.tuple [(.nat 0),(.nat 29),(.nat 15)])]),(.tuple [(.tuple [(.nat 2),(.nat 0),(.nat 0)])])])
-- unique-n8
#eval pc (.tuple [(.nat 8),(.tuple [(.tuple [(.nat 0),(.nat 0),(.nat 1)]),(.tuple [(.nat 0),(.nat 8),(.nat 2)]),(.tuple [(.nat 0),(.nat 9),(.nat 3)]),(.tuple [(.nat 0),(.nat 10),(.nat 4)]),(.tuple [(.nat 0),(.nat 11),(.nat 5)]),(.tuple [(.nat 0),(.nat 12),(.nat 6)]),(.tuple [(.nat 0),(.nat 13),(.nat 7)])]),(.tuple [(.tuple [(.nat 2),(.nat 0),(.nat 0)])])])
-- equal-n8
#eval pc (.tuple [(.nat 8),(.tuple [(.tuple [(.nat 0),(.nat 0),(.nat 1)]),(.tuple [(.nat 0),(.nat 8),(.nat 2)]),(.tuple [(.nat 0),(.nat 9),(.nat 3)]),(.tuple [(.nat 0),(.nat 10),(.nat 4)]),(.tuple [(.nat 0),(.nat 11),(.nat 5)]),(.tuple [(.nat 0),(.nat 12),(.nat 6)]),(.tuple [(.nat 0),(.nat 13),(.nat 7)])]),(.tuple [(.tuple [(.nat 0),(.nat 0),(.nat 1)]),(.tuple [(.nat 0),(.nat 8),(.nat 2)]),(.tuple [(.nat 0),(.nat 9),(.nat 3)]),(.tuple [(.nat 0),(.nat 10),(.nat 4)]),(.tuple [(.nat 0),(.nat 11),(.nat 5)]),(.tuple [(.nat 0),(.nat 12),(.nat 6)]),(.tuple [(.nat 0),(.nat 13),(.nat 7)])])])
-- bad-forward
#eval pc (.tuple [(.nat 2),(.tuple [(.tuple [(.nat 0),(.nat 0),(.nat 2)])]),(.tuple [])])
-- bad-not
#eval pc (.tuple [(.nat 2),(.tuple [(.tuple [(.nat 3),(.nat 0),(.nat 1)])]),(.tuple [])])
-- bad-op
#eval pc (.tuple [(.nat 2),(.tuple [(.tuple [(.nat 4),(.nat 0),(.nat 0)])]),(.tuple [])])
-- bad-zero
#eval pc (.tuple [(.nat 0),(.tuple []),(.tuple [])])
