# Replay of the original rule family

SOURCE: exact original source parameters for first panel; second panel N=100/graph12. Original report provides line and byte counts, aggregate paid W/C and start lengths; no original stream SHA. Exact numerical agreement below does not assert byte-for-byte stream equality with the cloud run.

|Rule|Original recorded pair / current start bytes|Current lines|Current stream bytes|Current W/C|Compared fields (10 per pair)|Smaller N=100/graph12 bytes|
|---|---|---|---|---|---|---|
|1 nothing waits around a loop|[16024, 16024] / [16024, 16024]|[18582, 18582]|[68097664, 58437958]|[[128947, 11909], [128947, 11909]]|10/10|[10930286, 9422306]|
|2 computed arguments first|[15384, 15384] / [15384, 15384]|[17026, 17026]|[49479658, 46661070]|[[246293, 28910], [246293, 28910]]|10/10|[4896252, 4621324]|
|3 carry only what a turn needs|[15384, 15318] / [15384, 15318]|[17026, 16025]|[49479658, 47497535]|[[246293, 28910], [245292, 28910]]|10/10|[4896252, 4701803]|
|4 count down to zero|[15318, 15422] / [15318, 15422]|[16025, 15015]|[47497535, 43282475]|[[245292, 28910], [220693, 28955]]|10/10|[4701803, 4279980]|
|5 a chain in place of an index|[15318, 80354] / [15318, 80354]|[16025, 12018]|[47497535, 33530649]|[[245292, 28910], [120674, 17911]]|10/10|[4701803, 3334988]|
|6 a let for what is used twice|[15430, 15434] / [15430, 15434]|[20025, 20025]|[64808530, 60175446]|[[375734, 48814], [364756, 48814]]|10/10|[6390882, 5933450]|
|7 a branch in place of a pair|[22949, 23530] / [22949, 23530]|[37552, 29557]|[116162913, 75266540]|[[296255, 27933], [267829, 24930]]|10/10|[11504095, 7459813]|
|8 two entries in one turn|[15318, 15488] / [15318, 15488]|[16025, 11025]|[47497535, 36954167]|[[245292, 28910], [213958, 27910]]|10/10|[4701803, 3664598]|
|9 narrow numbers|[51948, 15318] / [51948, 15318]|[16025, 16025]|[70804091, 47497535]|[[1211874, 218910], [245292, 28910]]|10/10|[7040754, 4701803]|
|10 a grant of the right size|[15318, 15300] / [15318, 15300]|[16025, 16025]|[47497535, 46127591]|[[245292, 28910], [245292, 28910]]|10/10|[4701803, 4563059]|
|10b short names|[16494, 15318] / [16494, 15318]|[16025, 16025]|[56318725, 47497535]|[[245292, 28910], [245292, 28910]]|10/10|[5589493, 4701803]|
|11 rules 2, 3, 5 and 10 together|[15384, 80336] / [15384, 80336]|[17026, 12018]|[49479658, 32251912]|[[246293, 28910], [120674, 17911]]|10/10|[4896252, 3206954]|

Original successful pairs: 12/12. Matching compared scalar fields: 120/120. Unfinished arms never counted as matching.
At smaller sizes compare only completed pairs, not timeout prefixes.

|Rule|Original savings %|Smaller savings %|
|---|---:|---:|
|1 nothing waits around a loop|14.185|13.796|
|2 computed arguments first|5.696|5.615|
|3 carry only what a turn needs|4.006|3.971|
|4 count down to zero|8.874|8.972|
|5 a chain in place of an index|29.405|29.070|
|6 a let for what is used twice|7.149|7.158|
|7 a branch in place of a pair|35.206|35.155|
|8 two entries in one turn|22.198|22.060|
|9 narrow numbers|32.917|33.220|
|10 a grant of the right size|2.884|2.951|
|10b short names|15.663|15.881|
|11 rules 2, 3, 5 and 10 together|34.818|34.502|
