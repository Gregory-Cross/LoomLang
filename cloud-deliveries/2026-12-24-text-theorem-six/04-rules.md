# Programs with rules: proved whole

Written 2026-12-24T23:38:29Z. PROPOSED. The statement was pushed first ([rules/STATEMENT.md](rules/STATEMENT.md)). It is the same theorem for more programs: `text_right : accepts text p = true → Right text p`, where a definition is one body or a list of rules.

| | |
|---|---|
| **Covered** | any number of rules and parameters, patterns of any depth, variables, constructors without a payload; bodies with everything the theorem had: `let`, choices, calls, jumps, hand-overs |
| **Not covered** | a definition by rules in which no rule fits every call. The emitter has no text for it, and `accepts` refuses it |
| **New supposition** | one, `r_match`: `a1_match` gives the number of the first rule whose head fits and fills exactly that head's variables; the parameters stay; one line, no price; or a limit |
| **New in the reader** | the arrays `tags_`, `heads_` and `ruled`, the row RULES, the line `b=a1_match(r,&f,i)` |
| **Proof** | `Rules.lean`, 486 lines: the search over the arrays beside `firstMatch` (`found_first`), the chain of the bodies, `Doing.beside`. For it one line of `Beside.lean` changed: a rule's variables needed no list in `Stays`, since a body begins with them already `held` |

The road had said 600 to 800 lines and one supposition. It took some 890 new lines, for 80 old ones, and one supposition.

**Two texts through Lean's kernel**: `two`, a definition with two rules, one pattern two deep; `count`, three rules, with a jump, a hand-over and a constructor without payload.

**Accepted, with the digest compared** ([runs/cover.txt](runs/cover.txt)):

| Set | accepted | with rules among them | other texts that have a run |
|---|---|---|---|
| the shelf, 15 programs | **13** | 3 | none; 2 have no text |
| edition 4's own set | **437** | 17 | 1: a definition without a parameter, which nothing calls |
| edition 3's documents | 317 | 17 | 4 names in octal, 1 number above 2^63, 1 definition without a parameter |

**Tried on the real runtime** ([trial/RESULT.md](trial/RESULT.md), 4): 8,517 runs, 11,429 searches foretold, no difference; planted faults seen, one only after I had added inputs (`con0` that takes any payload).
