# SOURCE bounded schedule checks; grouped action ratio and row-compatible reservation ratio

|row|checks|max W/actions|witness|W/Q max|strict >2 action cases|strict >2 Q cases|
|---|---:|---:|---|---:|---:|---:|
|add.natural|65536|6|[0, 0]|1|65536|0|
|sub.natural|65536|23/4|[0, 0]|1|65536|0|
|compare.same-width|21848|12|[128, 192]|30/23|21848|0|
|compare.different-width|43688|43/3|[64, 128]|1|43688|0|
|length.tuple|256|1|[0]|1|0|0|
|get.outside|32896|5|[0, 128]|5|21840|21840|
|get.inside|32640|1|[1, 0]|1|0|0|
|tuple.form|4705|577/129|[64, 8]|577/129|3855|3855|
|case.form|8|10/3|[8]|10/3|4|4|
|length.wrong-kind|8|9|[8]|9|7|7|
|add.wrong-kind|15|10|[1, 8]|10|15|15|
|sub.wrong-kind|15|10|[1, 8]|10|15|15|
|compare.wrong-kind|15|10|[1, 8]|10|15|15|
|get.wrong-kind|15|10|[1, 8]|10|15|15|
|top.entry|1|1|[]|1|0|0|
|literal.read|1|1|[]|1|0|0|
|local.read|1|1|[]|1|0|0|
|call.ordinary|64|1|[1]|1|0|0|

First main wrong-kind get has15 h pairs (one compound h1); supplement completes all64 including both wide naturals (49 missing pairs). Supplemental wider arithmetic/get/length and phase controls separately recorded, not merged into these maxima.
