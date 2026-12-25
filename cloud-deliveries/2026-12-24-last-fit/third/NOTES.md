# Is there a third kind of text that the check takes and the runtime reads otherwise?

Labels: SOURCE (read or run, with the place), INFERENCE, PROPOSED. Linux, gcc 13, production form, runtime of the clone.

**No third kind was found for which a supposition is false.** Two things beside it were found: one about names, which the premise of the theorems lets pass, and one about the size of a driver's array, which can only end in a crash.

## 1. Beside the suppositions: a program that the language reports for its names

SOURCE, RAN: `python3 -B names.py CLONE NEW_FOLDER EVALUATOR`. In the kept text `count`, rule 1 of `f` has the head `[peano.1(p), w]`. Name `w` also `p`, in the document and in the text, let the local that read `w` read the first `p`, and put the digest of that document into the text. Three lines differ.

| Who | Says |
|---|---|
| `accepts`, `belongs` | yes; `Program.admitted` and `screened` of `../E4` are true for it too |
| the evaluator | exit 0 with a **report**, `duplicate-pattern-variable` |
| the image of this text | exit 0 with a **run**, last line `public-projection` |
| `textcheck4` | `refused: the language gives no run, but a report` |
| the compiler | writes another text, which only reports |

- **No supposition is false**: the image does what `Starts` and `Assumed` say of this text (`grounds` is 0 there, and Lean's example machine gives the same payments and the same end).
- **What is too weak is the premise.** `start_right` and `belongs_right` ask that `../E4` admit the program. That program has no names of variables, and `admitted` "doesn't look at" the names of sites either (SOURCE: head of `Admission.lean` of `../E3`). So for names alone the premise holds where the language gives a report or refuses, and then "the record that the language prescribes" isn't what the evaluator gives. THEOREMS.md, 5 and 7, says "let the edition admit the program p itself", and 7 names no premise at all.
- The same class, SOURCE, RAN: programs that the evaluator refuses with exit 2 only for a name, while the image runs with exit 0: two sites of one name, a parameter twice, a parameter or a definition with a dot or with the name of a site, a site `entry`, a choice with a dot. They stand in gen.txt as "the evaluator refuses".
- PROPOSED mend: a sentence in README (the row "the program is one that the language admits") and in THEOREMS 5 and 7: Lean's `admitted` speaks of resolved programs; that names are in order is asked by `textcheck4` alone. Stronger, and more work: a Boolean clause on `Written` that says so, as a conjunct of `belongs`. NOT RUN.

## 2. A driver's array of any size below 2^63

SOURCE, RAN: `python3 -B room.py CLONE NEW_FOLDER EVALUATOR`. In `turns` the driver's array has 2 cells. The check also takes every greater number below 2^63 (`r.arity ≤ d.room`; `sound` bounds it).

| Cells | Lean | C |
|---|---|---|
| 2, 3, 2^10, 2^17 | taken | exit 0, same record |
| 2^20, 2^32, 2^38, 2^58 | taken | signal 11, some lines, no last line. 2^20 with an unlimited stack: exit 0, same record |
| 2^62, 2^63 - 1 | taken | gcc refuses the size |
| 2^64 + 1, 2^64 + 2 | refused now | signal 11; exit 0 |

- No falsity: it never ends with exit 0. INFERENCE: it can't, since `a1_carry` writes every cell from the first to the last, and the first ones lie below the stack. A full stack counts as a limit in `c_run`. But `c_enter` has no "or a limit" for it, as it has none for any other full stack.
- PROPOSED mend, one clause in `sound` or `driven`: some way of the driver has just `room` arguments (`d.ways.any fun (i, _) => (t.rows[i]?.map (·.arity)) = some d.room`). The compiler prints this number (`Group.room` in arms.py), and the three kept texts with a driver have it (RAN by a script over the texts; the clause itself NOT RUN in Lean).

## 3. The order of the definitions

SOURCE. `a1.h` says of `ruled`: "Their definitions are in the order of their names". `laid` doesn't ask that; `belongs` and `textcheck4` do, since their readers sort. RAN: with another order the record has the members of `head_coverage` in another order and is the same as JSON. Neither the suppositions nor `Outcome` speak of it. No mend needed.

## What was READ (`Source.lean`, `CText.lean`, `Assumed.lean`, `Begins.lean` against the runtime)

| Where C could read otherwise | What holds |
|---|---|
| `choice_number` halves the table, by `strcmp` | Sortedness is demanded: the tree is compared with `p.tree`, whose choices are the three built-in ones and then `insert`, by code points. `plain` lets only ASCII through, so that is the order of the bytes. Equal names are refused by `Nodup`, also with `option`, `order`, `truth` |
| numbers | `read` prints the tree again and compares each character: no leading zero, no octal, no suffix. Free numbers are the four table sizes, `room`, alternatives, tags: all below 2^63. The number of a driver stands only in identifiers. All others follow from the program. Counts of choices are strings, and C compares them as such (`by_length`, `strcmp`) |
| strings | `plain`: letters, digits, `_ . - ` and space. So no trigraph, escape, NUL, percent sign, line break or comment. An empty string isn't NULL for C, and Lean keeps the two apart as well |
| names as identifiers | none. Names stand only in strings; identifiers have numbers. Two drivers of one number are refused |
| two sites or definitions of one name | `laid` takes them. Lean's `firsts` and C's `first` count their visits together in the same way; C refuses copies that differ in form (`valid_copies`: "Admission shape", exit 2), and definitions of one name side by side |
| arms twice or out of range, choices not covered | `laid` takes them. Both take the first arm; an arm out of range is exit 2 (`valid_analysis`); without a path C has a fault, and Lean says nothing |
| arrays of length 0 | tables of size 0 aren't printed or are refused by `valid`; a second size of 0 gives "argument set width", exit 2 |
| the order of `written`, of the functions, of the ways of a driver | free; without effect on the record (RAN) |
| the digest | any `plain` string; C and Lean compare it with that of the start in the same way |

## What RAN

`python3 -B gen.py CLONE FOLDER EVALUATOR`; the docstring says how. `judge.lean` finds a program from the tree of the text itself, and asks `accepts` for it; so it judges "for SOME program". Two rounds (`--seed=1 --edits=7000 --wild=400 --run=48` and `--seed=2 --edits=9000 --wild=700 --run=90`; they overlap) over ten kept texts: sum, turns, three, count, two, ways, branch, shared, zero, entry. Raw: gen.txt.

| Both rounds together | |
|---|---|
| edits judged | 158,413 |
| other texts that `laid` takes for some program (edits and other programs) | 17,150, of which 14,182 not run |
| built and run, the kept ones included | 2,738 images, 80,992 runs; 8,292 runs of these with the address and undefined-behaviour checks |
| exit 0, compared with Lean | 60,734: 47,261 runs and 13,473 reports, **no difference** |
| exit 0 without that comparison | 25, of one text in each round (no answer of Lean in 120 s) |
| records compared with the evaluator's and equal | 22,431, and 72 equal but for the order of members |
| not equal | 24, all of one program with one name twice in a head (section 1) |
| the evaluator refuses, the image ends with exit 0 | 3,444 runs of about 190 texts, each for a name (section 1; for the two texts with a name twice in a head and one ground more it says "2 pre-entry faults") |
| signals | 800, and all with a driver's array of more than 9,999 cells (section 2) |
| other exits that aren't 0 while Lean gives a run or a report | 11,064; the words stand in gen.txt: a copy that differs, a full table, the build's depth, a case number beyond 64 bits |
| not built | sizes that gcc or the linker refuses |

- **Judged twice.** Each exit 0 is compared with what the suppositions leave possible (`judge exec`: `orderly`, `grounds` and the example machine of Model.lean, on this very text), and with the evaluator's record of the text's own program where the language admits it.
- **The instrument sees the known holes.** Texts that `laid` took before the two clauses are run apart ("old" in gen.txt). It found by itself: the choice declared twice, in both directions (report where Lean has a run, run where Lean has one or two grounds: `s_report`, `s_run`), and the array of 2^64 + n cells (signal 11). Both stand under "old ... M" and "old crash, room".
- It also caught a fault of my own in an earlier form of the script (an edit that wasn't applied by the judge), by the same comparison.

## Not covered

- Bounds that were reached: 18 of 20 times the edits (a share of all, of each kind as many), and the texts that were run (a share of those taken). gen.txt says for each text how many.
- NOT RUN: Windows and its compiler; other gcc options; texts with more than 400 rows; the development form; a storage that is refused.
- The lines before `#include "a1.h"` are no part of the text that `read` sees (A1_DEPTH, A1_FILL and the switches of the edition). The theorem says nothing of them.
- The offer in bytes and `Start` in Lean are matched by a reader in Check.lean, which isn't proved.
- The judge's own way from a tree to a program isn't proved either: where it finds none, it says so (`R:no-program`), and such a text wasn't run.
