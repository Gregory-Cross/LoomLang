# certify.py: one program, one C text

PROPOSED. `python -B certify.py START.json PROGRAM.C` reads the text that `machine/calls.py` printed for a program of edition 3 and accepts it only if

1. each row of the image says what one site of the program says, and each site has its row (R1 below),
2. each path through each printed body takes the program's steps in the program's order, each value being in its cell when a step needs it (R2),
3. each helper that can say no leads to the one ending that sweeps the whole frame (R3), and
4. the tables are large enough for 64 live frames (R4).

It walks the program's tree once and takes the steps from the text. Its state is what each full cell holds, plus the open sets and subjects. Where paths
meet, the states must be equal; where a path jumps, the state must be that of the body's head. So loops need no bound, and one check covers every number
of turns. It imports nothing of the writer.

`python -B test_certify.py` needs no compiler. It has 6 right programs, 7 harmless changes (accepted), 30 planted faults (each refused, for its own reason), and then
every line left out or doubled, every table entry and number changed, faulty documents, and texts that are only read.

An accept is a sentence about the text. It says that the record is right only together with the facts below. Free, partial and unread things are in the
head of `certify.py`. A new column or helper in the printed form needs a new line here, as it needs one in the runtime.

## The facts that an accept needs

Of the runtime (`compiler/m2/runtime`), for the version that is compiled:

| | Fact |
|---|---|
| T1 | A wrong image, offer or ground never reaches `a1_root`, and a right one does. Then the pool holds the offer's values, once each. |
| T2 | `a1_step(i)`: visit, stop before the quote, quote, work before construction, hold, record, commit, value into the cell `dest` of row i. It prints the reference's line and says yes exactly when it is paid and sent. |
| T3 | `a1_tail` is `a1_step` without the test of the depth. Nothing else counts frames. |
| T4 | After a paid call `activation`, `prefix` and `visits[call]` are the new ones. The text itself reads them. |
| T5 | `open`, `receive`, `close`, `return`, `jump` move an argument or a result with its ticket, and give the result the call's payment. |
| T6 | `bind`, `enter`, `select`, `match` print their one line, then move or copy as the row says. `select` and `match` answer the path's number, or -1. |
| T7 | `release` empties one cell and prints nothing. With `cleanup` an empty cell is right. `abandon` closes only this activation's sets. |
| T8 | `project` prints one line: the value or the stop, with the sample under linked-exact. The sample is taken at the selected visit. |
| T9 | A line depends on the row, the offer and the cells that `certify.py` knows of. For a variable of a rule these include the argument's cell. |
| T10 | The copies of a shared operand count their visits at `first`. |
| T11 | The status after `a1_root` becomes the exit code. A process makes one run: nobody clears the tables. |
| T12 | The count in `live.c` is that of the owners. No record shows a fault here. |

Of C and the build:

| | Fact | If not |
|---|---|---|
| C1 | All units have one prefix: LOOM_A1, A2, A3, A1_DEPTH 64, no plant or observer flag, one `a1.h` | some mixtures compile and link without a word |
| C2 | One set of flags: `-std=c11`, no layout option, warnings as errors | a short row passes, trigraphs come and go |
| C3 | Members and enumerators in `a1.h` stand in the order of the printed columns | only a record shows some exchanges |
| C4 | `size_t` has 64 bits, static storage starts at zero | |
| C5 | The C stack holds 64 frames | |
| C6 | The compiler and the linker are right | |

C1 to C3 and C5 are what `machine/production_profile.py`, `m1/machine/production_build.py` and `machine/check_image.py` hold today.
