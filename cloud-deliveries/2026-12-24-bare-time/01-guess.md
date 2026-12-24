# Where I think the time goes, before any measurement

Written after reading the C text of the runtime (`a1_runtime.c`, `a1_nat.c`, `a4_nat.c`, `live.c` and their parts) and before running, building or
timing anything. I knew two things from others: `compiler-hour` says that the record is 97 % of a run with it and that the bare rest is 25 to 170 times
slower than Python; `short-run` says the usual build has `-O0 -fno-inline`. A branch `dot/0659-where-the-bare-time-goes` exists. I have not opened it.

All in per cent of a long run without its record, without the start of the program. INFERENCE, every row.

| Part | What I count to it | Guess |
|---|---|---:|
| prices | `a1_price`, `order_quote`, `a4_price`, `bits` | 8 |
| comparing with what is left | `clamped`: the allowance is a decimal text and is read again, digit by digit, at every comparison | 18 |
| holding and paying | `event_step`, `commit`, `prepare_stop`, `due`, the empty event of some 500 bytes at each step, two or three comparisons of names per step | 30 |
| values and their owners | `owner`, tickets, `drop`, `expire`, the counters of `live.c`, the search for a free ticket | 17 |
| storage | `calloc` and `free`, two for each number | 9 |
| arithmetic on numbers | `scan` goes digit by digit for the width, and reports each digit although no record wants it | 7 |
| handing over arguments | `a1_open`, `check_call`, `landing`, `a1_receive`, `a1_jump`, `a1_return` | 7 |
| choosing rules and arms | `a1_match`, `a1_fits`, `a1_select` | 2 |
| the rest | the program's own C text, the end | 2 |

What I expect of single things:

1. Reading the allowance again is the largest thing that buys nothing. One number kept beside the text would do.
2. The names are compared at each payment for an observer that most runs don't have.
3. With large numbers the digit loop of `scan` could be the largest of all, since it costs about 32 rounds for each word.
4. The wall, by hand with the same prices, is 20 to 50 times faster than we are.
5. `-O2` alone brings less than a factor of 2.5, since much is calls between separate files.
