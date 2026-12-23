# The thirty rules in the source

The list is `RULES-LIST.md`, committed before the source was opened. Source: `contrib/evaluator-rust/src` at `a8f2559`.
"Right" is a SOURCE statement: I read the lines, and `check/thirty.py` has 80 small documents, at least one for each rule, with answers worked out by hand from the page. This evaluator and the reference give all 80.
For each rule a fault was planted in those lines (`check/plant.py`, `rule-01` to `rule-30`). The documents of that rule noticed it, 30 of 30.

**None of the thirty is wrong, and none is missing.**

| # | Rule | Lines | Found |
|---|---|---|---|
| 1 | bits(0)=1 | nat.rs 17-19, 43-48 | right |
| 2 | price of Add | prices.rs 10-18; exact width: machine.rs 323-330 | right |
| 3 | Sub charges the left width twice | prices.rs 21-24; machine.rs 331-338 | right |
| 4 | Compare, scan only for equal widths | prices.rs 27-33; machine.rs 339-343 | right |
| 5 | wrong kind | prices.rs 37-39; h: value.rs 51-56; machine.rs 353-357 | right |
| 6 | get inside | prices.rs 42-44; machine.rs 344-352 | right |
| 7 | get outside, index = length | machine.rs 345-349 | right |
| 8 | get is funded before the position shows | machine.rs 346-351 | right, see note a |
| 9 | length, also of the empty tuple | prices.rs 47-54; machine.rs 281-292 | right |
| 10 | tuple.form with repetitions | prices.rs 57-59; machine.rs 184-188, 299-305 | right |
| 11 | case.form | prices.rs 62-64; machine.rs 293-298 | right |
| 12 | 1/0 for reads, calls, entry; the rest free | machine.rs 155, 161, 165, 215; free: 168-177, 363-376, 390-407 | right |
| 13 | work first, nothing paid on a refusal | machine.rs 245-256 | right |
| 14 | construction measured after the work is funded | machine.rs 245-251: `build()` runs only after the test of work | right |
| 15 | left to right, all before the quote | machine.rs 178-183, 207-218 | right |
| 16 | else only for the same choice | machine.rs 363-376 | right |
| 17 | a bare none is accepted everywhere | machine.rs 203-206; no test before entry forbids it | right |
| 18 | rules from the first, at each activation | machine.rs 390-398 | right |
| 19 | no child means the empty tuple | code.rs 106-123 | right |
| 20 | nearest failure, arguments in order | machine.rs 395-398; the `?` at 216 leaves every open site | right |
| 21 | `f.r0.b0` twice | document.rs 1043-1061 | right |
| 22 | one child twice only in add, sub, compare | document.rs 1010-1015, 977-979 | right |
| 23 | scopes | document.rs 989-1007, 930-934, 1035 | right |
| 24 | missing limits: one ground; missing `grant`: an error | admission.rs 126-130; document.rs 271-288, 327-337 | right |
| 25 | redeclared and repeated count separately | admission.rs 154-167; no single choice: 30-40 | right |
| 26 | roots with every path, three bounds | admission.rs 203-309, 174-185 | right |
| 27 | coverage and repeated numbers | admission.rs 360-385 | right |
| 28 | selection by observer | admission.rs 131-146; document.rs 236-254 | right |
| 29 | the screen for analyses as operands | admission.rs 116-120, 459-518 | right |
| 30 | three places to stop | machine.rs 235-263; document.rs 402-426 | right |

Notes

- a. INFERENCE: for a tuple and a natural index the two prices of `get` are always equal, since 2+bits(i) = 1+bits(i)+1. So no grant can tell inside from outside, and rule 8 holds by arithmetic as well. My first fault for rule 7 swapped the two and rightly changed nothing. I replaced it.
- b. My first documents for rules 23 and 24 missed their planted faults. I added one document to each.
- c. NOT RUN: the names of values, origins and the lines of a record. This program doesn't write them.
