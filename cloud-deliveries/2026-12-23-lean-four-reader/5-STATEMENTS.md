# 5. The parts that the author names for a reader

| Text | As strong as its words? |
|---|---|
| `Edition3/Text.lean` | yes. `reading` changes only which of two names is meant; the hits are right |
| `Edition3/Real.lean` | **nearly.** "So each theorem on `Edition3` is one on `LoomE3`" is too much for the three sentences in [part 4](3-WHOLE.md). "Nothing is missing" covers programs, prices and runs, as it says, and not the checks before entry or the names. Names with `instRepr` are skipped, said there |
| `digits_inside` | yes, for the ranges of the table. That the evaluator reads nothing else is compared, not proved |
| `digits_enough` | yes. Its condition speaks of the ranges of the first pair only, which makes it stronger. Two things that a reader may take from "they settle the event" aren't said: that the second pair has the same **ranges**, and that the ranges of the **size pass alone** settle the price. Both held for all pairs of numbers up to 6 digits, in all ten operations: 18,659,560 pairs of pairs (`tools/ranges.py`; its table is written from the author's, so it tests the sentence, not the table) |
| `event_numbers` | yes |
| `division_event` | **weaker than its words.** "Its quotient has the number m+1": the theorem says that there are *some* q and r with these numbers, not that they are the quotient and remainder of the operands. The text is right: exchanging them in the event breaks `Faithful.lean` (faults 11 and 12), and the value of the run is proved right. PROPOSED: a sentence that in every such event q = x / y and r = x mod y for the two operands |

# 7. My faults

`tools/faults.py`, [faults.txt](faults.txt): 18 faults, none in the author's list. All checks of the README ran in turn, but for `faults.py` itself.

- **Noticed: 11.** Eight by `lake build`, one by `build.py` (the axiom), two by `later.py`.
- **Not noticed: 7.** Five sentences or checks that say less, their proofs mended: `Edition3.kth_forming_event` without the price; `andHi_attained` as a mere bound; `shl_certified` without its second half; `same_names_in_order` in one direction; `Real.lean` without comparing values. One theorem left out by `without`. One changed definition, `oldRule`.
- The weakened `Real.lean` is noticed by the author's own `faults.py` (run: "not by Real.lean").
- **The cause is the one that the author found:** a statement that stands once can be weakened. Repeating it by hand covers 40 or so. `MEND.patch` adds **check 7**: a digest of the statement of each of the 625 theorems. It notices the four weak sentences and the theorem left out; the mended `Real.lean` notices `oldRule`. After a meant change one command writes the list anew, and `git diff` shows what changed.
- A definition that changes under the same words is not seen by check 7.

Faults 7 to 9 were noticed only because the proof about a program uses the theorem that I took.
