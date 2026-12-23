# Review of 0328: a faster decimal writer for the reference evaluator

**Verdict: PASS WITH NITS.** The new writer is right, and I found no number on which it differs. The patch can't go in alone:
three more places must change with it, and no suite of `run.py` ever runs the new loop.

Names used here: a limb is a digit in base 2^30, a chunk is a digit in base 10^9. Subject: `decimal-horner.patch` of commit
85183d220c4f61a8ab3dd1812a1d389b1034134e. Everything ran on Linux with OCaml 5.5.2. My expectations are in `EXPECTED.md`,
written after I read the patch and before I opened the author's proof and measurements.

## Is it right?

Yes (INFERENCE, my own proof). After the top m limbs have been read, the array holds the chunks of the number they form, low chunk
first, and its highest chunk is not zero.

- **No overflow.** A pass forms v = chunk · 2^30 + carry, with chunk ≤ 10^9 − 1 and carry ≤ 2^30 − 1. So
  v ≤ 10^9 · 2^30 − 1 = 1,073,741,823,999,999,999. The largest OCaml int is 4,611,686,018,427,387,903. The new carry is again below 2^30.
- **Room.** m limbs give at most 2 chunks for m = 1, and at most 1 + 1.0035·m chunks for m ≥ 2. The array has 2 cells per limb, so
  it is always long enough, and for long numbers nearly half of it stays unused.
- **Text.** Zero is handled first. The highest chunk has no padding and every other chunk has nine digits, so there is no leading zero.

Each step of the author's `PROOF.md` holds. Two remarks:

- The new writer relies on "no high zero limb". An array of five or more zero limbs gives an empty text, where the old writer gave `0`.
  This cannot happen from outside: `Nat.t` is abstract, and every function of `nat.ml` that returns a number normalizes it.
- **Word size** (SOURCE): `src/core.ml`, line 2, stops the evaluator at start unless ints have 63 bits. `nat.ml` alone checks nothing.

## The bound of four limbs

It is a choice for speed, not for correctness. A number of 120 bits takes the old branch, one of 121 bits the new loop, and both
are right on both sides. The branch gains nothing: with the new loop at every length, my timings from 31 to 120 bits
were as fast as the old writer or up to about 1.5 times as fast.

The branch also hides the new code from the tests. All suites together write 187,558 numbers, and **none has more than four limbs**.
I built an evaluator whose new loop writes the chunks in the wrong order, and all 13 suites still matched their digests. So "every
suite keeps its digest", in the author's report and in my own run, says nothing about the new loop.

PROPOSED: take `one-writer.patch` in place of the author's patch. It uses the same loop for every length and removes
`divmod_small`, which nothing else uses. The suites then exercise the loop: when I planted a lost low chunk, three of them
(b8, b2, b13-author) differed. If you keep the author's patch, add a start with numbers above 120 bits to a suite.

## What must change together

The patch applies to main at cb15f11581c51b7ef87a05d9788ffefd95e1704a (nothing under `reference/` changed since its base), and
the new line in `run.py` is right (7063 bytes, 81698674…). Also needed:

1. `reference/ocaml/tools/source-gate/guard_tree.ml`: the pinned text of `Nat.to_decimal`. I ran the source gate on Linux, which the
   author had not. With the author's patch alone it exits 1 with 35 open guard findings. With the new pin it exits 0 with none.
2. `reference/ocaml/tools/source-gate/scope-rules.json`: the digest in rule `design-e-nat`. The author lists seven rules that reopen.
   Only this one is new. The other six were already open on main, because other files they bind had changed.
3. `reference/ocaml/run.py`, `REFERENCE_IMAGES`: both Windows programs get new bytes, and by its source `run.py build` stops with an error until the
   two sizes and digests are renewed. The author's patch doesn't renew them, and its `INTEGRATION.md` doesn't say that the build stops. It
   needs a build on the recorded Windows toolchain.
4. `compiler/m2/development/stream_reference.py`, `RUNNER_SHA256`: the digest of `run.py`, taken last, after point 3.

`gate-pins.patch` does points 1 and 2 on top of the author's patch. `one-writer.patch` contains them already. Renewing a pin of the gate
is an approval, and that isn't mine to give. The old digest also stands in the `edition*.json` files and `baseline5.txt` of the
`written-order` tool. They record finished rewrites and should stay.

## Is it worth it?

The writer itself, in microseconds, best of 7 on a shared machine:

| bits | old | author's patch | one writer |
|---:|---:|---:|---:|
| 30 | 0.13 | 0.11 | 0.09 |
| 120 | 0.71 | 0.71 | 0.55 |
| 1,000 | 14.6 | 5.3 | 5.5 |
| 16,384 | 2,539 | 511 | 559 |
| 100,000 | 119,073 | 24,732 | 26,396 |

A whole run gains little. For an `add` of two numbers of 10,000 digits the old writer takes 0.07 s of 1.10 s. Most of the time,
0.72 s, goes to the loop in `of_bits_with_zero` of `src/core.ml`, which builds the number by doubling it once per bit. In three timed
runs the patch made no clear difference (1.30, 1.32, 1.33 s before; 1.55, 1.23, 1.31 s after).

PROPOSED: fix that loop in the same change. Packing the bits straight into limbs takes about eight lines. A trial of mine brought the same run
to 0.45, 0.39 and 0.34 s, with all suites and 90 long records unchanged. It is a trial, not a reviewed patch. Every change to
`nat.ml` or `core.ml` costs one Windows build and one renewal of the pins, so do both at once. On its own the writer is
harmless but hardly worth that round.

## What I ran

- **Numbers.** 5,000 of my own (4,881 different, up to 30,104 digits, 926 with at most four limbs), as limbs into the old writer, the
  author's and the one-writer version: all equal to Python's text. I read each expected text back into a number in a second way: 5,000 of 5,000.
  Through the reader and the writer together: 5,000 equal.
- **Planted faults.** Three changed answers were found. Ten faults in copies of the author's writer (padding lost or one short, array too
  short, bound, one push only, wrong order, top chunk lost, low limb lost, quotient at exactly 10^9, shift) gave between 84 and 4,074 differences.
  Three faults in the one-writer version were also found.
- **Suites.** 904 runs in 13 suites: the same digests with main, the author's patch and the one-writer version. The probe build gives the
  same records and the same diagnostics in all 13 suites, for all three.
- **Whole records with long numbers.** 140 pairs, old against the author's patch, `add` and `sub`, 100 to 30,000 digits, both observers,
  including refusals and grants of 30,000 digits: all byte-equal. 60 pairs under the probe build, diagnostics included: equal. 90 for the one-writer
  version: equal. With the wrong-order fault, 6 of 30 differed.
- **Source gate**, changed mode against main: 35 findings, then 0 with the new pins. For the one-writer version: 0.
- **Self-test of the source gate**, the part that uses the live `nat.ml` (`observer_controls`, 19 controls): it fails with the author's patch
  alone, and passes with `gate-pins.patch` and with `one-writer.patch`. The whole self-test hit my limit of 550 s, so it gave no result.

NOT RUN: the Windows build and its two digests; `run.py build` itself; the author's timings and the patch on top of the bitwise
operations; numbers above 100,001 bits; memory use.
