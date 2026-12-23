# Independent check of the seven: model, reference evaluator, Lean program (2026-12-23T20:27:14Z)

**Result: no difference between the three in 73,119 starts.** Author evidence of one checker; no acceptance is claimed.

- **Model:** `model.py`, from EDITION, DIVISION-PRICE and MEMBERS (E4) and E3's EDITION. It writes the whole record, not only the asked fields.
- **Evaluator:** its whole output (digit ranges, fragments, pending frames, analyses, projection) equals the model's **byte for byte**, both observers.
- **Lean:** each complete answer equals the model's short form: events, rows, prices, names, values, balances, end, least/greatest of S and D, projection reads, sample.

| Set | Starts | Evaluator records equal | Lean answers equal | Starts with a difference |
|---|---:|---:|---:|---:|
| `drawn.jsonl`: 2,000 distinct programs, seed 20261223 | 31,719 | 63,438 of 63,438 | 31,719 | 0 |
| `paid.jsonl`: all x,y in 0..70, seven operations, paid | 497 (35,287 pairs) | 994 of 994 | 497 | 0 |
| `refused.jsonl`: the same pairs, one work short, C 0..13 | 35,287 | 70,574 of 70,574 | 35,287 | 0 |
| `shl.jsonl`: each shl pair at a small W (367 certified) | 5,041 | 10,082 of 10,082 | 5,041 | 0 |
| `smoke.jsonl`: 575 of the 580 starts of the cloud delivery | 575 | 1,150 of 1,150 | 575 | 0 |

**No agreement by refusal.** In every set the evaluator had exit 0 throughout, and every start reached the top entry or stopped at it.
**Ends in drawn.jsonl:** return 4,586. Cut 21,133: WorkCheck 12,173, ConstructionCheck 4,471, PairCheck for work 2,515 and for construction 1,974.
Interruption 6,000: 2,000 each of before-quote, hold, commit. Of these divmod 3,355 and mul 1,141.

| Row | Paid | Cut, work: sufficient / undetermined / short | Cut, construction |
|---|---:|---|---:|
| mul.natural | 7,436 | 367 / 326 / 407 | 656 |
| divmod.funded | 14,446 | 377 / 675 / 468 | 886 |
| divmod.short | 5,073 | 755 (paired) | 452 |
| divmod.zero | 8,787 | 1,531 (paired) | 968 |
| shl.natural | 2,729 | 94 / 188 / 171, certified 35 / 49 / 155 | 272 |
| shr.natural | 7,051 | 426 / 103 / 374 | 561 |
| and.natural | 6,591 | 381 / 102 / 304 | 490 |
| or.natural | 3,567 | 336 / 0 / 264 (S has one member) | 336 |
| xor.natural | 9,646 | 519 / 72 / 456 | 674 |
| wrong kinds mul, divmod, shl, shr, and, or, xor | 2,034; 4,691; 811; 1,060; 1,087; 984; 1,156 | 407; 691; 156; 163; 176; 154; 166 | – |

**What the programs hold** (`coverage.txt`, ample runs): let in 869, calls 596, analyses 717, a self call (gcd) 135, a visit above 1 in 836, the far row of shr 232 sites, a number of 100+ digits at 354 sites, both operands one value 929 sites. gen.py: 4,243 of 8,804 events of the seven have a computed operand; division by a computed zero 588, by the pool's zero 447; 1,322 divisions in a called definition. An "edge" allowance ends exactly at an event of the seven.
## Differences and their causes
None in the evaluator or in Lean. Two were mine, both corrected before the counted runs:
1. **My model left out `header_size`** in the Quote of the far row of shr. The page is clear: "Its Quote has the member `header_size`" (E4-b). Evaluator and MEMBERS agree. The byte comparison found it (15 starts of the smoke set).
2. **My generator named parameters like sites** (gcd). Both programs refuse that document. E3-a says only "Preserve PI's name restrictions", so the rule is in PROGRAM-INPUT.md.
## Sentences of the page
- No sentence of E4 left two readings on what was compared. Not ambiguous but easy to miss: the member `header_size` above.
- E3-a "ordered declaration pairs" reads like a list; `declarations` in a start is an object. This is older text, not E4.
- Extra check: for the 309 pairs of sized row and widths 1..6 (add and sub included), S of the page is exactly the set of constructions that occur; for divmod.funded with b ≥ 2 it encloses them, as the page says. And c ≤ R.
## Planted faults (model switch, slice 5/24, 1,322 starts; without a fault 0 differ)
| Fault | Starts reported | By the evaluator / by Lean |
|---|---:|---|
| `price`: γ of divmod.funded + 1 | 351 | yes / yes |
| `names`: remainder numbered before quotient | 381 | yes / yes |
| `value`: `or` wrong by one digit when x and y share only digit 1 | 4 | yes / yes |
| `bound`: greatest of S for `xor`, a = b, is m | 11 | yes / yes |
| `range`: size pass of `and` from the longer operand | 143 | yes / Lean doesn't show digits, so no |
## NOT RUN
- Definitions with rules, unmatched calls (so end **failed** never occurs), reports before entry, starts with several grounds, the B14 screen, other profiles.
- The five `limit-` starts of the cloud delivery (results of millions of digits). On two that commit such a shift, 1 shl 2^24 and 1 shl 8·10^6, e3run gave no answer within 20 s; cause not looked for. On those two **no agreement is claimed**.
- Lean shows neither digit ranges nor the gap in a point-interval, nor the pending frames and structure lines: for those only the evaluator was compared.
- The page's OWNER UNDECIDED choices were taken as written (R+1; quotient, remainder, tuple), not judged. No storage failure was tried.
- Independence: I read Main.lean and compare.py for the shape of Lean's answer, part of Decode.lean, and driver.ml's argument lines; no one's model, Price.lean or Width.lean.
## Rerun, in this folder
`python3 gen.py 2000 20261223 drawn.jsonl; ./all.sh drawn.jsonl 12 out` (4 min) · `python3 exhaustive.py; ./all.sh refused.jsonl 6 outr; ./all.sh paid.jsonl 2 outp; ./all.sh shl.jsonl 2 outs` ·
`python3 run.py smoke.jsonl | python3 show.py` · `python3 run.py drawn.jsonl --slice 5/24 --fault price | python3 show.py` · `python3 coverage.py`
SHA-256, first 16 digits: evaluator 2bd46c25d31fd26e; e3run b02eaa80205b4aed; drawn.jsonl d942a73bc16f2081; refused.jsonl 4b913390c8d6e88c; paid.jsonl 21672305415ed530; shl.jsonl d3b63435257923f6; model.py 7c5bb7d7726370ba; gen.py 6dc6a2c58d9313e4; run.py 0faa7c3d023c6a55; DIVISION-PRICE.md 8baa91da3218e97e; EDITION.md 7917386d361bfbab; MEMBERS.md 509252cbce4119db; 
