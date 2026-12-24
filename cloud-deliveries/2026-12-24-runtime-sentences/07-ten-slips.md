# Ten slips in a copy of the runtime

SOURCE: [slips.py](tools/slips.py), [slips.txt](logs/slips.txt), [next-planted.txt](logs/next-planted.txt). "One call": the test of part 6. "Whole programs": the 434 documents of edition 3, both observers.

| | Slip | One call | Whole programs |
|---|---|---|---|
| 1 | a release doesn't raise the ticket's generation | no | no |
| 2 | the entry's `bound` is one too small | no | **yes**, 125 documents |
| 3 | a planned stop after the commit is tested before the cut | **yes** | **no** |
| 4 | a read is paid from an empty balance | **yes** | yes, 9 |
| 5 | a release forgets the block's count | yes, by the live account | yes, 158, by the live account |
| 6 | a line that isn't taken goes unnoticed | **yes** | **no** |
| 7 | the end forgets the memory guard: exit 0 | **yes** | **no** |
| 8 | the latest debit isn't kept | no | **yes**, 149 |
| 9 | no look at a full count of owners | no | no |
| 10 | a return keeps the callee's ordinal | by the test of part 8 only | yes, 34 |

- **Only by one call: 3, 6, 7.** 6 and 7 need a computer that refuses something. **3 needs none:** a program whose planned stop after the commit lies at an event that it can't pay is missing in the edition's set. With this slip the image pays with money that it doesn't have. PROPOSED: a start like that for the set (any start `stop-commit-*` with one unit of work too little at that event).
- **Only by whole programs: 2, 8.** They change members of the line that the theorem doesn't look at. So neither test replaces the other.
- **By nothing here: 1, 9.** Both guard against states that no text brings. NOT RUN: the older checks in `development` with twins of their own, which may see them.
- My first version of the test missed 7: storage was refused only at the first eight requests of an event, and those all belong to the line. The planted fault showed it.
