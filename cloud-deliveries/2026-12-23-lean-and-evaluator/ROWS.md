# The open rows of the source gate

**Accepting them is right.** PROPOSED for the owner: accept the rows of the six patches as they stand, with one reason for the large group and one for the four rows of step 4. No guard is open.

SOURCE: the repository's own gate, unchanged, with OCaml 5.5.2 on Linux, the version that it asks for. **Windows: NOT RUN.**

| Against edition 4 | Rows carried | Open guards |
|---|---:|---:|
| after step 1, 2, 3, 4 | 18, 2,440, 2,917, 3,006 | 0 |
| step 5 alone, against step 4 | 36 | 0 |

The numbers of the reader before me are right. **For the whole series of six: 2,971 rows on `main`, 3,002 on edition 4**, and no open guard ([logs/gate.txt](logs/gate.txt)).

**What the 3,006 are.** 2,416 of them, four in five, say one thing: a line of the probe is written by `add_string`, `check_names` or `to_decimal`, and these functions have a new text. The other 590 lie in `program.ml` (556), `core.ml`, `json.ml` and `nat.ml`; 546 of these are marked `edited-evidence-or-owner`, that is, old rows near a line that changed, and 44 are marked new.

## Ten at random

Drawn with a fixed seed (20261223) from the 3,006 after step 4. I read the place of each in the staged source.

| Row | Place | What it asks | My judgement |
|---:|---|---|---|
| 280 | `admission.ml:443` | the line `admission-source-arm` is written, and `to_decimal` reads a cell of its own loop | **accept.** The number printed is the site's number, which the line shows anyway. The cell lives and dies inside the function |
| 415 | `admission.ml:451` | `start_probe ()` writes a line, down to `normalize` in `nat.ml` | **accept.** As before; `normalize` itself is unchanged |
| 422 | `admission.ml:452` | `check_names` now goes through the list with `List.exists` and no longer with `List.mem_assoc` | **accept.** Same names, same order, same question. Both stop at the first equal name |
| 481 | `admission.ml:462` | `add_string` asks for the length of the text | **accept.** The text is a word of the probe's own line. This read is new, and it is of what is being written |
| 2079 | `driver.ml:307` | the value of an arithmetic check is printed, down to `Array.sub` in `normalize` | **accept.** The value is the subject of the line |
| 2250 | `driver.ml:358` | `to_decimal` now begins with a `match` on the number of limbs | **accept.** New as a row; it was an `if` on the length before. It tells how long the printed number is, which the line shows |
| 2278 | `driver.ml:367` | the position of a graph node is printed | **accept.** As 280 |
| 2721 | `program.ml:1602` | the right side of `\|\|` in the test of a parameter's name | **accept.** Not changed by any of the six patches; the line only moved |
| 2734 | `program.ml:1634` | the left side of `&&` before "has two parents" | **accept.** The same: moved, not changed |
| 2996 | `program.ml:7439` | the line `b15-pre-entry` is written only in guard mode | **accept.** The same: moved, not changed |

Seven of the ten are the large group, as the shares lead one to expect. None shows a read of a program's data that no line reports.

INFERENCE: with ten rows seen and none bad, a share of bad rows above one in four would have been noticed with 95 % certainty, and a smaller one perhaps not. What carries the judgement is that the large group is one cause, and that the cause was read whole: the three functions are 40 lines.

## The four of step 4

`tuple_name <> "" && rows tuple_name = []` (`program.ml:750`) compares the name of the profile, and the probe doesn't report it: two comparisons and the two sides of `&&`. **Accept, with this reason:** the name decides only whether a message gets one more half sentence, never a step, a price or a record. A comment beside it already calls the older read of this name a silent discriminator.

Two more rows of step 4 are of the same harmless kind; the reader before me has them in the table: the bound of the reserved faults (line 2510), which stood in a function earlier, and `!unknown_profile` in the final message (line 7443).

## Step 5

36 rows: the lookup of a site once more, 21 of them moved. A first version of mine wrote the table as `module By_name = Map.Make (String)` and had **three open guards and exit 1**. The gate can't resolve a name through a bare functor. The evaluator's other tables are written `struct include Map.Make (…) end`, and in that form the count is 0.
