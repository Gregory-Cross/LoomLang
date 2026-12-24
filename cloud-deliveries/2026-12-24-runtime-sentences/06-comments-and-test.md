# Comments for the header, and the test

- [patches/header.patch](patches/header.patch): the ten sentences that say something of the code, as one comment above the prototypes in `a1.h`, with what they suppose. SOURCE: the header without comments is byte for byte the same before and after, in both builds, so no image changes. They are written as they are **true**, not as `Assumed.lean` has them now.
- [patches/test.patch](patches/test.patch): `a1_single.c` and `a1_single.py` in `compiler/m2/development`. `python3 -B a1_single.py NEW_FOLDER [production|development] [SEED]`; 11 s on four processors. PASS needs no difference *and* that each of 29 kinds of outcome came. `planted` puts five faults into the runtime and fails if one isn't found.

Both apply to 8ba9ad83. SOURCE, on a fresh tree with both: PASS, 68,831 calls; planted, 5 of 5; the edition's set, 421 documents under both observers, 0 failed.

The test is for Linux and this machine's gcc, as `editions/E3/tests/run.py` is. NOT RUN: Windows; there the start of the child needs the way of `a1_offer.child`.
An image takes other values for its literals than those that it was made for, since the test puts the image's own digest into the offer. That is the one thing in which its offers aren't real ones.
