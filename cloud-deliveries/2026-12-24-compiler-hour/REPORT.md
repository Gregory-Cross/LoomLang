# The hour about the compiler, prepared

**For the owner: [OWNER.md](OWNER.md), two pages.** Everything is PROPOSED; nothing is decided.

## Verdicts

1. **The compiler can do more than its pages say.** On Linux 884 of 910 starts of the shelf and of the sets of editions 3 and 4 compile and give the evaluator's record, byte for byte, for both observers. None differs. Definitions by rules compile, if some rule always fits.
2. **19 of the other 26 need only a patch that is already written and read twice** (`second-reader`, `A-FINAL.patch`). With it the whole shelf compiles; 30 of 30 starts tried here are the same.
3. **On Windows much less is shown.** The records on main have counted runs for edition 1 only. For edition 3 its own freeze page says that they are due; for edition 4 and the shelf I found none.
4. **97 % of a compiled run's time is the record.** Without it, in a trial of about ten lines, five programs took 4 to 21 ms instead of 135 to 1,208, and the graph on 42 points 0.9 s instead of 47 (evaluator: 166). Answer and price were the evaluator's in 863 starts.
5. **The bound on nested calls matters only without the record.** At depth 800 the record has 1 GB and grows with the square. Without it, and with one larger number, 600,000 calls ran in 2.3 s.
6. **Trust:** the weakest place is the C runtime, which is only tried. The single piece that shortens the list most, among those whose size is known, is the proof about C texts, finished for edition 4: 2,000 to 2,500 lines of Lean (INFERENCE).
7. **My lean: order A, reach first,** with another reader for the proof beside it. The best argument against it stands on the owner's page, and I have no full answer to it.
8. **Stop:** milestone B, M1's reruns, repairs for editions 1 and 2. The Windows image checks are a question for the owner.

## Open

1. **For the owner:** the order; which form of a run is the normal one; whether Linux may come first; whether visitors may compile.
2. **Before much more is proved:** the choices about the memory limit and negative numbers, at least on paper.
3. **The size of "record on request" is the least certain:** the trial has ten lines, a finished form perhaps 100 to 200.
4. **text-theorem-four was still at work** when I read it (2aa5fb9f, 20:29 UTC); nobody else has read its proof. What I say of it is what it says of itself.
5. **The owner's page changed once more after its second reader.** Nobody has read the last changes ([READERS.md](READERS.md)).

## NOT RUN

Windows and the pinned compiler, all of it; Lean; clang; the memory limit or integers in any compiled form; the no-record trial with rules that may not fit or on other inputs than named; the two trials' behaviour when memory runs out; step counts beyond depth 800 against the evaluator.

## Where things are

| | File |
|---|---|
| 1 the ten questions, pushed before I read any plan | [QUESTIONS-FIRST.md](QUESTIONS-FIRST.md) |
| 2, 3 what compiles, how fast, where the time goes | [MEASURED.md](MEASURED.md), `results/`, `tools/` |
| 4 what must be trusted | [TRUST.md](TRUST.md) |
| 5, 6, 7 eight steps, three orders, what to stop | [NEXT.md](NEXT.md) |
| 8 the owner's pages and their readers | [OWNER.md](OWNER.md), [READERS.md](READERS.md) |
| planted faults | [PLANTED.md](PLANTED.md) |
| three trial patches, not for installing; five programs again in C and Python | `patches/`, `twins/` |

The tools need a scratch folder in the variable `S` with the trees that MEASURED.md names. Subagents wrote the C and Python programs, searched the Windows records and measured the size of earlier work; the numbers from the last two are theirs, and I checked only some.

Lessons: ask what a limit costs before planning to lift it; the bound on nested calls was hidden behind a record that grows with the square, and "rules" were already there. A page for the owner needs a reader who knows nothing: the first one found the dependency between the orders that I had missed.
New ideas: PROPOSED · write each line of the record once instead of twice, 14 to 45 % less time at the same bytes (runtime) · keep records packed, a tenth or less (quick start, compile script) · the short output carries the fingerprint of the start document, so the full record can be asked for later (record on request) · for programs whose price is proved as a formula, give answer and price without a run (E4-shelf, optimizer) · `compiler/README.md` should begin with what works today (visitors' pages)
