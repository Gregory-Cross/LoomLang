# C. The memory limit's page and OWNER.md

**The page: GO with one sentence mended** ([PAGE.diff](PAGE.diff), [PAGE.md](PAGE.md)). **OWNER.md: STOP for the old text, GO for the new one** ([OWNER.md](OWNER.md), [OWNER.diff](OWNER.diff)). Nothing of edition 4 changes. SOURCE unless marked.

## The page

**The mends are right but for one.** A-d says the working room is "4p for the others". A division of a shorter number has 8p (E4-b, `divmod.short`). And "only a multiple of the width of their width" is false for `shl`: there p is about the width of the amount. For an amount of 21 digits 4p is 92 and not about 20. No count and no example depends on it. The new sentence has had no reader; I checked its bounds by enumeration.

**The added examples, by hand.** All right:

| Example | Why |
|---|---|
| `g(x)`, `g(y) = h(y)`: 1, 1+2, 3+3 | main keeps x: 1+1. g keeps parameter and variable: 1+2, with A = 2+1 |
| `case x of o(v) → i(v)`: 1, 1+3 | main keeps x and v |
| 0 shifted left: 1, 1+1 | one digit is formed |
| `let d = (x+1) divmod 0 in ⟨⟩`: 1, 1+4, 5+3, 8+1 | 8 has 4 digits; it stays alive in the second slot: 1+4+3 |
| `⟨x,⟨x,i(x)⟩⟩`: 1, 1+4, 1+3, 4+3 | main keeps x and two waiting fields |
| accesses of `⟨⟨x⟩,⟨x⟩⟩` | header, slot 1, header, slot 1, x, slot 2, header, slot 1: the second tuple is another name, x is not |

The table of rows in A-d is that of E4-b. I also built the evaluator with the limit: all 22 examples of the mended page agree in the four counters, and a changed number was noticed. NOT RUN: the comparison of 3,000 drawn starts.

## OWNER.md

**What was wrong**

1. "You decided that this limit comes, in the edition after edition 4." The register has "after edition 3" and calls the rest open (DECISIONS.md, decisions of 2026-12-22). The new text says so.
2. "From 1 to 185 cells" was measured on 13 programs, and there are 14 now. I measured the fourteenth: 27 and 71.
3. It didn't say that 113, 182 and 39 go with answer A to question 2, nor that B needs 113 there too.
4. "Put down" meant two opposite things.

**Three fresh lay readers** (subagents; the first got the text alone, the two others the file; project instructions were in their context). The first, on the old text, told the questions back rightly but guessed at much of the above. The second, on my first mend, told all three back rightly and named eight doubts; I mended the real ones. **The third read the text as it stands here**, told all three back rightly and found no contradiction. One warning from them: in question 2 a quick reader could take C for the smallest everywhere. The text answers that in the same cell.

**Every number**

| Number | Measured where |
|---|---|
| 113, 182, 39 | `tools/calls.py`. The old folder has no output of it; run again: [calls.txt](calls.txt) |
| 113 with B, 45 with C; "in most runs C needs the least" | `tools/names.py`, [names.txt](names.txt): least alone in 17 of 28 runs |
| 185 | the same: program 12, input 2 |
| 879, 4,295; 15, 19; 105, 405 | `results/answers.txt`. Run again, the same bytes |
| B never needs more than A | 2,991 drawn programs that finish, there, and 28 runs of the collection |
| 55, 319, 1,048,573 | [own.py](own.py), out of the evaluator with the limit |
| 37 and 13 | `calls.txt`, program 06 or 08 |
| 260,000 | 2^18 = 262,144 |

The numbers of 1B, 1C, 2B and 2C come from counters in Python, not from an evaluator.
