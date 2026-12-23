# The larger language in Lean: its reader, and a place for it

Written 2026-12-23 21:21 UTC, after everything else here was pushed. The work started from main at 9703460. Main is now at 1c991f7, where edition 3 is frozen; all patches here still apply there.

| Patch | Verdict |
|---|---|
| `1-CORRECTIONS` | **PASS** |
| `2-PRODUCT` | **PASS** |
| `3-DIVISION` | **PASS WITH NITS.** Nothing is wrong. Two things were missing, and `4-READER.patch` adds them |
| `4-READER` and `PLACE`, both mine | author's verdict only: **they need a reader** |

**Install only `PLACE.patch`.** It adds `reference/lean/E4` with all seven operations and my corrections, and changes no file. The other patches turn the folder of edition 3 into the larger text; they are needed only if the owner wants a full copy.

## Still open

1. **Owner: the place.** My answer is a folder `E4` that stores only what differs from `E3`: 4,280 lines of Lean instead of 11,176.
2. **Owner:** the steps of `and`, `or`, `xor`. R+1 is built.
3. **Owner:** the order quotient, remainder, tuple. Built so.
4. **A reader for `PLACE.patch`.** First `Borrow.lean` (121 lines), `Edition3/Text.lean` and `Real.lean`, `Digits.lean`, and `event_numbers` and `division_event` in `Names/Paid.lean`.
5. **The page's author:** the least construction shown for a refused division could be max(5, a−b+4) instead of 5. It would be sharper and still true.
6. `e3run` gives no answer within 20 seconds to a paid left shift by 8 or 16 million. The cause wasn't looked for.

## What the review found ([REVIEW.md](REVIEW.md))

- **No theorem is weaker than its words, and no hypothesis is never met.**
- **But a weakened statement went unnoticed.** Of my twelve faults the checks noticed 8. The other four made a statement say less while its proof still went through. The statements now stand twice, and all 12 are noticed. The Lean text of edition 3 on main probably has the same gap for its theorems on names (INFERENCE).
- **Missing was the link from a division to its numbers.** Now proved: after m values the quotient is value m+1, the remainder m+2, the tuple m+3.
- **Prices, digits and refusals:** a model written from the pages alone, 2,000 drawn programs and all pairs of operands up to 70, in 73,119 starts: 0 differences from the evaluator and from Lean ([drawn/RESULT.md](drawn/RESULT.md)).
- **The digits read are in the text now.** Proved: they lie inside the operands, and with the headers they settle the result. They equal the evaluator's in 8,763 events of drawn programs.

## The place ([PLACE.md](PLACE.md))

- **One command, `borrow`,** lets a file of E4 take declarations from a file of E3. Lean reads them there at each build and checks them again. No copy, no script.
- **Written out whole, E4 is the reviewed text,** in all 36 files compared.
- **"A program of edition 3 behaves as before" is a theorem between the two texts.** Lean reads the old definitions from E3's own files and compares them with the compiled E3, term by term.
- **The price:** all editions that borrow from one another need one version of Lean, and a frozen one never changes. An edition can be written out whole and then stands alone.
- **Checks on E4:** 2,071 theorems on Lean's three axioms at most, no warning; 34 of 34 planted faults noticed. The text after `4-READER.patch`: 69 of 69.

**Not blind.** By a wrong command I saw parts of the author's proofs before part 1 was written. So a subagent that hadn't seen them wrote [BEFORE.md](BEFORE.md).

## NOT RUN

Windows and macOS; a proof checker other than Lean's own; the price 2(m+1); the author's planted faults on patches 1 and 2 alone; drawn programs with rules or unmatched calls; `--earlier` with the later operations; paid shifts of millions of digits; a fifth edition beyond one trial build; all 34 faults again after two last small changes in E4 (the five that these touch were).

Lessons: a statement that stands in one place can be weakened without any check speaking; repeat it word for word where the build reads it, and plant that fault (`REVIEW.md`, parts 2 and 4).
New ideas: PROPOSED (1) let later editions borrow from frozen ones instead of copying them, also where pages or models repeat an older edition (Lean text, pages); (2) for every table of digits or fields read, prove that two inputs which agree there give the same result (compiled programs, records); (3) repeat the theorems on names word for word in the checks of edition 3 as well, in the next edition's folder, since E3 is frozen (Lean text).
