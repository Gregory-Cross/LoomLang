# Exact candidate-model tariffs
SOURCE: 0435 checker.py funded-event model, inherited from E4 draft; NOT a native timing or accepted price. W=work, C=logical construction. E=paid events. Pure model CPU times in RESULTS.jsonl, not a numerical price.

| constant | places | W | C | E | largest W row | share W | dyadic width |
|---|---:|---:|---:|---:|---|---:|---:|
| sqrt2 | 25 | 7,569,284 | 103,076 | 2,912 | mul.natural | 91% | 1 |
| pi | 25 | 1,384,511 | 30,671 | 1,532 | divmod.funded | 81% | 572 |
| log2 | 25 | 1,449,984 | 22,603 | 1,148 | divmod.funded | 86% | 94 |
| e | 25 | 1,122,911 | 15,868 | 974 | divmod.funded | 88% | 40 |
| phi | 25 | 7,720,374 | 104,522 | 2,938 | mul.natural | 91% | 1 |
| sqrt2 | 50 | 33,464,071 | 283,419 | 4,793 | mul.natural | 94% | 1 |
| pi | 50 | 5,654,568 | 81,542 | 2,477 | divmod.funded | 87% | 932 |
| log2 | 50 | 6,101,864 | 61,109 | 1,892 | divmod.funded | 90% | 156 |
| e | 50 | 4,219,795 | 37,485 | 1,406 | divmod.funded | 91% | 58 |
| phi | 50 | 34,119,790 | 287,810 | 4,857 | mul.natural | 94% | 1 |
| sqrt2 | 100 | 189,568,873 | 915,287 | 8,593 | mul.natural | 96% | 1 |
| pi | 100 | 29,842,023 | 260,494 | 4,437 | divmod.funded | 92% | 1672 |
| log2 | 100 | 32,806,694 | 195,502 | 3,404 | divmod.funded | 93% | 282 |
| e | 100 | 19,956,968 | 104,019 | 2,198 | divmod.funded | 94% | 91 |
| phi | 100 | 191,219,426 | 921,370 | 8,638 | mul.natural | 96% | 1 |
| sqrt2 | 200 | 1,256,100,591 | 3,262,417 | 16,212 | mul.natural | 98% | 1 |
| pi | 200 | 187,495,053 | 916,783 | 8,322 | divmod.funded | 95% | 3148 |
| log2 | 200 | 208,851,367 | 691,283 | 6,428 | divmod.funded | 96% | 534 |
| e | 200 | 111,273,406 | 317,208 | 3,590 | divmod.funded | 96% | 149 |
| phi | 200 | 1,260,450,876 | 3,270,496 | 16,238 | mul.natural | 98% | 1 |

| certificate | places | W | C | E | producer/checker W ratio (integer floor) |
|---|---:|---:|---:|---:|---:|
| check_sqrt2 | 25 | 349,853 | 2,145 | 88 | 21x |
| check_phi | 25 | 358,713 | 2,907 | 114 | 21x |
| check_sqrt2 | 50 | 1,064,983 | 3,681 | 88 | 31x |
| check_phi | 50 | 1,079,543 | 4,939 | 114 | 31x |
| check_sqrt2 | 100 | 3,652,051 | 6,743 | 88 | 51x |
| check_phi | 100 | 3,678,035 | 9,005 | 114 | 51x |
| check_sqrt2 | 200 | 13,453,307 | 12,861 | 88 | 93x |
| check_phi | 200 | 13,512,329 | 17,131 | 114 | 93x |

INFERENCE: squares dominate roots, divmod.funded/mul dominate series. External root bracket is just two natural endpoints, verified via three squares/products and ordering, with no trusted search. Series checking could use externally supplied term quotients and remainders, verifying S=q*d+r and 0≤r<d plus tail arithmetic; not implemented or priced here. This is a potential substitution of multiplication for division, not a proven speedup for these tariffs.
