# Review of DOT-0373: programs with a real multiplication

**Verdict: PASS WITH NITS.** The prices, savings and answers claimed for the author's inputs are right.
Two sentences on where the change loses are too wide, and one loss is not reported: a whole checker can become dearer.
Smallest examples: prime `mul(1, 1024)`, W 106 before and 124 after; the matrix checker on 5x5 identity matrices, W 144591 before and 144791 after.

Everything on the new side needs an evaluator that is not the base's. The delivery says so.

## What one can rely on
- SOURCE. The new programs give the old answers on valid input of all six program families, for much less work where numbers are not tiny.
- SOURCE. Malformed input gives equal answers at the public entries, in every pair I tried. The guards do this, not the helpers.
- Not on: a saving on every input, equal behaviour under a tight grant, or the helpers alone outside natural arguments (positive divisor, reduced residues).

## How the comparison was made
- Old programs ran on the base evaluator (`a3b-pair`), new ones on the draft (`a4-pair`). W, C and steps are summed from the event records.
- The branch holds only Pell's old program. I rebuilt the other old helpers: prime `mul`/`mmul` from the DOT-0382 branch, `nmul` and `ladder` from Pell's, the polynomial `nmul` and the remainder from their site counts.
- `rebuild_check.py`: 150 helper runs equal the author's archived old and new prices, 0 different. Five whole samples (Pell 2, poly, snf, prime) equal them in W, C and steps. With the wrong `nmul` planted the check reports differences.
- So "old" is a rebuilt program for every family but Pell. INFERENCE: it is the original, since the prices agree in all three measures.

## Build
- SOURCE. The base refuses the new programs: exit 2, `unknown B8 primitive` (`a4-pair`) or `unknown E3 primitive` (`a3b-pair`).
- `build_draft.sh` builds the draft from source: the base's sources with `program.ml` from the delivered archive. All 18 staged files equal the author's bindings.
- My binary has another SHA-256 than the author's (`7ee7d22c...` against `8c273672...`). Cause not looked for. Its records of NEW-START.json equal the archived ones byte for byte.
- The base's 592 old program purchases (`*program-starts.json`, both observers) give equal output, message and exit code on both evaluators (406 exit 0, 186 exit 2).

## Own comparisons (`ten.py`, all inputs made here)
| Case | old W / C / steps | new W / C / steps | W saved |
|---|---|---|---|
| 1 Pell d=277 | 246640 / 27749 / 17187 | 55042 / 4119 / 3309 | 77.7% |
| 2 negative Pell d=421 | 263569 / 26681 / 25384 | 88625 / 8165 / 5664 | 66.4% |
| 3 matrices 3x3 | 60451 / 4633 / 11648 | 46643 / 3168 / 9142 | 22.8% |
| 4 obstruction 3x2 | 13799 / 1186 / 2022 | 7652 / 594 / 1202 | 44.5% |
| 5 polynomial factors | 21837 / 1981 / 3897 | 15475 / 1383 / 3051 | 29.1% |
| 6 Eisenstein, p=7 | 6348 / 493 / 1098 | 4907 / 371 / 903 | 22.7% |
| 7 irreducible mod 2 | 43702 / 3628 / 9933 | 43170 / 3584 / 9794 | 1.2% |
| 8 prime 7919 | 410843 / 34958 / 38509 | 135786 / 5941 / 5833 | 66.9% |
| 9 library mul, 91 by 76 bits | 92267 / 13753 / 1451 | 16244 / 420 / 49 | 82.4% |
| 10 library solve 2x2 | 214791 / 19937 / 16367 | 63158 / 3688 / 3954 | 70.6% |

All answers equal. Nine more in `outputs/ten.txt`, also equal; among them division of 5 by 10^30, which loses (W 561 to 661).

## Are the claimed numbers true?
- Yes, recounted from the raw rows (`totals.py`, `plants.py`): library 37990869 to 15221889 (59.9%), 7016 of 7016 answers equal; checkers 1644 of 1644 equal, with the five percentages as reported.
- Forecast 28.46% and 28.27%: right. 23 of the 40 starts were replayed, as the report says.
- Native counts 164 of 164, 1652 of 1654, 69 of 69: right as recorded in the archives.
- Frontier, matrices 1x1, grant 10^7: old returns at width 212603 (W 9999997) and stops at 212604; new returns at 285528 (W 9999972) and stops at 285529. The report calls this model only; these four runs confirm it on evaluators.
- The 59.9% is a sum over one panel, ruled by a few large calls (`frac_solve` alone is 22563136 of the old W).

## Where it breaks even or loses
- The author's grid is right for the library's `nmul`: 94 of 1237 dearer, each with a zero factor. The grid holds no other product.
- **Too wide.** Prime `mul` and `mmul` had a shortcut for the factor 1, which the change removes. `mul(1,2^20)`: W 120 to 192. `mmul(1,1,2)`: 100 to 117. These are positive factors.
- **Not reported.** Whole matrix checker, identity n x n: saved 14% at n=1, 10% at 2, 5.5% at 3, 2.2% at 4, then dearer: n=5 144591 to 144791, n=6 228968 to 233023. Zero matrix 4x4: 80996 to 82263. C and steps still fall.
- Library rows that got dearer: 186 of 7016, of them 116 of 303 divisions. This is in SUMMARY.json, not in REPORT.md.
- `ladder` and the remainder: 600 of 1182 dearer each, in C too. Reported for W.

## Edges and exhausted grant (`edges.py`)
- 0, 1, numbers near 2^300 and mixed: answers equal and true for all products, `mmul`, `ladder` and remainder.
- Five cases: at its own price each program returns; one unit less of W or C and it stops on that axis.
- Between the two prices exactly one side returns, in both directions: 13*9 at (118,7) only new; 0*2^20 at (39,2) only old; 5 by 10^30 at (561,22) only old.
- The stops name other sites, and sometimes the other axis. The report does not claim otherwise.

## Malformed input
| Claim | Found |
|---|---|
| Old product returns 0 for (0, wrong kind), new returns none | True for all four products and for `mmul` |
| Other wrong-kind products | Both return none in every case tried |
| Guards keep malformed answers equal | True in 1348 pairs with one place replaced (`onebad.py`) and 1656 random ones (`malformed.py`) |
| Positive divisor is a needed premise | True: divisor 0 made the old one run until the grant was gone; the new one returns `<0,7>` or 7 |
| Reduced residues are a needed premise | True: `mmul(7,1,5)` was 7, is 2 |

- Not said in the delivery: `ladder(none,3,1)` was none and is now a pair of two nones. No public entry reached it.
- The test has teeth only where it is aimed. With the kind guards switched off, `onebad.py` finds library `mul(0, zrow.0(<>))` (old `zrow.0(0)`, new `zrow.0(none)`); the random `malformed.py` found nothing. Count the random pairs as weak evidence.
- The planted run was cut at 200 s after the library, so the plant was not seen to fail in the checkers. A product planted as a sum was seen in all five.
- Both versions of the polynomial and prime checkers answer none, not a refusal label, for some malformed certificates.

## Corrections
`errata.patch` adds ERRATA.md to the delivery with the five points above (checked with `git apply --check`). No program changes.
PROPOSED: keep a first test for factor 1 in `mmul` only if a caller has it already; otherwise the test costs more than it saves.

## Inputs for the tests
Matrix identity 5x5 and zero 4x4 (loss); prime `mul(1,1024)` and `mmul(1,1,2)` (loss); library mul (0, `zrow.0(<>)`) (guard); 0*2^20 at (39,2) and 13*9 at (118,7) (grants); `mmul(7,1,5)` and `ladder(7,0,1)` (premises).

## NOT RUN
The author's scripts; the original old programs of five families (not in the branch); the patches applied one by one; the 13 suites as the author ran them; the frontiers of Pell, obstruction, polynomials and large primes; the two matrix runs P10, P11 that hit the author's output limit; linked-exact on new programs; the five bit operations; the compiler.
EXPECTED.md was written after I had read READ.md, DESIGNER-PAGES.md and BUILD-COMMANDS.md by mistake, so it is no blind forecast. Its point 3 (a loss only at a zero factor) proved too narrow: factor 1 in the prime helpers loses too.

Repeat: `sh build_draft.sh BASE DELIVERY WORK ../shared`, set `S`, then `python3 ten.py`, `edges.py`, `losses.py`, `onebad.py [plant]`, `malformed.py 45 2`, and with the unpacked archives `rebuild_check.py`, `totals.py`, `plants.py`. `totals.py` was cut by a time limit at its last run; `cut_run.py` made that run.

Lessons: random malformed input missed a planted guard fault that one bad value beside a zero found at once; plant the fault before trusting the count.
New ideas: PROPOSED, report for each program change the smallest whole input that gets dearer, beside the total saved.
