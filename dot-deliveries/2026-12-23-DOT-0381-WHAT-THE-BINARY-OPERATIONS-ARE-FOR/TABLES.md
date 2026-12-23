# SOURCE model prices, 2040 inputs

Each row median W/C (full and no-five), count strictly lower W. Exact per-case logs in archive.

|Task|size|n|full W|none W|full C|none C|wins|
|---|---:|---:|---:|---:|---:|---:|---:|
|sets|4|68|172.0|5228.0|13.0|283.0|68|
|sets|6|68|210.0|9147.0|18.5|498.5|68|
|sets|8|68|255.0|13347.0|24.0|763.5|68|
|sets|12|68|327.0|24774.0|36.0|1481.0|68|
|sets|16|68|416.0|40182.5|50.0|2528.0|68|
|code parity|4|68|389.0|1661.0|25.0|97.0|68|
|code parity|6|68|755.0|3048.5|46.0|174.5|68|
|code parity|8|68|1389.0|5022.0|80.5|293.5|68|
|code parity|12|68|2538.5|9669.0|143.5|577.5|68|
|code parity|16|68|4199.0|15952.0|228.5|977.5|68|
|reachability|3|114|998.0|20346.0|62.0|1141.5|114|
|reachability|4|113|1959|51218|132|2894|113|
|reachability|5|113|3351|105509|241|6022|113|
|sieve|14|68|2470.0|202601.0|220.0|12545.5|68|
|sieve|16|68|2980.0|268686.0|269.0|16899.5|68|
|sieve|18|68|3598.0|359424.0|332.0|22877.0|68|
|sieve|20|68|4263.0|465533.0|397.0|29964.5|68|
|sieve|22|68|4889.0|576631.0|462.0|37536.0|68|
|pack/unpack|4|68|232.0|7889.0|24.0|471.0|68|
|pack/unpack|6|68|296.0|14638.0|36.0|915.0|68|
|pack/unpack|8|68|382.0|24630.0|49.0|1600.0|68|
|pack/unpack|12|68|495.0|45799.0|72.0|3125.0|68|
|pack/unpack|16|68|632.0|73991.0|96.0|5211.0|68|
|scale/highest|4|68|468.0|1634.0|36.0|107.0|68|
|scale/highest|6|68|1028.0|2429.0|70.5|157.0|68|
|scale/highest|8|68|1713.0|4090.0|110.5|260.0|68|
|scale/highest|12|68|2800.0|4800.0|177.5|294.5|68|
|scale/highest|16|68|5058.0|8499.0|299.0|512.0|68|

## Single-operation ablations (max added W, mean added W by task)

Full comparison, digit replacement for all five; algebra candidate for first three. Unused operations have zero difference.

|task|operation|digit max|digit mean|algebra max|algebra mean|
|---|---|---:|---:|---:|---:|
|sets|and|12736|5173.1|227|143.5|
|sets|or|13684|5855.4|227|137.9|
|sets|xor|14713|6473.5|222|134.2|
|sets|shl|0|0.0|-|-|
|sets|shr|0|0.0|-|-|
|code parity|and|12736|5186.4|227|143.5|
|code parity|or|0|0.0|0|0|
|code parity|xor|0|0.0|0|0|
|code parity|shl|0|0.0|-|-|
|code parity|shr|0|0.0|-|-|
|reachability|and|48011|24526.1|2509|1465.1|
|reachability|or|60136|29056.1|2479|1374.4|
|reachability|xor|0|0.0|0|0|
|reachability|shl|0|0.0|-|-|
|reachability|shr|0|0.0|-|-|
|sieve|and|385309|243463.7|6446|4595.9|
|sieve|or|160626|107915.4|1905|1469.4|
|sieve|xor|25857|19405.2|292|252|
|sieve|shl|0|0.0|-|-|
|sieve|shr|0|0.0|-|-|
|pack/unpack|and|28106|11985.4|387|232.6|
|pack/unpack|or|34730|14580.7|320|193.6|
|pack/unpack|xor|0|0.0|0|0|
|pack/unpack|shl|3288|1474.6|-|-|
|pack/unpack|shr|10483|4305.9|-|-|
|scale/highest|and|0|0.0|0|0|
|scale/highest|or|0|0.0|0|0|
|scale/highest|xor|0|0.0|0|0|
|scale/highest|shl|1421|579.4|-|-|
|scale/highest|shr|4460|1587.2|-|-|
