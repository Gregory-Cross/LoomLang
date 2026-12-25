# From a program to its C text, in edition 4

> Loom compiles a program to a C text. If the check of this folder says yes to that text, and a run of it with edition 4's runtime ends with exit code 0 and a last line of the kind `public-projection`, then the run made the payments that the language prescribes, one after another, and ended as it prescribes. This is proved in Lean, for programs that the language admits, from 29 stated suppositions about the C compiler and the runtime. The suppositions are tested, not proved. One of them is that each single payment is computed correctly.

**What you must believe.**

| | |
|---|---|
| the 29 suppositions | 4 about C, 22 about single functions of the runtime, 3 about the beginning and the end of a run |
| each payment is right in itself: price, sum, product, quotient | one of the 29. What is proved is that the right steps are asked for, in the right order, on the right values |
| the check has read your document rightly | its reader isn't proved |
| the run got the start that your document describes | a Python program prepares it. The compiled program compares a digest that it is given, and computes none |
| the program is one that the language admits | the check doesn't ask for this |
| the Lean text of edition 4 says what the page says | a person must compare |
| Lean | its kernel and three axioms; for your own texts its compiler too |

You need not believe the program that wrote the C text.

The compiler of this repository turns a program of Loom into a file of C, *the text*. C compiles it together with a library written by hand, *the runtime*, `compiler/m2/runtime`. This folder has a check, written in Lean 4, that takes a text and a program and says yes or no. It proves: if the check says yes, if the C compiler and the runtime do what is supposed of them here, one step at a time, and if the run ends with exit 0 and closes with a line of the kind `public-projection`, then the record of the run is the one that the rules of edition 4 prescribe. **The suppositions are 29, each with a name, and none of them is proved.**

[THEOREMS.md](THEOREMS.md) has the theorems in words. What a run, a price, an allowance and a record are, says [the README of ../E4](../E4/README.md); all rests on that folder.

**Standing.** This folder has no authority. The rules are on [the page of edition 4](../../../compiler/m2/editions/E4/EDITION.md). No compiler and no evaluator uses this folder.

## The words

- A *text* here is a C file as the compiler writes it: a table with one row for each place of the program, some lists of numbers, and functions whose lines are calls of the runtime.
- A *start* is what a run gets: the program's literals, the input, the allowance, and perhaps the plan of an interruption. An *offer* is a start without its formalities.
- The *record* means here: the events in order, each with its place, its visit, its row of the price table and its price; the balances behind each event, which its line calls `settled`; and the end. (The member `available` of the last line isn't the balance at the end, but that behind the selected event.) Other members of the lines of a run are not spoken of.
- A run that ends with exit 0 writes one of two last lines. If its member `kind` is `public-projection`, a run has closed. If it is `pre-entry`, there was no run, and the one line says why: a *report*.
- A *supposition* is a sentence that a theorem takes for granted. It is no axiom of Lean: it stands in the theorem, before the conclusion.

## What is not proved

- **The suppositions.** 26 stand in `Assumed` (`Text/Assumed.lean`): 4 about C (`c_`) and 22 about single functions of the runtime (`r_`). 3 stand in `Starts` (`Text/Begins.lean`), about the beginning and the last line of a whole run. They were tried on the real runtime, by many runs and with planted faults; a trial is no proof. An example machine in Lean satisfies all of them, so they don't contradict each other. That doesn't show that they are true.
- **The arithmetic of the runtime.** One of the suppositions, `r_step`, says of each single payment that its price, its value and its line are right. So nothing is proved here about the long division or the product in `a4_nat.c`.
- **That a document says this program.** The theorems speak of a program as Lean holds it. The program that reads it from a JSON document is written in Lean, and nothing is proved about it. For the eighteen texts here it is compared.
- **That the compiler always writes a text that the check accepts.** Each text is checked by itself. For a definition by rules that may match nothing the compiler has no text, and the check says no.
- **That a run ends with exit 0.** A limit of the computer or of the build may stop it: memory, the depth of calls. Then the exit isn't 0, and nothing is said about the record.
- The other forms of the compiler: only what it writes for `production` is read here.

## The eighteen texts

Each stands in `texts/` beside its document, and Lean's kernel computes the check's yes for it. They show that the theorem isn't about nothing; the theorem itself needs none of them.

| File in `Text/` | Texts | What they have |
|---|---|---|
| `Real` | `shelf` ([program 01](../../../examples/01-add-and-budget/README.md)), `zero`, `shared`, `whole` | one definition: `let`, tuples, cases, a shared place |
| `Choice` | `larger` ([02](../../../examples/02-larger-number/README.md)), `double` ([06](../../../examples/06-check-a-double/README.md)), `pair`, `branch`, `ways` | choices |
| `Called` | `sum` ([03](../../../examples/03-recursive-sum/README.md)), `walk`, `loop` | calls, and jumps |
| `Twice` | `entry`, `turns` | an entry that is called; definitions that hand their last call to one another |
| `Later` | `seven` | the seven operations of edition 4 |
| `Three` | `three` ([15](../../../examples/15-divisible-by-three/README.md)) | three definitions that go round |
| `Ruled` | `two`, `count` | definitions by rules |

## Build and check

Needed: a clone of this repository, Python 3.9 or later, and `elan`, Lean's installer, which fetches the Lean that `lean-toolchain` names (4.34.0). There is no library besides Lean's own. Work in this folder. Where `python3` is unknown, write `py`.

~~~
python3 -B checks/texts.py             the texts are what the compiler writes; needs no Lean
python3 -B checks/check.py             the theorem and the four short texts
python3 -B checks/check.py --texts     also the other fourteen texts
python3 -B checks/faults.py            plants faults in copies; each must be noticed. For those who change the folder
~~~

Measured on Linux with Lean 4.34.0, one step after another:

| | Time | Memory, at most |
|---|---|---|
| `check.py`: build from nothing, with what is needed of `../E4` | 2 min | 2.9 GB |
| `check.py`: the kernel again | 1 min | 2.7 GB |
| `--texts`: build of the other fourteen | 2 min | 5.2 GB, for `Three`; else 4 GB |
| `--texts`: the audit | 16 s | 1.9 GB |
| `--texts`: the kernel again | 6 min | 5.5 GB, for `Three`; else 4.1 GB |

So 4 GB of free memory are enough for the theorem, and 6 GB for all. `--fresh` does the same from nothing in a temporary folder.

`check.py` does one step after another on one processor, so that the memory stays small. **`lake build` alone works on several files at once: with 8 GB set the variable `LEAN_NUM_THREADS` to 1 first.** `lake build` builds the theorem and the four short texts, `lake build Texts` the others.

**What the check does.** (1) It asks the compiler for the eighteen texts again and compares them. (2) It builds, and a warning is a failure. (3) It writes every declaration of the folder, and of the files of `../E4` under it, out as plain text, builds each anew from that text and gives it to Lean's kernel, which begins with nothing. An axiom beyond Lean's three ends the check. (4) It compares the main statements, each with all the definitions under it, with the fingerprints in `checks/fingerprints.txt`. So a supposition that is changed there is noticed, even if every proof still holds. A fingerprint says that a statement is as it was, not that it is right.

To see what a statement rests on: `python3 -B checks/fingerprints.py --under LoomText4.start_right`.

Your own program: `lake build textcheck4`, then `.lake/build/bin/textcheck4 LIST`, where each line of the file LIST names a start document and a C text. It runs the same check by compiled Lean, so for its yes you trust Lean's compiler too, and the reader of the document.

## What to read

To know what the theorem says you need not read a proof. Read `Right` at the end of `Text/Assumed.lean` and `start_right` in `Text/Begins.lean`; then `Assumed` and `Starts`, the suppositions; then what they are made of: `Machine`, `Memory`, `Machine.line` and `Machine.At` in the first half of `Text/Assumed.lean`. `accepts` stands at the end of `Text/Source.lean`; what it computes need not be believed, only proved, and that is what `text_right` does. The language's side is `outcome` and `enters` in `../E3/LoomE3`, with the prices in `../E4/LoomE4/Price.lean`.

| File | Content |
|---|---|
| `Text/Chars` | texts as lists of characters; the command that reads a file |
| `Text/CText` | the tree of a text, how it is printed, how it is read back |
| `Text/Source` | programs, the tree that the text of a program must have, and `accepts` |
| `Text/Assumed` | what C's lines mean, the suppositions, and what is said of a text (`Right`) |
| `Text/Tree`, `Beside`, `Rules`, `Right` | the proof; its end is `text_right` |
| `Text/Begins` | whole starts: a run, a report, or neither; `start_right` |
| `Text/Digest` | the digest that a text carries, with SHA-256 in Lean; `belongs_right` |
| `Text/Model` | the example machines that satisfy the suppositions |
| `Text/Kernel` | how the kernel computes the check |
| `Text/Real`, `Answers` | the four short texts; one text that gives a run and a report |
| `Text/Choice`, `Called`, `Twice`, `Later`, `Three`, `Ruled` | the other fourteen |
| `Check` | the program `textcheck4`, a tool, no part of a proof |
| `texts/` | the texts and their documents |
| `checks/check.py`, `texts.py`, `fingerprints.py` | the check and its parts |
| `checks/Judge.lean`, `Export.lean`, `judge.py` | step 3 |
| `checks/Audit.lean` | with `--texts`: the programs are those of the documents; the statement written out once more; machines with limits; texts and drivers with a fault are refused |
| `checks/faults.py` | the planted faults |

The numbers L1, L2, … in the comments of the Lean files count the rules of the layout in a note of the authors that isn't in this repository. The layout itself is `Source.tree` in `Text/Source.lean`; the compiler's side is `compiler/m2/machine/a1_emit.py` and `calls.py`.

**After a change of a statement or a definition:** read what the check says has moved, then write the list anew with `python3 -B checks/fingerprints.py --texts --write`.
