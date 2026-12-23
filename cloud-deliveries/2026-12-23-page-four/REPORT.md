# The page of edition 4, in the form for its freeze

Written 2026-12-23T22:18Z, after everything else here was pushed.

| | Verdict |
|---|---|
| **The page**, [page/](page/EDITION.md) | Ready for an independent review. PROPOSED: I am its author, and nothing is adopted |
| **Blind readers** | Three. **28 of 28 answers right, 12 of 12 whole records equal to the evaluator's, byte for byte.** Their 61 doubts led to the changes of the last two versions |
| **The page against the evaluator** | 0 differences: prices, sets, ranges, phases and refusals in some 9,900 starts, a wrong kind and a certified stop not among them, and 51 starts on what the reader takes. The evaluator itself gives all 1,016 records of the 508 documents of `set-for-seven` |
| **One whole page?** | No. It stands on edition 3's frozen page, bound by its digest, and copies nothing of it. Reasons: [DIFFERENCES.md](DIFFERENCES.md) |
| **Freeze draft**, [FREEZE.md](FREEZE.md) | Done, with nine things that must be ready before |

## Still open

1. **Owner: Q1, Q2, Q3**, built as leaned. [owner/OWNER.md](owner/OWNER.md) says for each where it stands and what a no changes. For three yeses there is `OWNER.patch`; for a no to Q1 there is a tested patch too.
2. **Owner, new, and only possible before the freeze:** shall a refused division show the range from max(5, a−b+4) instead of from 5? **Lean yes.** I found that this makes the range exact for every pair of widths but one, which ends the page's only inexact set ([proof](owner/SHARPER-S.md)). It costs one line in the evaluator and 2 of 508 documents. It isn't built in, since evaluator, compiled side, Lean text and records all have 5.
3. **Owner, asked before and, as far as I found, not answered:** halve the steps of the short division? Lean yes (SOURCE: `review-of-prices`).
4. **A reviewer** for the page: an hour with DIFFERENCES.md. Five places say something that the draft left open: white space, the name `entry`, what a live site is, what counts as a use of a value, and the endings of an incomplete run.
5. **The last wording has had no blind reader.** It differs from the version of the third reader by some ten sentences ([FINDINGS.md](FINDINGS.md), part 4).
6. **`freeze.py` knows only edition 3**, and the test set quotes sentences of the draft that this page words otherwise.

Statements are INFERENCE from my own reading and runs unless marked. "The evaluator" is commit 1c991f7 with the four patches of `seven-in-todays-evaluator` and `combined-final.patch` of dot/0472, built on Linux with OCaml 4.14.1.

## What is here

| | |
|---|---|
| `page/` | the four files for `compiler/m2/editions/E4`. Their links work from there |
| READING.md | step 1: the draft read as an implementer. Committed before I opened a report. The task's own text had named four findings, and the list says so |
| FINDINGS.md | step 2: every finding, and what became of it |
| DIFFERENCES.md | step 7: every difference from the draft, with its reason |
| `owner/` | step 4: the questions and the patches |
| `readers/` | step 5: starts, answers, doubts, the evaluator's records, the two versions that were read |
| `checks/` | `check.py REPO PAGE EVALUATOR [DRAFT]` for the page, `plant.py` for its faults, `probe.py` and `live.py` for the reader's rules, `members.py` for MEMBERS against the draft, `judge.py` for the 508 documents, `exact.py` for the range of a division |

## How far the checks can be trusted

- **Seen to fail:** 15 of 15 faults planted in the page, MEMBERS and the descriptor. A table with a missing member is noticed, 3 of 3 tried. The patched range fails against the unpatched evaluator.
- `probe.py` and `live.py` each notice an evaluator with one changed rule (tabs refused; rules after a head of variables taken as live), and `judge.py` two evaluators with another price or range. The other rules in `probe.py` had no planted fault of their own.
- **Nothing of edition 3 changes:** its page is the frozen one by digest, 14 quotes stand in it exactly once, and no long sentence is in both. That "What the reader takes" says the same as E3-a in other words is my reading and the 51 starts, no proof. The third reader found one slip there; it is mended.
- **The readers** wrote their answers without the evaluator, but nothing kept them from looking elsewhere except their instructions.

## NOT RUN

- Wrong kinds and certified stops in `check.py`. They are tried by the readers' starts 05, 08 and 21, and by the 508 documents.
- Any compiled program or image; Windows; the probe image; `check_pins.py`; `freeze.py` on the draft.
- Q2 with another order. The numbers for it are those of `set-for-seven`.
- The half steps of the short division, and the new range in the compiled side and in Lean.
- New pins for `combined-final.patch` and for `sharper-S-evaluator.patch`: I built without the locks there.
- A division without room for its buffer: no start brings it about.

Lessons: ask blind readers for their doubts and not only for answers; all 28 answers were right, and the doubts still showed a slip, a missing definition and two contradictions (`readers/*/DOUBTS.md`).
New ideas: PROPOSED (1) let every descriptor hold its formulas in a form that a program can evaluate, so that page, descriptor and evaluator check each other (`checks/check.py`; editions); (2) before each freeze, ask of every "encloses" or "at most" on a page whether the exact set has as short a formula (pages, Lean); (3) bind each file that a page uses by digest and refuse line numbers on a page by script (pages); (4) put starts for `entry`, white space and live sites into the next test set (tests).
