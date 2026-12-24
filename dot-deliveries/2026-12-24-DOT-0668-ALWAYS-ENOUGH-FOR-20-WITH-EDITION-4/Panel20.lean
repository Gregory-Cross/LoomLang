import Price20
open LoomE4 LoomE4.Ramsey668
set_option maxRecDepth 100000
set_option maxHeartbeats 100000000
#eval ("shelf1",price20 (.tuple [(.nat 5),(.nat 3),(.nat 3),(.tuple [(.nat 18),(.nat 5),(.nat 10),(.nat 20),(.nat 9)])]) 128)
#eval ("shelf2",price20 (.tuple [(.nat 5),(.nat 3),(.nat 3),(.tuple [(.nat 22),(.nat 5),(.nat 11),(.nat 20),(.nat 9)])]) 128)
#eval ("n0g0s1t1",price20 (.tuple [(.nat 0),(.nat 1),(.nat 1),(.tuple [])]) 128)
#eval ("n1g0s1t1",price20 (.tuple [(.nat 1),(.nat 1),(.nat 1),(.tuple [(.nat 0)])]) 128)
#eval ("n2g0s2t2",price20 (.tuple [(.nat 2),(.nat 2),(.nat 2),(.tuple [(.nat 0),(.nat 0)])]) 128)
#eval ("n2g1s2t2",price20 (.tuple [(.nat 2),(.nat 2),(.nat 2),(.tuple [(.nat 2),(.nat 1)])]) 128)
#eval ("wrongdiag5",price20 (.tuple [(.nat 5),(.nat 3),(.nat 3),(.tuple [(.nat 1),(.nat 0),(.nat 0),(.nat 0),(.nat 0)])]) 128)
#eval ("wrongasym5",price20 (.tuple [(.nat 5),(.nat 3),(.nat 3),(.tuple [(.nat 2),(.nat 0),(.nat 0),(.nat 0),(.nat 0)])]) 128)
#eval ("wrongwide5",price20 (.tuple [(.nat 5),(.nat 3),(.nat 3),(.tuple [(.nat 0),(.nat 0),(.nat 0),(.nat 0),(.nat 256)])]) 128)
#eval ("wrongthreshold5",price20 (.tuple [(.nat 5),(.nat 0),(.nat 3),(.tuple [(.nat 0),(.nat 0),(.nat 0),(.nat 0),(.nat 0)])]) 128)
#eval ("draw17-4",price20 (.tuple [(.nat 17),(.nat 18),(.nat 19),(.tuple [(.nat 61184),(.nat 83664),(.nat 53936),(.nat 16000),(.nat 5062),(.nat 47172),(.nat 78898),(.nat 13598),(.nat 65169),(.nat 120095),(.nat 76747),(.nat 21801),(.nat 35836),(.nat 1513),(.nat 2823),(.nat 4901),(.nat 1602)])]) 128)
#eval ("draw10-2",price20 (.tuple [(.nat 10),(.nat 5),(.nat 5),(.tuple [(.nat 378),(.nat 349),(.nat 258),(.nat 467),(.nat 171),(.nat 657),(.nat 651),(.nat 120),(.nat 527),(.nat 352)])]) 128)
