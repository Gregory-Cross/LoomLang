# One check of drivers

**Verdict on the series' repair (called OLD below): right in the driver, not complete in the definition.** Nothing it refuses is right, and its driver part is the better one of the two.
In `checked_sites` it doesn't use what a helper answered: it takes a text that hands over or calls after a refused payment. 0549 sees that. Neither saw the same fault in a jump back, in a call's own answer, or a yes after any refusal.
**Kept:** OLD's check. Its `waits` is replaced by one rule for every helper that says yes or no: the path splits at the answer. After a no the function only cleans up, and a definition says no.
**0549:** its findings are right. Its check is not taken over: it refuses two right texts and misses a wrong one that OLD sees.

## Properties (SOURCE: run, see the matrix)
| Property | OLD | 0549 | now |
|---|---|---|---|
| carry on every path, once, before all else | yes | yes, but refuses one carry on each of two ways | as OLD |
| silent refusal ends, right answer on every way, no loop | yes | yes | yes |
| answer of a1_lost kept | yes | yes | yes |
| driver's end behind je and jne (D6) | yes | yes | yes |
| yes after a paid tail or release without transfer | yes, also for a jump back | only for a hand over | both |
| refused tail or release, then transfer (M1, M3) | **no** | hand over only | both |
| ordinary call after a refused payment | **no** | yes | yes |
| paid call not made on one way, or another step in between | **no** | yes | yes |
| no of any other helper or of the call itself is followed | **no** | **no** | yes |
| definition says no after a no | **no** | after a refused hand over only | yes |
| paid jump that goes to the cleanup without a refusal | yes | **no** | yes |
| line printed after a payment (planted fault, allowed) | taken | **refused** | taken |

## Matrix (SOURCE, GCC 13 for Windows, -O0)
- 0549's 22 bodies (16 and 6): its verdicts come out again. OLD differs in five, all wrongly taken: M1, M3, false-edge-call, false-edge-call-only, premature-success. Now 22 of 22.
- `a1_frames.py`, the 132 cases of OLD: OLD and 0549 differ in three, and OLD is right in each (line after the payment, paid jump to the cleanup, a carry on each of two ways). Now 132 of 132.
- `a1_hand.py`, `a1_jumps.py`: 28 and 15 wrong texts, 16 right ones: all three agree. Of the 41 twins that change the program's text, 0549 refuses two more (`SAW`: a line printed after a refused hand over, allowed in such an image). The 17 twins taken by the check are faults of data.
- Why the contract decides so: `a1_tail` and `a1_step` say no after a stop is recorded or a fault is set (`a1_runtime.c`, `event_step`), and `a1_hand` does not look at either. So events could follow the stop (INFERENCE, no such image was run). `a1_release` false means a fault.
- 12,000 drawn changes of right functions (seed 5): the kept check refuses all that OLD refuses. One text was refused by 0549 only: a call of `fill` after a refusal. It writes only the stack. 1,335 were refused only now.
- One branch turned round, in 400 functions: seen now after open, step, enter, bind, return, receive, move, tail, hand, jump, and after each call. Not seen: the numbers of select and match, project, and the test of `r->fault` in the cleanup.

## Right functions
All starts of `development/*.json`, the sets of E3 and E4, 600 programs of 0549's generator, both build modes, -O0: 12,838 functions, 9,361 distinct (1,286 drivers, 3,808 that hand over, 820 that jump, 5,008 that call). 9,355 taken by all three.
Six refused by all three, also before: the entry function of `all-funded`, `all-or-hold`, `all-and-before-quote`. Their frames are over 4,000 bytes, and `a1_bundle.py:222` refuses such an image anyway.
At -O1 and -O2, which no build uses, some right functions are refused that were taken: at -O1 188 of 426, mostly the entry function, whose last release GCC tests in another way. The page allows it.

## Tests
`a1_frames.py`: 13 cases more. `a1_hand.py`: 3 wrong texts, `a1_jumps.py`: 5. The kept cases' cleanup now says no at its end, as every real one does. Three expected messages changed, one message has a new name.
28 conditions of the check taken out one at a time (`plants.py`, `plants.txt`): each is seen by at least one kept case.
Kept tests on Linux after the last change: a1_frames, a1_hand (101 starts, 404 runs, 24 twins), a1_jumps (309, 1,236, 42), a1_rules (451, 1,804, 69), a1_deep, a1_form: all exit 0, nothing failed.

## Open
- Addresses and arguments (what is carried, which variable is read). Not closed.
- A yes before the first step, or a no after the last one. 0549's rules close only the part between a payment and its call.
- New, named, seen by neither: the numbers of `a1_select` and `a1_match` (a turned test, or an arm for another number).
- An instruction that writes eax or r8 without naming it last (`cltq`, `mul`, `xchg`) is not seen. Neither saw it.

**NOT RUN:** GCC 16.2 and dumpbin, images of the new wrong texts, `a1_checker.py`, and `a1_sized.py` and `strict_labels.py`, which need Windows (both end with the same error on OLD).
Every `if(!helper)` must now have GCC's usual test at -O0. The check asked that already of receive, tail and the driver's calls, so 16.2 should pass (INFERENCE). Run the right texts of `a1_hand.py` and `a1_jumps.py` once with it.
No file of the tree holds a digest of `check_image.py` or of the three tests, so nothing was resealed.
