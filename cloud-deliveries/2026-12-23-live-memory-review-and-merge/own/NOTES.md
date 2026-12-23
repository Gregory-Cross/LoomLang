# Notes on the evaluator from the text (part one, step 1)

Written from `text/EDITION.md` and `patches/text-last-read.patch` alone, before any other patch, evaluator or check of the draft was opened. SOURCE: the commit "an evaluator from the text alone, before the patches are opened" holds `own.py` as it was then. Since then only two members were added for the comparison (names in slots; the kind of size pass) and `seven.py` for part two. No line that decides an amount, price or refusal was changed after the first comparison.

**How it differs in method** (INFERENCE). It counts nothing up or down. It keeps every holder of table L-b as a cell and finds V at each check by walking from all cells. For last read it carries the set "can still be read" along while it runs, where the patch computes tables before the run.

**Where the text leaves a choice**

| Place | Choice | What I took | Does a number of the limit depend on it? |
|---|---|---|---|
| L-d, phases | none are given for an event with growth 0 | the order for checked events only is compared | no; E3 has them |
| L-f, prices | `requested` when W refuses `add` or `sub`, before c is known | not compared | no; E3 has it |
| L-f, an event short in W and in C | which numbers `deficits` shows | only the axis is compared | no; E3 has it |
| L-b, last read, moment 3 | whether bindings of an outer let of the same activation are meant | yes, "a binding" of the activation | yes, but only this reading fits "can't be read again in its activation" |
| L-b, one child in both positions | whether a binding made inside counts among what is read later | no: "a new one in each run" says it | yes; the text decides it |
| L-c | what a definition with rules but no rule has as room | 1 + k, as the text says | yes; decided |

So no choice is left that changes an amount, a price or a refusal. The three that are open belong to edition 3 and L-f sends the reader there.
