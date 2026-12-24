# Which version to use (PROPOSED; tested thresholds, not universal guarantees)

|Shelf program|Recommendation and measured boundary|
|---|---|
|01 Add and budget|Stay old; one add and deliberate cut.|
|02 Larger number|Stay old; already direct numeric compare.|
|03 Recursive sum|For tiny n=0 stay old (30 vs91W). New from **tested n3** (54% saved), n8/32/128 77/94/98%. No measurement of n1/2 crossing.|
|04 Tuple sum|Stay old; no evidence of profitable conversion.|
|05 First rule|Stay old; four work units.|
|06 Check a double|Stay old; already an add and compare.|
|07 Exact difference|Stay old; existing subtract and rule refusal.|
|08 Prime proof tree|Use new on the tested certificate family: valid shelf 33.5%, p13/31/61 42/59/59%, same proof format. Earlier rejected shelf case 27.1% less.|
|09 Shortest walk|Stay old; masks and signed edge checks unchanged.|
|10 Pell least solution|Use new from tested d2 (57%), d3/13/61 55/66/75%, same period/least-solution certificate.|
|11 Planar triangle|Stay old; structural graph checker.|
|12 Irreducible polynomial|Keep old for small coefficients unless modest saving worthwhile (7.5–16.3%); new is worth the quarter criterion only from tested modular coefficient shift exponent 8 (25.0%, barely), shift exponent 12 33.3%. Input/certificate unchanged; not a universal width threshold.|
|13 Code distance|Stay old; independent reader also predicts scalar XOR insufficient; a future packed plain certificate requires conversion/other mode preservation.|
|14 Changing table|Stay old; tree path and immutable structure dominate.|

Numbers are exact logical work savings of complete reference runs. The tested C savings and measured bytes/s/RSS are in PAIRS-TABLE.md. Smaller/larger instances may change results; no installed run or universal optimality claim.
