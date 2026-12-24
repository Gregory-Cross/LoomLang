# B. The checker of texts

**GO.** No hole found. The 32 lines are right, and each closes its kind and not only its case, with one exception that harms nothing (the frame, below).

Every yes was compared with what the compiled text prints, byte for byte: gcc on Linux, runtime of main. The evaluator isn't on this machine, so the comparison with **the evaluator is NOT RUN** here; the author's 3,987 runs stand for it. Windows: NOT RUN.

| Check (SOURCE) | Result |
|---|---|
| 72 neighbours in 15 groups for kinds 01 to 23 (`near.py`), three or more for each group (for the frame two here and four in `frame.py`) | 63 no, 9 yes and right. The checker as delivered: 10 holes, so the neighbours can find some |
| two to four random changes at once in the tables, 35,426 tries (`pairs.py`) | 144 yes, all right. As delivered: 15 wrong ones in 3,492 tries |
| every stored start of edition 3 with a text, ordinary observer | 1,024 yes with the image's bytes. 49 yes for starts that the image refuses or only reports on, 5 for which no offer can be made: the start wasn't admitted, as the file says |
| drawn starts without rules | 582 yes, all right |
| edition 3 with the emitter **and runtime of edition 4** | the 17 texts are the same; 726 yes, all right |
| nine right texts with very large counts, grants, visits, numbers | nine yes, right |
| `test_checker.py` of the author | PASS (their evidence, not mine) |

## The 32 lines, by the places of HOLES.md

| Place | Whole kind? | Tried |
|---|---|---|
| 1 no comment, slash, CR, backslash before white space | yes: what is left of C's first phases is `??`, refused as a pair | digraph, `u8`, string in two pieces, form feed, vertical tab, line end inside the include, no last line end |
| 2 the prefix | yes | other order (right), one twice, another depth, a sixth, after the include |
| 3 tables: twice, empty, late | yes. Before `nodes` no table names another one | arms after nodes, image before nodes, a table without a use, formals twice, `written` and `first` empty |
| 4 counts of any size | yes | 10^400, 2^64-1, 2^63 |
| 5 the rows | yes, see [COLUMNS.md](COLUMNS.md): no column that the runtime reads is left free | 36 neighbours |
| 6 a called definition has a body | yes | prototype without body, two bodies, body before its prototype |
| 7 the `switch` form | yes | switch in `a1_empty`, case of another row, case twice, a function that asks itself |
| 8 long lines, large values | yes, and the number can be derived: below | 16 lines at the limit |
| 9 the frame | **for the crash yes, for the build no**: below | 40, 78, 82, 83 arguments |
| 10 to 12 head, digits, steps | words; right | |

**The frame.** `24*F<4000` counts the cells only. A call also keeps `pass[]`, as many cells again as it has arguments. With 78 arguments F is 157, and gcc's frame has 5,792 bytes: a yes, and right on Linux, but `a1_bundle.py` refuses to build a frame of 4,000 or more. So HOLES.md's "the largest frame is 166 cells" is a bound that a buildable text can't pass, not one that a yes keeps. No record is wrong by it, and the build says so itself.

**One sentence of the author is wrong, without harm.** TOKENS.md says that a right run never calls the four functions of names. It calls `a1_cell_full` whenever a record reads an operand (`a1_records.c:150`) and adds 17 to the answer. The checker demands the 17 bytes `full destination ` at the beginning, so the address stays inside the string; a shorter string gets a no (tried).

## The two numbers

**3,000,000 bytes: derived, and it can be 4,000,000.** SOURCE: the runtime lets a line of 4,000,000 bytes pass, line end included, and stops at one more (`edge.py`: sum, difference, comparison, long names). The margin was meant for the line that is prepared for a stop and not printed. SOURCE: in 1,286 events it was always shorter than the printed one, by 35 bytes at least. INFERENCE, why: it names the site once, in its stop, where the payment names it twice, and has no result. So the printed line decides. `two-lines.diff` (PROPOSED, two lines) sets the exact number; with it 4,000,000 gets a yes and 4,000,001 a no, and the author's test passes. The present number is safe: it only says no between the two.

**400,000 steps: protects time and memory, nothing else.** A yes doesn't depend on it. SOURCE: 95,029 steps took 4.3 s and **577 MB**, for a record of 102 MB; the longest stored start takes 101,473. INFERENCE: 400,000 steps are some 20 s and 2.4 GB here, so it is memory that ends first, not the "minute" of the comment. Four times the longest stored start is a fair number. Under the team's cap of 1 GB a long run ends with a no for lack of memory, which is harmless.

One thing the file doesn't say: the launcher takes 8,000,000 bytes from a stream, and a yes can promise more. The image prints them all, but the launcher reports `CAPPED`.
