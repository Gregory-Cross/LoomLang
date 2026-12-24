# Which document would notice if a sentence of edition 4's page were otherwise?

The page (E4-a to E4-i) and section 1 of DIVISION-PRICE, read sentence by sentence and row by row. A sentence with several claims has several lines in [sentences.tsv](sentences.tsv). A document counts for a claim only if a fault against that claim, planted in the evaluator, makes the set's judge say something else than *match*. Labels: SOURCE unless a line says otherwise. The head of the page (Words) is not counted.

| | Claims |
|---|---|
| all | 760 |
| not about a program (which page holds, what another page says) | 28 |
| with a document among the 552 | 518 (505 by a planted fault, 13 by a count over the records) |
| none, and a new document closes it | 153 (113 by ../docs/s_sentences.py, 28 by b_rows.py, 8 by h_rest.py, 2 each by a_asked.py and g_gaps.py) |
| none, and no document of the set can | 61, below |

## Findings, first

| No | What | Label |
|---|---|---|
| | **No difference between page and evaluator was found.** Both lines printed in E4-i come out byte for byte, in the evaluator and in both second programs. The program ev4.py, written from the page alone, agrees with all 115 documents of s_sentences.py | SOURCE |
| 661 | E4-d says that the live rules end with the first whose patterns are all variables, "no two of them alike". The last words change no run: two alike are the ground `duplicate-pattern-variable`, and a start with a ground never comes to the screen. They could go, or say so | INFERENCE |
| | The set asks little of the reader: 105 of the 153 gaps lie in E4-a. The other second program, writer.py, matches the set and yet takes 12 of the new documents that the page refuses, and breaks off without an answer in 7 more. It never claimed to check a whole document, but this is what the set lets through | SOURCE |
| 84 | `refuses-true` has `true` where a label is due. A program in a language that takes true for 1 refuses it all the same. The new one has `true` where a number is due | SOURCE |
| 80 | No line of starts.jsonl may hold half a surrogate pair: run.py with `--renamed` would crash on it. Edition 3's set, whose documents are files, can hold it | SOURCE |
| 492 | "Each number of S occurs, but 7 at a = 3, b = 2" was counted for all pairs of numbers below 64: true for all nine operations | SOURCE |

## The gaps by place

| Place | Gaps closed | What was missing |
|---|---|---|
| E4-a, table on E3 and old prices | 13 | the other modes, a loop, guarded and nullary calls; three wrong kinds and `get.outside` |
| E4-a, text | 8 | a mark before the text, sign, fraction, exponent, backslash, a member twice, true as a number |
| E4-a, members | 22 | each object with a member too many and one too few; a grant without W and an empty one |
| E4-a, values | 21 | labels K0, H0, b, serial-root; digits; cycles; labels that aren't there; zero or two handles |
| E4-a, names and trees | 41 | empty names, dots, marks in a choice name; loose sites, shared bodies, every scope |
| E4-b, phases | 21 | old rows refused or stopped (b_rows.py) |
| E4-b, S; E4-i | 2 | `or` at equal widths; the page's second example |
| E4-c | 6 | uses by `builtin_pool` alone or in a definition that nobody calls; pattern and written case as no use |
| E4-d | 5 | error before ground, ground before screen, `add`, a branch not taken, a dead rule |
| E4-e | 14 | schedules that are errors, odd causes, refusals before the chosen stop |

MEMBERS: 33 rows or groups of rows that some fault could break unseen are in [sentences-members.tsv](sentences-members.tsv): 16 by a planted fault, all now closed by five documents of s_sentences.py, 17 by counting values, closed by the others. A coarse table: only members with too few values were looked for. INFERENCE: there may be more.

## What no document of the set can test

| Cause | Claims | No | What else would show it |
|---|---|---|---|
| what a build does inside (steps, digits really read, order of storage) | 20 | 107 315 428 522 524 573 612 613 629 743–752 758 | reading the program; the live record of a compiled run |
| judging | 12 | 56 706 710 714 717–723 725 | run_test.py, the runner's own tests |
| a build's limit | 6 | 702–704 707 711 712 | the build's own tests at its named limit |
| storage | 5 | 42 708 713 715 716 | runs with allocations made to fail |
| words on standard error | 4 | 6 217 705 709 | a check of the message; INPUT fixes only the byte. The runner asks for some word at exit 2 |
| the text isn't JSON | 3 | 89 91 106 | documents as files, as in edition 3's set |
| the runner reads `start` in every line | 3 | 79 81 185 | the same |
| says how a rule was found | 3 | 314 492 498 | the proof or a count |
| a line feed inside; half a surrogate pair | 2 | 101 80 | documents as files |
| a document of 8,000,000 bytes | 1 | 83 | one made by a script when it is needed |
| no line comes after it | 1 | 619 | nothing: an event without a commit ends the run |
| another rule comes first | 1 | 661 | nothing, see above |

## The planted faults

All faults with the document that fails are in [sentences-planted.tsv](sentences-planted.tsv). The sample of thirty, drawn by SHA-256 as the card says: **30 of 30 named documents fail**, with 1 to 435 of the 552 failing. This is no independent test of the table, since nearly every line got its document by a planted fault and none by reading alone. The 13 counted lines: planting NOT RUN. A fault is one way to break a sentence. A document that sees it need not see every other.

To repeat: `python3 ../tools/sentences.py sample` (or `none`, `rest`, or numbers), with LOOM_TREE, LOOM_EV and LOOM_WORK set as for lab.py.
