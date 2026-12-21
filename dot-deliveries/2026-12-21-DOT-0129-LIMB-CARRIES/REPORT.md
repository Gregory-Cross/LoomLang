# PASS: finite Natural carry and borrow check

**Author evidence only.** The source-loop Python model agreed with the frozen
mathematical predictions on **392/392 operations**: 196 products and 196
saturating differences. All 784 operand-occurrence snapshots stayed unchanged.
All outputs were canonical, including 165 zeros. All three model-only mutants
were detected. No defect was found in this finite comparison.

## SOURCE: premise and exact locations

Public LoomLang pin: `928720a550f0a51cc93b88a417163b16562f5a94`. All four
listed source hashes matched in a separate public clone; see
[`INPUT_BINDINGS.json`](INPUT_BINDINGS.json) and the [source readback](SOURCE-VERIFY.log).
The relevant theory is mathematical naturals. The compiler carrier in this
module is a private array of low-first limbs in radix $B=2^{30}$; the only zero
is the empty array, and nonzero values have a nonzero top limb. The bounded
Python model is not a Loom evaluator.

| Clause | Location in the public pin |
|---|---|
| Representation, no input mutation, exact product and zero-clamped subtraction | `compiler/NATURALS.md:3–18`; `compiler/src/natural.ml:1–10,23–29`; `compiler/src/natural.mli:1–3,20–29` |
| Normalize an owned array, removing high zero limbs | `compiler/src/natural.ml:31–38` |
| Compare limb counts, then scan equal-length inputs high to low | `compiler/src/natural.ml:82–93` |
| Saturate at zero on `compare <= 0`; otherwise zero-pad the right limb, compute `left[i] - b - borrow`, and propagate the new borrow | `compiler/src/natural.ml:112–131`; in particular 113, 119–130 |
| Zero-product short circuit, zeroed result, accumulate product plus the stored digit plus carry; split at the radix; write each row's final carry to a fresh cell; normalize | `compiler/src/natural.ml:133–154`; accumulation 143–149, final carry 150–152 |
| Bit length: zero returns zero; count bits of the top limb and add 30 per lower limb | `compiler/src/natural.ml:156–166`; `compiler/src/natural.mli:26–29` |

The following corpus families are explicit by **static inspection**. No call to
the generator or inspection of its externally supplied smoke rows was needed.

| Rows/families visible in `compiler/natural_corpus.py` | Lines |
|---|---:|
| Each radix boundary $B^k$ for $k=1$ through $113$ and its neighbours; roundtrip, bits, compare and add; explicit equal and low-digit comparisons | 6–8, 22–38 |
| Machine-word and decimal-group pivots; earlier fixed-seed random pairs | 40–75 |
| Named zero, equal-prefix/middle comparison, full-width and uneven addition carry, extended widths, padded/invalid text and division-numerator cases | 77–136 |
| Per-boundary subtraction chain, clamped reverse, equality, `low-one` reaching $-B$, and subtract-zero; boundary products with a limb in both orders, dense square, neighbour product and radix shift | 138–153 |
| Multiplication identities in both orders and subtraction identities; alternating-limb patterns in both orders | 155–170 |
| Extended powers/dense squares and asymmetric multiplication (115, 128, 256); leading-zero texts on either side; separate seeded sub/mul pairs in both orders | 11–13, 172–196 |

## INFERENCE: finite experiment and counts

For each $k=1,2,3,4$, in order, positions 0 through 6 are
$[0,1,B-1,B^k-1,B^k,B^k+1,B^{k+1}-1]$. Cross left position first, then
right. Keys below are `(k, left position, right position)` with zero-based
positions and cells. Each matrix contributes 49 ordered pairs.
In the $k=1$ matrix positions 2 and 3 have equal contents but remain distinct.
Each diagonal supplies the same model operand object to both parameters:
28 pairs, 56 operations. The two off-diagonal equal-content pairs were not
aliased.

The [fixtures](FIXTURES.json) and [392 predictions](PREDICTIONS.json) were
written and hashed by the integer oracle before the check began.
The oracle computes $xy$ and $\max(0,x-y)$ with Python integers, then
encodes by repeated division by $B$. The model takes low-first digits and
ports the accumulation and subtraction loops. It computes the bit count from
the highest limb by shifts and the number of lower limbs; it does not call
or port the arbitrary-sized OCaml bit-count helper arithmetic. Comparison is
of whole records: digits, limb count and bit length.

| k | Ordered pairs | Exact operation matches | Multiply cells | Subtract digit steps | Negative/equal saturations |
|---:|---:|---:|---:|---:|---:|
| 1 | 49 | 98 | 81 | 35 | 20 / 9 |
| 2 | 49 | 98 | 169 | 54 | 21 / 7 |
| 3 | 49 | 98 | 289 | 72 | 21 / 7 |
| 4 | 49 | 98 | 441 | 90 | 21 / 7 |
| **Total** | **196** | **392** | **980** | **251** | **83 / 30** |

Multiplication took 144 loop paths and 52 zero short circuits. The 144 loop
paths performed 360 final-carry stores, 92 nonzero; 100 outputs trimmed one
high zero limb. Subtraction took 83 positive paths, all ending with zero
borrow, and 113 short circuits. Its positive paths took 50 borrow-producing
steps and trimmed a total of 42 high zero limbs across 24 outputs. The
52 + 113 short circuits account for all 165 zero results.

[`ACTUAL.jsonl`](ACTUAL.jsonl) contains the 196 matched pairs, ordered snapshots
for both operations, pre-normalization output (null for a short circuit),
per-row carry destinations, maximum multiplication cell per pair, and all
subtraction digit steps with incoming and outgoing borrows. Its multiplication
`part` entries are exact hex strings. The [summary](SUMMARY.json) records first
witnesses in enumeration order; [mutation evidence](MUTATIONS.json) records
first counterexamples and all three mismatch counts.

### Observed maxima versus source bounds

Let $m=B-1$ (1,073,741,823). Digits below are low first.

| Quantity | Observed extremum and first witness | Derived bound / scope |
|---|---|---|
| Operand and product widths | 5 and 10 limbs. First 10-limb product at `(4,5,6)`; maximum bit length 300 at `(4,6,6)` | In this experiment at most 5 input limbs and 10 product limbs; $n_L+n_R$ is the source buffer width for nonzero operands |
| Inner multiplication cells per pair | 25, first `(4,4,4)` | $n_Ln_R$ cells, at most 25 in this experiment |
| Multiplication `part` | $B^2-1$ (1,152,921,504,606,846,975), first `(2,3,6)` at cell `(1,1)` | For canonical limbs and an allocated result, at most $m^2+m+m=B^2-1$, never negative |
| Row-final carry | $m$, first `(1,6,6)`, row 1, destination 3 | Quotient of a nonnegative `part` by $B$, so from 0 to $m$ |
| Signed subtraction `part` | $-B$ first `(2,4,3)`, index 1; $m$ first `(1,2,0)`, index 0 | Both input digits are in 0 to $m$, with borrow 0 or 1, giving the interval $[-B,m]$ |
| Longest consecutive outgoing borrow | 4, first `(4,4,1)`, positions 0–3; position 4 clears it | Positive difference on an $n$-limb left operand ends with borrow zero, so at most $n-1$ consecutive outgoing borrows |
| Difference width and bits | 5 limbs first `(4,4,0)`; 150 bits first `(4,6,0)` | Output length at most left length; 0 to 5 limbs here |

**First maximum multiplication cell.** At `(2,3,6)` the operands are
`[m,m]` and `[m,m,m]`. At cell `(1,1)`, both input limbs, the previously
stored digit and incoming carry are all $m$. The cell writes $m$ and produces
carry $m$. The whole product is `[1,0,m,m-1,m]` (5 limbs, 150 bits).

**Dense aliased square.** At `(4,6,6)`, the single shared operand is five
copies of $m$. The row-final carries are `[m-1,m,m,m,m]`. Positional
expansion, $(B^5-1)^2=B^{10}-2B^5+1$, independently gives
`[1,0,0,0,0,m-1,m,m,m,m]` (10 limbs, 300 bits).

**Longest borrow and the signed minimum.** For $B^4-1$ formed by subtracting
1 from $B^4$ at `(4,4,1)`, the signed parts are `[-1,-1,-1,-1,0]`
and the outgoing borrows are `[1,1,1,1,0]`. Normalization leaves
`[m,m,m,m]` (4 limbs, 120 bits). For $B^2-(B^2-1)$ at `(2,4,3)`,
the parts are `[-m,-B,0]` and the output is `[1]`. The author-team desk
derivation separately gave both witnesses, the square, 980 multiply cells,
360 carry stores, 251 subtraction steps and all three earliest mutation
witnesses. It is not an independent outside review.

### What justifies the bounds

For multiplication, `digit_out + B*carry_out = part`. At each cell this adds
the pending carry and the new limb product into the correct radix column
while retaining the residual in the next column. Induct over columns within
each row, starting with carry zero. Before row $i$, the highest destination
any earlier row could write is $i+n_R-1$. Thus writing the final carry to
$i+n_R$ adds it without overwriting another contribution. Induct over rows
to recover the positional product. The model checked that each such
destination had not previously been written, including earlier zero writes.
This mathematical argument assumes canonical operands and a result buffer;
it is not a host allocation test.

For subtraction, after processing the low $j$ limbs their left-minus-right
value is $\sum_{i<j}d_i B^i-b_jB^j$, where $b_j$ is the outgoing borrow and
$d_i$ are the output limbs so far. The recurrence follows from
`left_limb - right_limb - borrow_in = digit_out - B*borrow_out`;
the borrow is binary. On the `left > right` branch the difference is
positive. A final borrow of one would instead give a negative value, so it
is zero. Without its early guard, the existing loop can retain low digits
of a negative difference rather than saturating. Removing only high zero
limbs preserves these positional values and ensures canonical form.

### Smallest separating mutation cases

Each mutant changes just the indicated Python-model clause; all 196 pairs
were compared for that operation. “First” is relative to the fixed order,
not to all possible natural pairs.

| Model-only mutation | First witness / 1-based ordinal | Expected digits (limbs/bits) | Mutant digits (limbs/bits) | Mismatches |
|---|---|---|---|---:|
| Remove each final-carry store | `(1,2,2)`, 17, $(B-1)^2$ | `[1,m-1]` (2/60) | `[1]` (1/1) | 44/196 |
| On a borrow through a column with both digits zero, emit the correct digit but incorrectly clear the outgoing borrow | `(2,4,1)`, 79, $B^2-1$ | `[m,m]` (2/60) | `[m,m,1]` (3/61) | 9/196 |
| Bypass negative saturation only; retain the low left-width difference digits | `(1,1,2)`, 10, $1-(B-1)$ | `[]` (0/0) | `[2]` (1/2) | 44/196 |

The first mutant loses the nonzero final carry $m-1$. In the second,
position 1 receives a borrow with both digits zero and correctly emits
$m$, but the top limb never receives the debt. In the third, the negative
cases with an empty left operand still produce an empty low-digit result;
with left operand 1, $(1-m)+B=2$ is exposed instead of zero.

## Reproduction and limits

The [commands](COMMANDS.md) and [prediction](PREDICT.log), [check](CHECK.log)
and [author readback](READBACK.log) logs give versions, clock order, hashes,
limits and counts. Three serial standard-library Python runs used a 1 GiB
address-space ceiling. The fixed selection was exhausted, and no safety
cap was reached. The follow-up positional readback checked the emitted
record values, annotations, snapshots and the three first mutation witnesses
without importing either other script.

**NOT RUN:** OCaml, native probes, evaluator or compiler executions, original
corpus generation/replay, original smoke rows, unlisted captures and outside
review. The experiment neither tests nor makes a claim about decimal
reading, digit extraction pricing, host capacity or general native behaviour.
The finite pass is not an exhaustive correctness theorem, semantic
conformance, an owner decision or installation evidence.

**PROPOSED:** If a later authorized conformance task needs one small native
tripwire per clause, retain the first three separating input pairs and their
healthy responses. Verify them at the intended interface separately rather
than treating these model observations as native execution.
