# Independent simulated reader: ten examples
Read EXAMPLES.md only; no expected JSON, reference implementation or proof before this hand response. Each path starts at the listed root ID. A tuple path index selects a slot; case payload is index 0.

|Example|row path|answer|
|--|--|--|
|1|0|0|
|2|0|7|
|3|0|empty tuple|
|4|2→1|2|
|5|3→2→0|1|
|6|1→0|empty tuple|
|7|2→1→0|20|
|8|3→1→0|3|
|9|3→2→1|2|
|10|4→3→2→1→0|1|

First three long forms are clearer; 4–6 long forms also easier by sight. Case tags in 7 require a second dictionary lookup to recover the complete tagged value, but not to find nested 20. 8 shows sharing clearly in the table; 9 makes the overlapping failure operands obvious, unlike three separate long roots. 10 best illustrates why the table matters: five rows rather than 31 unfolded nodes, four pointer hops for the requested leaf. A compact display should show row indices explicitly and explain tag table and case-payload path. No human usability evidence; simulated reader only. No execution.
