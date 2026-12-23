# Review of the seven operations in today's evaluator

| Patch | Verdict |
|---|---|
| `1-bitwise` | **PASS WITH NITS** (N1, N3) |
| `1-pins` | **PASS** |
| `2-mul-and-divmod` | **PASS WITH NITS** (N1, N2, N3) |
| `2-pins` | **PASS** |

I found no wrong value, price, name, order or record. All four patches apply cleanly to today's main (`93fdc265`), and every pin holds there: nothing under `reference/ocaml` has changed since their base.

**Still open**
- **Owner:** the price of `and`, `or`, `xor`. It is built as R+1.
- **Owner:** the order quotient, remainder, tuple. I recommend keeping it (part 4).
- **Owner:** is it acceptable that the gate's open item grows by 561 rows (part 6)?
- **PC:** the two Windows image digests in `run.py` are still old.

Statements are INFERENCE from my own runs unless marked. "Evaluator" means today's main with all four patches.

## The nits

| | What | Smallest start | Correction |
|---|---|---|---|
| N1 | The limit of 8,000,000 digits doesn't bound time. A paid `shl` takes time that grows with the square of the width: 3.2 s at 100,000 digits, 12.6 s at 200,000. Just below the limit that makes about 5 to 6 hours (extrapolated, NOT RUN) | `1 shl 7999999`, a document of 680 bytes; cut off after 40 s | `patches/3-text.patch` says so in PROGRAM-INPUT.md. A lower limit or a faster conversion to decimal is a choice, PROPOSED |
| N2 | The 580 starts don't notice a product whose carry loses its high digits. The evaluator itself is right there | (2^65−1)·(2^65−1), `mul-6` in `wide/` | add the 99 starts of `wide/`; digests are in `wide/expected.tsv` |
| N3 | The author's report says 72 planted faults "are noticed by the starts". One of them, "screen: operations not checked", is noticed by 0 of the delivered starts, only by a set that isn't in the folder (SOURCE: `results/faults.txt`) | any start with an analysis as a live operand of a new operation | add such a start to the suite |

One more small thing: the message at exit 4 prints the whole width. For a shift amount of 20,000 digits that is a number of about 6,000 decimal digits.

## 1. Reading

I read every changed line of `program.ml` in both patches. What I expected is in `EXPECTATIONS.md`, committed before my first run.

- **Paid before done.** Headers, work check, work hold, size pass, construction check, full hold, Stage, Commit. No digit is read before work is held.
- **What a stop leaves.** Nothing is paid and no number is taken before Commit. A refusal for construction releases [w,0]; a stop at hold releases [w,c].
- **The author's questions.** Only a division with y > 0 hands on `parts`. The standing zero goes into the private tables, so a failed Stage drops it. `r` is min(a,b) for `and`, max(a,b) for `or` and `xor`.
- **Letting go.** The two parts have keys −(2n+k) for payment n, so no two can meet. The dividend in ⟨0, x⟩ is held by its slot.

## 2. Older profiles: no byte changes

| Compared with main (exit, stdout, stderr) | Runs | Different |
|---|---:|---:|
| the 13 suites, the 132 starts of the Lean text, and their copies with the seven names for definitions, choices and sites | 2,754 | 0 |
| the same with the two probe images | 2,754 | 0 |
| the same with patch 1 alone | 2,754 | 0 |
| random programs under a3a and a3b, with the seven names also as parameters and pool labels | 6,000 | 0 |

## 3. The new operations

| Compared | Records | Different |
|---|---:|---:|
| 28 starts by hand, whole records, both observers | 56 | 0 |
| dot/0429, by an outside author from the page alone, at R+1 | 4,000 | 0 |
| random programs against my own small model: prices, names, values and endings | 12,000 | 0 |
| wide operands, up to 300 digits, against Python's integers | 99 | 0 |

- The hand records and dot/0429 agree also on the probe image and on a build with OCaml 5.5.2.
- Of dot/0429's 4,000, 28 are documents that both sides refuse. Its records at the draft's price differ in 1,644, as they must.
- I had read the patches before I wrote the hand records, so dot/0429 is the blind evidence, not mine.
- 923 of the 12,000 random programs end before entry, for a selection that has no price; the model isn't asked there.

## 4. Names of a division, and the unseen faults

**The order isn't the only sensible one, but it is the best one.** Reasons for quotient, remainder, tuple:
- The priced schedule forms them so: digits of the quotient, then the remainder, then the pair (dot/0430, DIVISION-PRICE.md, steps ii to iv).
- Every other tuple has a higher number than the parts formed for it. Tuple first would be the only name that points forward.

**The best argument for another order** is the tuple first. The tuple is the result of the event, and E3-c lets each paid formation take one number. With the tuple first, an event's result always takes the next number, whatever the operation. The price is a slot that names a value with a higher number.

**The unseen fault matters, but only for memory.** No value, price or name can depend on it, since nothing asks for a dead value. A long run would keep every quotient and remainder.

**What shows it:** the greatest memory of a long loop. I planted nothing here; a loop that keeps its quotients on purpose serves as control.

| Loop of divisions, 6,000 digits | 300 divisions | 1,200 | 3,000 |
|---|---:|---:|---:|
| parts let go of | 15 MB | 15 MB | 16 MB |
| quotients kept on purpose | 15 MB | 37 MB | 82 MB |

So the patch does let go of them. PROPOSED: let the probe build report each value that is forgotten. Then a plain record comparison would see the fault.

**Broken output.** I cut the output at 730 chosen bytes in runs with paid divisions. 669 runs ended with exit 3 and a true prefix; the other 61 had room and ended with exit 0. No run ended with an internal fault.

## 5. The limit of the build

- **It comes last.** Only `mul` and `shl` can reach it. Refusals and stops before quote or at hold come first; the stop after commit isn't reached. I checked all seven with the limit lowered to 40 digits, 54 runs (`results/low.txt`), and `shl` also at the real limit.
- **Memory** before it is small: 11 MB at 8,000,001 digits, 189 MB just below when I cut the run off.
- **Time** isn't bounded by it: see N1. Products and divisions are slow much earlier. 10,000 by 10,000 digits take 18.5 s, and 20,000 by 20,000 didn't end in 40 s. At the real limit a product is NOT RUN.
- Old rows are slow too: `add` at 200,000 digits takes 35.6 s. But there the document must be as long as the number; for `shl` 680 bytes are enough.

## 6. Pins and source gate

- **Only data changes.** No file of the gate, and no rule in it, is touched. 1,529 read sites and 44 guard sites move and none is added. Run again, `move_pins.py` gives the same four files for each patch.
- **In `run.py`** the digests and sizes change, and the number of probe regions goes from 285 to 287. No old digest is left in the repository.
- **The gate with OCaml 5.5.2:** exit 0 against today's main. A planted guard that nobody reads gives exit 1.
- **The 561 rows** (14,324 to 14,885) are places in new or changed code where a decision isn't reported to the probe:

| Kind | Rows |
|---|---:|
| pattern arms, tests and selectors | 279 |
| comparisons in helper calls | 100 |
| primitive comparisons | 72 |
| conditions | 46 |
| operands of `&&` and `\|\|` | 42 |
| calls that reach a reporter | 22 |

Most stand in `run_arithmetic` (60), `finish_binary` (59), `Bits` (126) and `Widths` (90); the full list is in `results/gate-rows.txt`. They are no faults. They mean that the probe stream can't yet show why the new code took a branch.

**The written-order scan** with OCaml 5.5.2 gives 41 new rows in both profiles and loses none, as the author says. All are of the class "raise only": two operands that could each raise an internal error. The rule of STAGE2.md still asks for a review of each.

## 7. Ten planted faults

| Fault | The 580 starts, of 1,160 runs | My other checks |
|---|---:|---|
| `mul`: the carry keeps 6 digits | **0** | `wide/`: 21 of 99 |
| exact width missing where S has one number | 80 | hand 2 |
| a subtract sweep shown also when q = 0 | 8 | |
| a < b: the tuple takes the first number | 10 | hand 2, random 45 |
| certificate with the wrong width | 120 | hand 2 |
| limit met before the refusal for construction | 2 | |
| S from 6 instead of 5 | 12 | hand 2 |
| operands of the deficit exchanged | 12 | hand 2 |
| divisor of one digit: `requested` keeps null | 6 | |
| a4-pair without rows for analysis and rules | 4 | random 1,486 of 1,500 |

The 580 starts notice nine of ten. Without a fault all checks are silent.

## My lines that need another reader

- `patches/3-text.patch`: one sentence in PROGRAM-INPUT.md. It moves no pin.
- `checks/cross.py`, function `row`: my prices. `checks/wide.py` uses them too, and `wide/expected.tsv` holds the evaluator's own digests.
- `hand/hand.py`: the typed numbers.

## NOT RUN

- The Windows toolchain, `run.py build` and `run.py run`, and `compiler/check_pins.py`.
- The gate's own self-test, to its end. I stopped it after about 7 minutes without a verdict. The planted guard in part 6 is my evidence that the gate can fail.
- A failure of storage while a division has its three bodies. Only broken output was tried.
- Compiled programs, Lean, the playground.

Lessons: a random check that dies can look like one that found nothing. Make a script add up its verdicts and refuse a wrong total (`checks/faults.py`).
New ideas: (1) report each forgotten value in the probe stream, which makes the unseen faults visible (evaluator); (2) one long loop with a memory reading beside the suites, with a loop that keeps its values as control (evaluator, compiled programs); (3) take operands of all ones, more than 64 digits wide, into every set for products, also for the compiled ones (test sets).
