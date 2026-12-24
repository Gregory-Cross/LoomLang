# Two patches, read by somebody else

**A. No rule may fit: PASS WITH NITS.** It goes in as [A-FINAL.patch](A-FINAL.patch), after the freeze of edition 4.
**B. The guard of the proofs folder: RETURN.** As delivered, the folder's check from nothing fails with it. One line mends that: [guard/guard-final.patch](guard/guard-final.patch).

Written 2026-12-24T12:18:42Z, after everything else here was pushed. SOURCE, read or run here on Linux, unless marked.

## Still open

1. **For the team:** is a failure that both sides show an agreement? My answer is yes (below).
2. **Windows: NOT RUN**, all of it, for A and B.
3. **For the team:** [guard/pins.patch](guard/pins.patch) closes the fifth way and four more that I found open. It is new, 110 lines, and **needs a reader who isn't me**. The guard without it can go in alone, with these ways named in its text.
4. No frozen row can end in a failure yet: `a1_emit.py`, `completed`, refuses it.

## 6. Two comparers, one answer

**PROPOSED: a whole failure is an agreement.** DESIGN.md 8.10 asks for "the same failure with an equal payload, or a result"; COMPARISON.md says "returned or ended in corresponding failures". Edition 4 calls such an ending no stop, exit 0. `compiler/m2/CONFORMANCE.md` speaks only of stops and allowance cuts and doesn't name it. So `a1_compare.py` is right and `stream_compare.py` too strict. [AGREEMENT.patch](AGREEMENT.patch) changes the second, 9 lines more and 5 less, apart from A. Its test fails with the old comparer. Reasons and the other answers: [AGREEMENT.md](AGREEMENT.md).

## A. No rule may fit

Details: [A-READING.md](A-READING.md). My page of what is owed was pushed first ([OWED-FIRST.md](OWED-FIRST.md)); it says the same as theirs.

| Question | Answer |
|---|---|
| The mend's lines | All right. One was needless: `r->open=0` changes nothing, so it is out |
| Programs without rules, or with a head of variables only in each definition by rules | Nothing changes: 55 programs ask for the same storage in the same order and print the same bytes |
| Rules that always fit without such a head | Were refused before. Now one request more, 24 bytes for each place |
| The room | As many places as the widest definition without cover has parameters. A place holds a handle, not the value, so no argument is too large. Two arguments that name one value each have their own hold |
| The kept tests | Each still tests what it was made for. The model in `plan_runs.py` was one sign too weak, now mended |
| My drawn programs | 254 programs, 508 runs, **0 differ**; 280 runs end where no rule fits |
| The kept tests that Linux can run | All pass, 24 that build images and 25 without, on the mended patch. On the final patch: the eleven it touches or could touch |
| My faults | 10 real ones. The new test saw 9. **It missed cover that is looked for only in the last head.** It has a start for that now, and sees it |

## B. The guard

Details: [guard/READING.md](guard/READING.md).

- **Why it fails:** the patch deletes the only proof file that imported `LoomE3.Decode`, and the audit now needs it. The author's log says "build: passed in 1 s": that folder was already built.
- **Its three new checks** do what they say. **Still open besides the notation:** a macro that skips the audit's examples, a scoped instance, `@[init]`, and a proof file that defines `Reader.read`.
- **It refuses honest files:** `deriving Repr, DecidableEq`, an own `Decidable` instance, and `elab … : term`. A string that holds `axiom` is refused by the older search for words. Macros and local instances pass.
- **The fifth way:** a file of pins that imports only the definitions would mean splitting files (INFERENCE). `pins.patch` moves no file: the audit takes over only the finished constants, no signs and no instances. All 9 wrong files that I tried are then noticed, and all 10 honest ones pass, and so does the folder unchanged.

| Check, one thread | From nothing | Faults noticed |
|---|---|---|
| guard as delivered | **fails** | NOT RUN |
| `guard-final.patch` | passes, twice | 41 of 41 |
| with `pins.patch` too | passes, twice | 42 of 42 |

INFERENCE, open with both: a proof file runs code while it is built, so it could change the audit on the disk.

## NOT RUN

Windows and the pinned compiler; `check_pins.py`; `a1_e2_rows.py`, `a1_e3_rows.py`; the comparers on a real pair of runs; `extern` or `csimp` hidden by a string; my drawn programs in the development mode.

Lessons: run a check from nothing after deleting a file, since a folder that is already built hides a missing import. And a planted fault that nobody sees may show a needless line, not only a missing test.
New ideas: PROPOSED (1) every delivery that changes a check shows its log from nothing (cards) · (2) compare the order of requests for storage of two trees, as `checks/store.py` does, to show that a patch leaves other programs alone (compiler) · (3) `check.py --faults` could plant honest files too, which must pass (reference/lean).
