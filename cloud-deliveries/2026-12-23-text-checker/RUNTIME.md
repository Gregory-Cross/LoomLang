# 2. What the runtime must do

Lines are those of `compiler/m2/runtime` at 4f07c55f (`a1_runtime.c` unless a file is named). *Before* and *after* are said with the parts 1 to 9 of [RELATION.md](RELATION.md). In each row, what isn't named doesn't change. "Yes" is the answer `true` (of `a1_select`: a number ≥ 0).

**The common no.** A helper that answers no has done one of two things. (a) *The stop of the run*: E stops here too, the same lines are written, and R_stop holds. (b) *A stop of the machine*: `resource`, `transport_stop` or the memory guard, all outside the theorem (LIMITS.md). A `fault` never happens in a state where the row's *before* holds. That is a claim about the runtime and part of each row.

| | Function | Before | After yes |
|---|---|---|---|
| K1 | from `m1_program_run` to `a1_root` (1894) | the image is as the program says; the offer is one of this program and has no ground | the tables are empty, the pool holds once each the values that the input, a written literal or a reserved label reaches, with their references; `literals[first(i)]` is the value of node i's label; none and the empty tuple exist, counters and `spent` are 0 |
| K2 | `a1_step(0)` in `root` | nothing written, cell 0 empty | the entry is paid (1,0) and written; cell 0 holds the input; `number` = 1, `level` = 1 |
| K3 | `a1_step(i)`, leaf (1510) | R; for a read its binder's cell is full; `dest` is empty | the visit counts; (1,0) is paid after the stop before the quote and the check of work; the event is written with all that waits (`pending`); `dest` holds the same value with this payment as supplier; if this value goes on to an argument of a waiting call, directly or through bodies of lets and through analyses, that argument's place has the ordinal (`landing`, 930) |
| K4 | `a1_step(i)`, operation (1501) | R; the operands are in their cells; `dest` is empty | as K3, with the row and the price of EDITION.md: work before construction, the hold stop after both, then the result as a new value `["formed",m+1]`, a field, or the admitted none. The operands are still held |
| K5 | `a1_step(i)`, call (1572) | R; all arguments obtained; its set is the last one open | as K3 with price (1,0); `r->activation`, `r->prefix`, `visits[i]` are the new ones. **The text reads these three itself.** No value moves; each argument's ticket is marked `assigned`. At `level` 64 the stop `stack guard`, unless a stop before the quote, a cut or the hold stop comes at this call: these win |
| K6 | `a1_tail(i)` (1719) | as K5 | as K5, without the test of the level |
| K7 | `a1_open(i)` (872) | room for one set and its places | the set is open with empty places; nothing written |
| K8 | `a1_receive(j,pass+j)` (980) | `pass[j]` is a copy of the argument's cell, which the text has emptied; cell j is empty | cell j holds it; the ticket names cell j and the new activation; `payer` is the old one |
| K9 | `a1_close` (888) | this call's set is the last one | the set is gone |
| K10 | `a1_bind(i)` (914, `a1_case.h` 44) | the initializer is in its cell, the variable's cell is empty | the line of the let is written; the value has moved, its supplier is kept, `bound` = n |
| K11 | `a1_enter(i)` (`a1_analysis.h`) | room for one subject | the visit counts, the line is written, the subject is open |
| K12 | `a1_select(i)` (`a1_analysis.h`) | this subject is the last one open, its value is in its cell; the cell of each variable and `dest` are empty; **one ticket is free** while the subject is still held | the line is written, the subject is closed and released. The answer is the branch's position, the else's position, or the number after the last path. A branch's variable holds the payload; if no path fits, `dest` holds none |
| K13 | `a1_release(i,false)` (783); with `SIZE_MAX` for i the cell is `*r->result`, after K17 | cell i is full | it is empty, its ticket is free, the block goes if it was the last owner; nothing written |
| K14 | `a1_return(i)` (992) | cell i is full, nothing else of this activation will be read, `dest` of the call is empty in the caller | the value is there, its supplier is the call's payment (site, visit, ordinal), without the origin that it had inside |
| K15 | `a1_jump(i)` (1035) | `a1_tail(i)` was paid just before; the arguments are in their cells, all other cells of the frame are empty | cell j holds argument j, the set is gone, `number` = `r->activation`, `bound` = n, `payer` is the old number, `level` and `origin` as before |
| K16 | `a1_move(i)` (854) | only in `root`; cell i is full | the value is in `*r->result` |
| K17 | `a1_project` (`a1_records.c` 913) | a value in `*r->result`, or R_stop | the last line is written: the value or the stop, with the sample under linked-exact |
| K18 | `a1_release(i,true)`, `a1_abandon` (901) | R_stop | cell i is empty, also if it was; the sets of this activation are gone; nothing written |
| K19 | the printer (`a1_records.c` 563) | R | the line is a function of the row, the offer, 2 to 8 of R, and nothing else: no cell number, no ticket index, no address |
| K20 | from the answer of `a1_root` to the exit (2001 to 2018) | R_end, or after R_stop and `a1_project` | exit 0, nothing more is written |
| K21 | `a1_cell_full` and the three others: functions of the **text**, called by the runtime | – | they answer a string that begins with `full destination ` or `empty`; the printer and `cell_name` (39) step over 17 bytes of the first. They read what follows only in a fault, but with a shorter string the address itself would be undefined in C |

## Which of these does a test cover today?

SOURCE: measured by a subagent with [tools/facts.py](tools/facts.py); I ran K6, K9 and K14 again. 106 faults were planted, one at a time, in the runtime (two of them in the text). *Set*: the documents of `compiler/m2/editions/E3/tests` that have a text, 262 of 434; 161 of them enter the program. *Drawn*: 100 random starts. *By hand*: a start written for the fault. Lines: [results/facts.txt](results/facts.txt). "Covered" means that these faults were seen, not that every breach would be. The set's runner compares the record and, in part, the live count.

| Fact | The set sees a fault of it | What the set misses |
|---|---|---|
| K1, K2, K8, K9, K11, K12, K14, K17, K19, K20 | yes | none of the faults planted. Thin: `level` 2 at the entry (1 document). The `payer` of K8 is seen only in programs with rules |
| K3 | yes | the ordinal of an argument that comes **through a let** (drawn starts see it); the stop before the quote **before** the check of work (by hand only) |
| K4 | yes | work before construction at `length`; the hold stop after the checks, at a tuple or case and at a sum or difference (all by hand only) |
| K5 | yes, the test at 63 by one document | **no test of the depth at all** (by hand only) |
| K6 | the price, yes | **a jump at level 64 must not stop** (by hand only) |
| K7 | the table's size, yes | a wrong offset of the places (drawn only) |
| K10 | yes | the supplier of a bare none that a let binds (by hand only) |
| K13, K18 | yes, almost only by the live count | the generation; a set that stays open after a stop |
| K15 | yes, 1 to 5 documents for each fault; the drawn starts see none | **`level` must not grow at a jump** (by hand only) |
| K16 | yes | the source that isn't emptied |
| K21 | **no test at all** | the checker refuses such a text |

By no run at all: the generation (K13), the empty places (K7), a set left open after a stop (K18), the source of the last move (K16), the strings (K21). INFERENCE from the source: in a sound run nothing reads these, so reading has to do what a test can't.

The starts by hand that close the other holes are data in `tools/facts.py`. PROPOSED: put them into the next test set.
