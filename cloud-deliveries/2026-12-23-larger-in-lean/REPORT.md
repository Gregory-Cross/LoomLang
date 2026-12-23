# The larger language in Lean: read, corrected, and all seven operations in it

Written 2026-12-23 19:31 UTC, after everything else here was pushed. The patches go onto main at 9703460, the newest main then.

| Part | Verdict |
|---|---|
| The extension by five operations | **PASS WITH NITS.** The claim is true: a program of edition 3 behaves in the larger language exactly as before |
| My corrections, product and division | author's verdict only: **they need a reader** |

**Order of the patches:** `extension/EXTENSION.patch` of the branch `claude/cloud-2026-12-23-lean-third-reader`, then `1-CORRECTIONS.patch`, `2-PRODUCT.patch`, `3-DIVISION.patch`. `ALL.patch` is on main already, the very same tree.

## Still open

1. **Owner:** the steps of `and`, `or`, `xor`. R+1 is built; it is one line.
2. **Owner:** the numbers of a division in the order quotient, remainder, tuple. Built so.
3. **Owner: where the next edition grows.** My answer: beside, in `reference/lean/E4`, once edition 3 is frozen. DECISIONS.md already says that the Lean version of edition 3 stands in `reference/lean/E3`. Price: a second text of 10,700 lines, 7,700 of them the same. Best argument against: one text with a proof that the old one lives in it says more than two side by side.
4. **A reader** for my three patches. First: the new theorems in `Edition3/Same.lean` and `Record.lean`, `Act.made` and `Effect.commit` in `Names/Run.lean`, `divmodQuote` in `Price.lean`, `opLits` in `Names/Invariant.lean`, the standing zero in `Decode.lean`.

## What the review found ([REVIEW.md](REVIEW.md))

- **What the theorems left out:** that the map from the old text to the new one loses nothing, and that a document's names are in order as before. Both are true and now proved.
- **The map is honest,** and the frozen copy is the real old text. I compared both as terms inside Lean.
- **If copy and text change alike, nothing noticed it.** The script that could was in no list of checks. Now it is, and it needs no older folder.
- **One fault in the program, none in the text:** `e3run` crashed on a left shift with enough work but too little construction, such as `1 shl 2^40`. Mended.
- **Prices and digits:** 0 differences between page and evaluator on 10,384 documents, and between page and `e3run` on 5,660. The Lean text has no digits read; that part of the record is left out.
- **Ten faults of mine:** the extension's checks noticed 5. Now all 10 are noticed.
- **1,300 drawn programs in 7,800 runs:** 0 differences from the evaluator.

## Product and division ([DIVISION.md](DIVISION.md) was written first)

- **Done, both.** The division is right for all numbers. For the divisor 0 it gives ⟨0, x⟩.
- **Three values in one event.** The k-th value formed is value k, and every event pays as construction exactly the cost of what it forms.
- The other theorems on names stand word for word. For programs of edition 3 the old sentences hold without a condition.
- An example: Euclid's algorithm, proved for all pairs with its exact price.
- **Checks:** 2,032 theorems on Lean's three axioms at most, no gap, no native step; 1,800 more drawn programs in 10,800 runs and 305 stored documents without a difference; 64 of 64 planted faults noticed.

## NOT RUN

Windows and macOS; a proof checker other than Lean's own; the draft's price 2(m+1); the digit steps of product and division, which aren't modelled; the earlier rule for names with the later operations beside an evaluator, since none has both; `edition3.py` with a renamed library; the state after patch 2 alone with all planted faults (one of them needs patch 3).

One subagent wrote the model of the page from the page alone. The rest I did myself, since each part needed the one before it.

Lessons: a proof that two runs are the same through a map says little until the map is proved one to one; and a guard that no list of checks names is no guard (`REVIEW.md`, part 1).
New ideas: PROPOSED (1) compare a frozen copy with its source as kernel terms, `tools/Frozen.lean` (Lean text, any copy made by a script); (2) stop drawn programs at the exact prices of their own events, `tools/drawn.py`, so that every refusal is met on its border (evaluator, compiled programs); (3) state "every event pays the cost of what it forms" as a rule in the page, since it holds for all seven operations and would catch a wrong construction in a new row (pages); (4) run every start of the old edition under the new profile too, as check 5 does now (evaluator).
