# The holes, and how each is mended

`checker.py` as delivered at `dbe653fe` says yes to each `holes/no-*.c` and is wrong. Each was compiled with the runtime of main (gcc, `tools/probe.py`) and compared with the evaluator. SOURCE: my own runs of every row, whoever found it. Three subagents looked: N at names and labels, O at order, places and activation, T at tables and counts. M is me, before they began.

"Refused" is: exit 2, no record, `Admission shape`, from the runtime's own test `valid` in `a1_runtime.c`.

| No. | The change in a right text | What the program does | Found by | Mend (number below) |
|---|---|---|---|---|
| 01, 02 | the row of an analysis says one arm fewer, or one more | exit 2 in the middle of the record; crash | M | 5 |
| **03** | a comment with backslash, blank, line end: gcc joins the lines, the file doesn't. **Any C can stand there** | prints `forged`, exit 0 | N | 1 |
| 04, 05 | a directive that goes on over a comment with a line end; a lone CR in a directive | doesn't compile | M, N | 1 |
| 06 | some of the five `#define`s, not all | refused, or doesn't compile | M | 2 |
| **07** | the entry's row names a binder | **exit 0 with another record**: the first line has another source | N O T | 5 |
| 08, 09 | the entry's row has a parent, or another name than `entry` | refused; the record promised is wrong too | N T, M | 5 |
| 10 | a literal's row names a binder | exit 2 after 4 of 6 lines, or a crash | O T | 5 |
| 11 | a sum's row names a choice | refused | M | 5 |
| 12 | a literal's row names cell 999,999, with the frame to match | crash | O | 5, 9 |
| 13 | two operands change places in the table | refused | N O T | 5 |
| 14, 15 | an empty table where `NULL` belongs | refused | N O T | 3, 5 |
| 16 | an arm that isn't taken keeps its variable in a parameter's cell | refused | N O T | 5 |
| **17** | a let binds into the cell where its operand stands | exit 2 after 2 of 5 lines | O T | 5 |
| **18, 19** | the row of a let or an analysis names another result cell; a cut hides it | the record promised, the program's and the evaluator's are three different ones | O | 5 |
| 20 | a table after the one that uses it | doesn't compile | N T | 3 |
| 21 | no body for the entry, which an arm that isn't taken calls | doesn't compile | N O | 6 |
| 22 | a `switch(call)` in a function that has no `call` | doesn't compile | N | 7 |
| 23 | an arm that isn't taken uses cell 5,000,000 | crash | O | 9 |
| 24, 25 | **nothing: the emitter's own text.** The result, or one line, is over 4,000,000 bytes | exit 3, `projection bytes` or `record bytes` | O T | 8 |

**A no for a right text** (all from the emitter; the evaluator admits them and the program prints the right record):

| Start | Why it was a no | Mend |
|---|---|---|
| a declared choice of 2^64 alternatives or more | counts were read as machine words; the runtime keeps them as texts | 4 |
| a grant of 2^62 or more | the bound was on the grant, not on what is spent | 8 |
| a number of more than 4,300 digits, on the command line only | Python's own limit | 11 |
| **17 stored starts, 6 of them inputs of the shelf** (programs 08, 09, 11, 13) | 2,000 steps; nothing in the file or its report says where that number came from | 12 |

## The causes

Nearly all come from three habits, so these were mended and not the examples:

1. **A column was read and not compared.** The file took an unused column to be harmless. The runtime reads it, or tests that it is zero.
2. **The runtime's own test `valid` was restated only in part.** Whatever it refuses, a yes must refuse too.
3. **The file allowed more C than the emitter writes** (comments, CR, order of tables, parts of the prefix), and each freedom needs the exact rules of a C compiler.

## My lines

32 lines, in [my-lines.diff](my-lines.diff); 799 became 808. **Somebody else must read them.** They stand at these places of `checker.py`:

| | Lines | What |
|---|---|---|
| 1 | 11, 12, 14, 18 | no comment, no slash, no CR, no backslash before white space. None of the 1,443 stored texts has one |
| 2 | 65 | the five `#define`s, or none |
| 3 | 72 | no table twice, none empty; after `nodes` comes only `program` |
| 4 | 32, 92 | counts of any size |
| 5 | 98, 99, 102, 113 to 115, 190 | the entry's row as a whole; zero in every column that a row of its kind doesn't use; last operand directly before its form; `NULL` exactly without operands; one result cell for all parts in last place; a let's operand in another cell than its binder; the number of arms; an arm's cell behind the parameters |
| 6 | 282 | a called definition has a body |
| 7 | 298, 313, 322 | the `switch` form in the third and fourth diagnostic function only |
| 8 | 371, 553 to 556, 619, 761 | no line over 3,000,000 bytes, no value whose reads alone would fill that; no case number of 2^64 or more; the meter's bound on what is spent |
| 9 | 334 | a frame under 4,000 bytes |
| 10 | 5, 6 | the head names stack, memory and the observer |
| 11 | 797 | numbers of any length on the command line |
| 12 | 584, 784 | 400,000 steps in place of 2,000 |

Two numbers are choices of mine, not derived:

- **3,000,000 bytes.** The runtime ends at 4,000,000, but under the same limit it also prepares a line that nobody sees, in case the payment fails. The margin is for that line. INFERENCE: it is hardly longer than the line of the payment.
- **400,000 steps** is a bound on time, about a minute here.

The third is derived: `a1_bundle.py` refuses to build a frame of 4,000 bytes (`PROBE_BOUNDARY`), and a cell has 24 bytes. So the largest frame is 166 cells. The largest in the stored texts has 110.

## The test

`python -B test_checker.py [CHECKER.py]`, no compiler needed: 25 texts that must get a no, 7 that must get a yes with the evaluator's record, both observers. SOURCE: PASS with the mended file; with the file as delivered 54 of 64 fail.
