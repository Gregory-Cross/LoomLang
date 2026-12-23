# Parts 2, 5 and 6 · The page, the trial, the three limits together

Numbers are from tools/results.txt. SOURCE = read or measured here, INFERENCE = my conclusion, PROPOSED = my wish.

## 2. The contributor's page (dot/0459 PAGE.md)

**Does it follow the design?** SOURCE: yes, in what it covers. All 13 of my hand programs, frozen before I opened the branch, give the same numbers under it.

**One thing it changes.** DESIGN §15.13 takes the peak over the requests "at such an event". The page counts paid events only. The two differ at a planned stop after the hold: the request passed the check and isn't paid. See part 6; the design's words are the better ones.

**What it decides without the owner**
1. The size of an open call (the written path). It is the design's proposal and is open there.
2. In a definition by rules the arguments stay to the return, also after a match. E3-c already says so; DESIGN alone doesn't.
3. An analysis with no arm for the choice found and no else returns none. E3 refuses such a program before entry. This is the reason why 200 of its 2,000 programs never entered the real evaluator.
4. "no-rule" is an end of its own without a payload. E3 has a failure that carries the call's arguments and passes through the open calls.
5. At a stop only the live shortfall is shown, and only when the live check was reached.
6. L may be absent (null). The design makes W and C required and says nothing of L.

**What it leaves out:** wrong kinds (E3 prices them), planned stops, names of values, unique contents in the pool, and that E3 refuses an analysis as the operand of a primitive.

**Can two people apply it in the same way?** In the numbers yes, in the events not quite. A separate reader wrote an evaluator from the page alone. Against it, both models of 0459, the model of 0344 and my own evaluator:

| Set | Programs | Runs | Result |
|---|---:|---:|---|
| drawn | 1,000 | 4,000 | all five the same in outcome, value, peak, price, every event |
| drawn, calls by rules on formed arguments | 300 | 1,200 | the same |
| the real evaluator (trial patch) on both sets | 1,300 | 5,200 | the same peak, end and every request |
| wrong kinds, my evaluator against the real one | 600 | 2,400 | the same |

Each program ran with ample grants, with L at its peak, one below, and with drawn short grants. The model of 0344 was compared at ample grants only.
The one difference: the reader first numbered a visit when a site is *reached*, and E3 numbers it when its operands are there. That changed 14 runs of 5,200. The page has to say it. Four more sentences can be read in two ways: "C cells plus outgoing references" (is a slot counted twice?), the operands of a read (an empty list or none), "2*m if a=b" (widths, not values), and "null requires empty tuple" (by contents).

**The contributor's 2,000 programs are 18 program shapes** with drawn numbers. I planted 12 faults in my evaluator, one at a time. Their set shows 8 of them, mine all 12. Theirs misses: an else left out of the frame, a binder kept to the return, L checked before C, L checked before W.

## 5. The trial in the real evaluator (dot/0464)

**Off, it changes nothing.** SOURCE: unpatched and patched image give the same bytes, messages and exit codes on all 13 suites of `reference/ocaml/run.py` (936 runs), on the 200 starts of edition 3 and on 250 drawn programs, both observers. That closes the contributor's "old suites NOT RUN". With a planted fault (switch always on) the comparison fails in 10 groups. The probe image and the source gate: NOT RUN.

**On, the count is right** on all 7,600 runs above.

**Time.** At every priced event it adds up all blocks. Median of 7 runs: 1.00 to 1.04 times the time with few blocks, 1.09 with 901 blocks alive, 1.18 with 1,801. The cost grows with events times blocks. A running sum changed at birth and death, as in tools/alive.py, removes that. The contributor's own five timings are single runs with ratios from 0.82 to 1.24 and say nothing.

**Faults to repair before it is more than a trial**
1. **It can hang.** The frame size is worked out by walking the body as a tree, and E3 lets the two operands of a primitive be one site. A chain of k sums over a shared operand takes 2^k steps: with W=1, k=24 takes 1.6 s on and 0.00 s off. k=40 would take a day (INFERENCE). Keep the result for each site.
2. **A live stop's record doesn't say why.** It shows deficits `[0,0]`, no limit, no live size and no request. For a call by rules the line after it gives the phase `WorkCheck`, though work was enough.
3. **The peak at a planned hold stop** is too small to repeat the run (part 6). Ten lines repair it (tools/hold-peak.patch, tried).

**Cases that were missing.** The 200 programs that didn't enter lacked the arm "less" of a comparison. Nothing is wrong in them but the coverage. Missing altogether from the panel and now run: failures, a rule that fits only at the second or third head, recursion that isn't last, last calls to another definition, else taken, a formed value held by a binder through a self tail call, get outside, wrong kinds, compare as a value, all combinations of short limits. Still NOT RUN: host failures of storage, the probe image, values over some thousand digits.

## 6. Three limits at one event

**Order.** SOURCE: work, then construction, then live, for all eight kinds of row, in all combinations of short grants. The first one short is the reason, nothing is paid. INFERENCE: it has to be last. The request of a sum is its exact size, and that is known only after the size pass, which work must cover first.

**What a record shows.** Today nothing (above). PROPOSED: at every stop `alive` (blocks plus open calls); at a live stop also `asked`, `limit` and `short`. The record of a run holds the grant L and the peak. When work or construction is short, no live shortfall is worked out.

**Repeating a run with exactly its peak.** SOURCE: 83 of 83 returns and failures give the same record with exactly their W, C and peak; one cell less stops 1,900 of 1,900 drawn runs at a live check. Planned stops at one formation:

| Planned stop | peak reported | again with L = that peak |
|---|---:|---|
| before the quote | 4 | same record |
| after the hold | 4 | **a live stop instead** |
| after the hold, repaired | 7 | same record |
| after the commit | 7 | same record |

PROPOSED: the peak is the largest live size plus request *that passed the check*, paid or not.

**Is the peak independent of the grants?** INFERENCE, proof: what comes next depends on the program, the start and the events so far, never on a balance or on L. So two runs of one start make the same events until one of them is refused, with the same blocks, calls and requests. Let P be the peak of a run that ended in a return or a failure. Any W and C that cover its price and any L ≥ P let the same events pass, so end and peak are the same. With L < P the first request over L is refused. Hence:
- **Return and failure:** the peak belongs to the program and its start alone.
- **Cut:** the peak is that of the events so far. It depends on the grants, and only grows when a grant grows.
- **Planned stop:** independent of the grants too, once they reach the stop, with the repaired definition.
