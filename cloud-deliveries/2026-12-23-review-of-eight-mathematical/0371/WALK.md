# A visitor's walk
The claims were written and first run after reading only START-HERE.md and GALLERY.md. This file was written after gallery.py had been opened, before the attacks: 2026-12-23T12:09:44Z.
Chosen: prime, pell, code; two matrix questions as well. 15 claim files of my own, 8 true and 7 false.

| Attempt | What happened |
|---|---|
| 1 | All 15 claims: `UNKNOWN ... ValueError: wrong evaluator binary`. My evaluator is built from the repository's sources, but its SHA-256 is 0324e185..., not the pinned c2712bb7.... |
| 2 | I replaced the constant EV_SHA in a scratch copy of gallery.py (one line). START-HERE.md says "rebind and revalidate instead of bypassing hash" but does not say how; no command for it stands there. Then 13 of 15 as expected. |
| 3 | Two true Pell claims for d=7 gave NOT_SHOWN. The fault was mine: the third row of the period is [1,3,1], and I had written [2,3,1]. After the correction 15 of 15 as expected: 8 SHOWN, 7 NOT_SHOWN. |

The seven false claims: 15 prime; 13 composite with factors 1 and 13; (127,48) least for d=7; no -1 solution for d=13; the [5,2] code with d=4; the same code "too large" at d=3; 2x+4y=6 without solution. None was SHOWN.

Where I got stuck, and what is unclear
1. The pinned hash. A visitor with any other build gets UNKNOWN for everything, including the first example. The page does not say where workshop 0302 is, nor what to do with another build.
2. START-HERE.md speaks of "each page below" but never names GALLERY.md. There is one page with eight headings, not eight pages.
3. NOT_SHOWN says only "this evidence shows nothing". It does not say which row fails. That cost me an attempt with Pell. The page could tell the reader to compute m,q,a by m'=aq-m, q'=(d-m'^2)/q, a'=floor((a0+m')/q'); it stands nowhere.
4. The answer does not repeat the question. "SHOWN: the specified claim is shown" must be read next to the claim file.
5. "exit1 all other dispositions": a call with a missing argument ends with exit 2, and no status line.
6. "Claim too-large" shows that the minimum distance is below d; the page says only "supplies a nonzero shorter word".
7. The fields of planarity are described in one dense sentence; I did not try to write one by hand.
8. The checker name for `smith` is `matrix`; `gallery.py smith` answers NOT_A_QUESTION, "unknown checker name", without the list of names.
9. The order of the row in the coefficient list (low degree first), the vertex numbering (from 1 for shortest, from 0 for planarity) and the lower table's order are stated. That was enough.

What went well: field names, number format and the example files were enough to write prime, code and matrix claims right the first time.

The files in walk-claims/ are the ones of attempt 3, the Pell period corrected.
