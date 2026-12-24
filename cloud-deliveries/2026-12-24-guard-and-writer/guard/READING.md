# The guard of the proofs

SOURCE, read and run here on Linux with Lean 4.34.0, unless marked.

## What stays of the three patches

| Part | Given the fingerprints | Why |
|---|---|---|
| `fingerprints.patch` | **in**, with one more job: it looks for axioms too | A process of its own, which runs nothing of a proof file, now says both. Its 142 and 38 numbers came out the same here |
| `names.patch`: rules on names | **out** | Both ways that they close move a fingerprint |
| `names.patch`: the kernel reads `Shelf.lean` too | **in** | Only this notices a false theorem there |
| `names.patch`: sources before and after the build | **in** | A proof file could write the list of fingerprints anew |
| `pins.patch`: the finished constants brought into the audit | **out** | It keeps the pins' words true against proof files. Changed theorems move their numbers anyway. What is lost stands below |
| `e3/06`, the guard: search for words, instances, `implemented_by`, elaborators | **out** | They refuse honest files, and each wrong file that they notice is noticed otherwise |
| new: a false example in the audit, which Lean must refuse | **in**, 7 lines | Else a file that skips the examples passes when nothing else is wrong |

So `E3-guard.patch` **takes the place of `e3/06`**; it goes on `e3/05`. The pins stay word for word, and the reader of the shelf's files stands once again.

## Each part is needed

| Part | What only it notices |
|---|---|
| fingerprints | a weakened theorem under an instance, notation, macro, short name or field name |
| the axioms, there | `sorry` without its warning, `native_decide`, a private axiom |
| the false example | a macro or elaborator that skips the pins |
| the sources | a proof file that changes the audit, the list or the tool |
| the kernel again | a false theorem past the kernel |
| the comparison with the files | another program on the shelf |
| the pins | a theorem that says less, when somebody writes the numbers anew without reading. The check tries this for each fault with "mended" in its title |

@@RUNS@@

## What no check in the folder notices

It stands in the README of `E3-shelf`:

- **A new theorem that says less than it seems to.** Its number is new too, and the pins are read with the signs of the proof files. `pins.patch` would notice most of these. I left it out: 110 lines and a rule on names for every proof file, for the one day on which somebody reads the new files anyway. The README says what to look for on that day. For the team, if you see it otherwise: `pins.patch` would have to be fitted to this guard.
- **What a proof file does to compiled files or to Lean** while it is built.
- **A changed file of the shelf together with a proof file that meddles with the reader.** I tried it: it passes (`o-json-and-reader`).

The way round the fingerprints that guards-last-lines feared, a module named `Std`, doesn't work: @@STD@@

## Whoever adds a program

`Shelf.lean`: its files. `checks/check.py`: a row in `PROGRAMS`. `checks/Audit.lean`: the names into `named`, each statement as an `example`, a line `same`. Then `python3 -B ../E3/checks/fingerprints.py --write`. (Edition 4: `Shelf4.lean`, `data`, `same4` and `same3`.) It stands in both READMEs.

## The two sentences for THEOREMS.md

**Both are right; take them.** `run_exactly_one` says: for each program, schedule, input and allowance there is one outcome and no other. One of its five ends is `malformed`. `admitted_never_malformed` says that this never comes with an admitted program and input, so "it needs a program or input that isn't admitted" is right too. Edition 4's sentence leaves out "for every program, input and allowance", which the top of that list says for all. The checks of quotations and pins pass with both.
