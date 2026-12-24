# C. The reader that always ends

**Verdict: take, in the mended form [17-reader-that-ends.patch](17-reader-that-ends.patch), after the freeze.** The delivered reader is right as well: I found no document on which it differs, and its bounds are never reached. But it copies about 110 lines of edition 3's text, it had no proof that the bounds are enough, and no check that is there today would notice if they weren't. The mended form copies nothing and proves it, for all nine functions.

**The owner's question:** *May the reader of edition 4's Lean text be changed so that Lean itself knows that it always ends and does exactly what its text says, with no change to edition 4 or to any price?*

SOURCE, run or read here, unless marked. The patch stands on the finished tree `97fc6860…` and gives `d4cfed97dd1ce6f24da7dfc7d0151503feba603f`. It also applies right after patch 16, without the owner's patches.

## What the mended form does

The text of edition 3 is still borrowed word for word. Each of the eight borrowed functions is read as one *round*: the name that it calls itself by is bound to "whatever does the rest". `expr`, which edition 4 has in its own words, gets the same head line. A function of the reader is then a fixed number of rounds, taken from the size of what it reads. The numbers are those of the delivery.

## What is proved (`LoomE4/DecodeEnds.lean`, 572 lines, Lean's three axioms, no gap)

For each of `readValue`, `readItems`, `readMembers`, `build`, `rootGrounds`, `reservedGrounds`, `expr`, `pattern`, `closure`:

1. it satisfies the equation that its text writes down, in which no number of rounds occurs (`…_text`);
2. every function that satisfies this equation is the same function (`…_unique`).

So no document runs out of rounds, and the silent answer of `closureFuel` and the misleading text of `rootGroundsFuel` in the delivery can't occur. **More can't be said in Lean about the old functions**: they are `partial`, so Lean has no equation for them. That the old program runs its own text is trust in Lean's compiler, and the comparison below.

**Not proved:** that the text reads a document as the evaluator does. That is compared, as before.

## Line by line

Beyond the bounds nothing differs: order of the checks, texts of the errors, state. On paper all nine bounds suffice; `readValue` needs 2n + 1 for n letters and has 2n + 4.

## Old, delivered and mended beside each other

Everything that the reader finds out was printed and compared: name, grounds, program, input, names, or the text of the refusal.

| | Documents | A start | Grounds against entry | Document error | No start | Differ |
|---|---|---|---|---|---|---|
| all sets, shelf, visitors' pages, also what must be refused | 1,678 | 1,078 | 59 | 489 | 52 | **0** |
| drawn | 500 | 500 | | | | **0** |
| damaged in 25 ways, a fifth of them twice | 500 | 55 | 74 | 371 | | **0** |
| at the bounds of 100,000 visits and of 100,000 grounds, one below, at and above | 6 | 2 | 2 | 2 | | **0** |

The delivery had compared 1,469 documents, none of them refused.

**Time**, processor seconds, least of 5 ([logs/cpu.txt](logs/cpu.txt)): on eight large documents the mended reader takes 0.95 to 1.27 times as long as the old one; the most for pools of 5,000 labels (0.52 instead of 0.41 s). The delivered one is about the same. My first form was up to 1.7 times slower; `@[inline]` cured that. **Depth:** calls 20,000 deep are read alike by the old one and by my first form, 10,000 deep by the final one. Long before the stack ends, time does: the old reader needs over 25 s for about 14,000 tuples inside each other on this busy machine.

## Which check notices a bound that is too small?

Planted in the delivered reader ([logs/small-bounds.txt](logs/small-bounds.txt)):

| Bound | Checks 4 and 5 (`compare`, `later`) |
|---|---|
| 2, 3 or 4 for `closure`, `rootGrounds`, `build` | notice |
| **half of what it is, for `expr` and for the letters** | **notice nothing** |
| 2 less, for `closure`, `build`, `expr` | notice nothing, nor does check 9 (`testset`; NOT RUN on the rows above, it ran out of time) |

So here tests aren't enough; the proof is the check. In the mended form four new faults stand in `checks/faults.py`: half the rounds for letters, two too few for the pool, one level for `closure`, and a site that may be reached twice. All four are noticed, by the build ([logs/faults.txt](logs/faults.txt)).

## Before or after the freeze?

**After.** `FREEZE.md` says that the Lean text is *not part of* edition 4 and overrules nothing. So nothing is lost by waiting, while a change of patch 7 on the day would change a digest that others have checked. No page, price or frozen file changes with this patch.

**Edition 3's own text** stays as it is, with `partial`. The same could be done there, but fingerprints of its theorems would move. PROPOSED only if somebody wants it.

## Checked on the final bytes

`pins`, `quotes`, `edition3`, `compare` and `later` (both beside the evaluator), `testset` (843 documents), `build` with the audit, axioms from outside and the kernel again (49 files), `Beside`, `Statements` (793 pinned, 53 of them new), and `check.py` of `E4-shelf`: all passed (120 files by the kernel again).

## Open

1. My lines need a reader: 116 in `Decode.lean`, and the statements in `DecodeEnds.lean`.
2. NOT RUN: a build from nothing (`--fresh`), the other planted faults of E4 and E4-shelf, Windows, 100,000 *labels* below the reserved roots (too slow in all three readers; the theorem covers it).
3. Nothing is said about a whole-document theorem such as "a renamed document gives the same program". The delivery's proofs on single steps lead there; I didn't take them, since nothing uses them yet.

**Run again:** build `Beside652.lean` as a program in both trees, `docs.py`, `run.sh`, `tell.py`; `size.py` and `cpu.py` for times.
