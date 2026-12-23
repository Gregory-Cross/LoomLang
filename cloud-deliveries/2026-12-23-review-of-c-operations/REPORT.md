# Seven operations in C, and equality of values: report

| Study | Verdict | Smallest example of the main fault |
|---|---|---|
| 0407 seven operations in C | **RETURN** as a part of the runtime; the arithmetic is right | 1·1 with construction 0: room is taken and the digit written before the caller learns the size |
| 0403 equality of values | **PASS WITH NITS**; its preferred form shouldn't be adopted now | "equal" and "reading failed" have the same answer, `none` |
| 0400: 0373, 0380, 0382 | **PASS** | – |
| 0400: 0374, 0379, 0383 | **PASS WITH NITS** | 0383: the promised test of a nested head that doesn't match is missing |
| 0401: 0377, 0381 | **PASS** | – |
| 0401: 0365, 0387, 0389 | **PASS WITH NITS** | 0389: TEXT.patch is still the old one |

**Still open**
- **Which file is built?** PROPOSED: `a4_nat.c` of the draft of edition 4, not nat7. It keeps the evaluator's order already, and a division of 8,192 by 4,096 digits takes 0.06 ms instead of 421 ms. First its `nat_shl` and `nat_shr` need the repair from the last review. The patched nat7 is a good second computation for its tests.
- **The price of `and`, `or`, `xor`** (draft 2(max+1), review s+1) is a choice for the owner before records are frozen. The C takes s+1 steps.
- **A division without room for its buffer** needs a new way to stop: the runtime prepares its emergency line only later.
- **My patch of nat7 has had no review by somebody else.**
- **NOT RUN:** the pinned Windows compiler, a machine with 32-digit `size_t`, any compiled Loom program, the reference evaluator, memory checkers. The paths without memory were read and not provoked. One ordinary call, 1 shifted by 2^62, was refused for lack of memory and left nothing behind.

**What was done** (INFERENCE; details in the folders)
- *0407.* Every line read. 679,816 answers compared with Python for the delivered file, and as many for the patched one, in eight builds each: none wrong. No step count above a price, except that n divided by 0 copies n for a price of 1. All planted faults were seen. [Review](0407-c/REVIEW.md), [page for the builder](0407-c/FOR-THE-BUILDER.md), [patch](0407-c/nat7.patch).
- *0403.* Its price doesn't give away whether equal values share memory: 6,400 settings, no difference. The principle is right for Loom. The operation isn't needed yet. [Page for the owner](0403-equal/OWNER.md), [findings](0403-equal/REVIEW.md).
- *0400 and 0401.* [Five lines for each](0400-0401/REVIEW.md). Two subagents did these checks, a third the model for 0403; I verified their main findings in the files.

Lessons: test a refusal as hard as an answer; the first version of my own patch accepted too small a width for `or`, and only the test of wrong calls showed it (`0407-c/checks/refusals.py`).
New ideas: (1) keep a slow digit-by-digit version of each fast C function as its second computation in the tests (compiler); (2) price equality by distinct contents, each counted once, before the next proposal on equality (editions); (3) let a review of a new C file begin with a search for an existing one, since `a4_nat.c` was on a branch all the time (cards).
