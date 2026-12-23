# Compiled programs on Linux, and planted faults of the C side

**One real difference between image and evaluator.** A program of a4-pair with one ground of its own (an undeclared choice, a case number out of range) must give the pre-entry report. The evaluator gives it. The image says `m1 child: Admission shape`, exit 2, and writes nothing. Two starts: `differences.jsonl`.
- **Cause:** `report_only` in `machine/calls.py` (line 1404) writes the edition as the fixed text `"3"`, and the runtime of a4-pair takes 4 only. The same line is in the repository's file (line 1401; read only, the bytes of the two files differ elsewhere).
- **Tried:** with `a2_subject.edition_name(profile)[1:]` in its place both starts agree with the evaluator, in both modes and for both observers. The same two programs under a3b-pair are right today. I changed the scratch copy only.
- **Today's gate** withholds such programs ("Match only"), so no gated run would show it. No start of the pool has such a program.

## Files
| File | What |
|---|---|
| `compiled.py` | `python3 compiled.py STARTS.jsonl OUT.json` |
| `cfaults.py`, `mutants.json` | `python3 cfaults.py STARTS.jsonl OUT.json [--only TEXT ..] [--mode development] [--check-memory]` |
| `compiled-pool.json`, `pool-kills.json` | both on the pool (`pool.jsonl`: 87 kept, 580, 99 and 2,000 of dot/0429) |
| `extra.jsonl`, `compiled-extra.json`, `extra-kills.json` | 26 starts for the faults that the pool misses |
| `differences.jsonl`, `compiled-differences.json` | the two starts above |
| `common.py`, `run.c`, `gate_worker.py`, `shim/`, `mkmutants.py` | parts of the two programs. `work/` is a cache (1 GB) and can go |

`LOOM_TREE` and `LOOM_EVALUATOR` name another tree or evaluator. The faults are edits of the text of this tree, so `cfaults.py` stops at a fault whose text isn't there exactly once.

## Documents of the pool (2,766; 4 runs each: two observers, two build modes)
| Class | Documents |
|---|---:|
| runs | 2,750 |
| reports | 0 |
| refused, also by the evaluator | 14 |
| not-compiled | 0 |
| incomplete | 2 |

- **Refused:** 14 wrong documents of dot/0429 (`control-*-malformed`, `control-*-old-profile`), all with `Subject primitive`.
- **Incomplete:** `S7/limit-shl-8e6` and `S7/limit-shl-2e24`. The image meets `record bytes` (exit 3), the evaluator its 8,000,000 digits (exit 4).

| Runs | match | FAILED: withheld | FAILED: incomplete | refused, no match |
|---|---:|---:|---:|---:|
| without a gate | 11,000 | – | 8 | 56 |
| gate today | 0 | 11,008 | – | 56 |
| gate as it is, if the table had the start | 10,312 | 688 | 8 | 56 |
| the same with `optional-three-forms.patch` | 11,000 | 0 | 8 | 56 |

**The table of stored starts E4-A4 is missing, so today the gate withholds everything.** The two last rows ask `p2_gate.release` with a row made from the start itself. As it is, it withholds 172 documents: 155 for a scheduled stop, 17 for a shared operand. A document can be withheld for more than the reason that is told first.

## The 207 faults: how many are noticed
A fault is noticed if exit or stdout of one start changes, for one of the observers, in production mode.

| Group | Faults | 87 kept | 580 | 99 | 0429 | whole pool |
|---|---:|---:|---:|---:|---:|---:|
| price | 36 | 34 | 34 | 21 | 28 | 34 |
| possible widths | 22 | 15 | 20 | 0 | 11 | 21 |
| stops | 16 | 9 | 12 | 1 | 7 | 12 |
| digit ranges | 17 | 15 | 17 | 13 | 16 | 17 |
| arithmetic | 37 | 17 | 22 | 23 | 10 | 28 |
| names | 10 | 10 | 9 | 4 | 8 | 10 |
| wrong kinds | 8 | 4 | 5 | 0 | 5 | 5 |
| planned stops | 11 | 9 | 9 | 0 | 9 | 9 |
| observer sample | 7 | 5 | 5 | 3 | 5 | 5 |
| records | 14 | 14 | 14 | 9 | 12 | 14 |
| emitted text | 17 | 10 | 12 | 4 | 5 | 12 |
| the kept test's twelve | 12 | 12 | 9 | 4 | 5 | 12 |
| **all** | **207** | **154** | **168** | **82** | **121** | **179** |

All 207 build. No run timed out or ended by a signal. The checker of addresses and leaks found nothing in any of them, on 875 starts of the pool (up to three for each program, ordinary observer) and on the extra starts; it found an overrun and a leak in a toy program. The kept and the extra starts, run in development mode, notice the same faults.

Noticed by one start of the pool only: `widths-funded-by-one`, `widths-spent-forgotten`, `shr-by-64`, `kept-06`, `kept-07`.

## The 28 faults that the pool misses
Each is noticed by a start of `extra.jsonl`, tried. So no proof that a fault can't be seen was needed. The starts are small by construction, and I didn't prove that none is smaller. The operands of `rest-over-32-digits` and `guess-over-32-digits` are the smallest of a random search.

| Fault | What | Start |
|---|---|---|
| `price-wrong-kind-sum-plus-1` | A sum or difference of a wrong kind costs one step more. | `CF/sum-of-a-pair` |
| `kind-sum-contributions` | The two header prices of a sum of a wrong kind stand exchanged. | `CF/sum-of-a-pair` |
| `price-length-plus-1` | A length costs one step more. | `CF/length-of-empty` |
| `kind-length-of-other` | A length of a wrong kind costs one step more. | `CF/length-of-a-number` |
| `widths-sub-equal` | A difference of equal widths may keep the width. | `CF/difference-unpaid` |
| `stop-construction-spent-forgotten` | The construction check after a size pass forgets what is spent. | `CF/second-or-unpaid` |
| `stop-certified-borrow` | The width of what is left of an allowance loses the borrow between 32-digit words. | `CF/amount-against-2-32` |
| `stop-one-more-than-nine` | What is left of C and one more loses the carry over a last digit 9. | `CF/nine-units` |
| `stop-tuple-order` | A tuple or a case names construction first if both are short. | `CF/empty-tuple-unpaid` |
| `shr-far-amount-cut` | The amount of a right shift is cut to 64 digits if it is longer. | `CF/amount-of-65-digits` |
| `div-correction-overflow` | The test of a guessed quotient digit forgets that its rest can be over 32 digits. | `CF/rest-over-32-digits` |
| `div-guess-cap` | A guessed quotient digit isn't capped at 2^32-1. | `CF/guess-over-32-digits` |
| `div-one-word-rest` | A division by a one-word number loses the top digit of its running remainder. | `CF/rest-of-32-digits` |
| `add-carry-second-word` | A sum loses the carry out of its second word. | `CF/carry-to-third-word` |
| `sub-borrow-through-zero` | A difference loses a borrow that passes through a word where both are equal. | `CF/borrow-through-zero` |
| `get-index-width` | A get whose index is as wide as the arity finds no slot. | `CF/sole-slot` |
| `kind-tuple-width-arity` | A formed tuple adds its number of slots to a price instead of 1. | `CF/pair-in-a-tuple` |
| `hook-visit-or-later` | A planned stop acts at an earlier visit of its site too. | `CF/stop-at-visit-2` |
| `hook-definition-ignored` | A planned stop acts at a site of the same name in another definition too. | `CF/stop-in-g` |
| `sample-every-visit` | The sample is taken at every visit of the selected site, so the last one counts. | `CF/sample-of-visit-1` |
| `sample-any-definition` | The sample is taken at a site of the same name in another definition too. | `CF/sample-in-d` |
| `text-second-or-is-xor` | Every `or` of a program but the first is printed as `xor`. | `CF/or-of-or` |
| `text-case-number` | The alternative 1 of a written case is printed as 0. | `CF/some` |
| `text-arms-exchanged` | The first two arms of an analysis have each other's alternative. | `CF/two-arms` |
| `text-arm-name` | The variables of an analysis have the name of its first arm's variable. | `CF/two-arms` |
| `add-carry-first-word` | A sum loses the carry out of its first word. | `CF/carry-to-second-word` |
| `compare-below-64` | A comparison of two numbers of one width over 64 looks at the digits from the 64th on only. | `CF/difference-in-digit-0` |
| `text-screened` | An analysis as an operand of a primitive is let through. | `CF/analysis-as-operand` |

## Limits
- gcc on Linux with the stand-ins of the earlier review for a few Windows calls. NOT RUN: the pinned Windows compiler, the launcher.
- `cfaults.py` links the runtime as a shared library, so that a fault needs one build and not one for each program. `compiled.py` links whole programs, as the kept test does.
- `pool-kills.json` joins two runs: 199 faults, and 8 that I added later.
- `CF/analysis-as-operand` is refused by evaluator and image. It notices `text-screened`, whose image goes on.
