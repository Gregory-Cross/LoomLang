# SEALED: exact limb widths and the meter's distinct zero boundary

**INFERENCE from bounded author desk evidence.** The radix implementation model and an integer oracle agree on all **1,441** concrete labels (1,240 distinct values), all **450** symbolic labels and all **8,655** quotation labels: 8,646 field-by-field value/positive-width comparisons and nine explicit zero-width refusals. At the first symbolic radix, 34 labels cross during the multiplication and another 27 cross only during the final addition. At the second, the corresponding counts are 46 and 15. A natural zero has exact width zero; only the meter gives it part one. The separate exported-packet checker passed. No compiler code ran and no huge array or host capacity was tested.

## Pinned facts and the boundary

**SOURCE.** The seven input files and their exact hashes are in `INPUT_BINDINGS.json` at LoomLang commit `554bea9417426cbcedfb2d0117e2b274058d5a66`. `compiler/src/natural.ml:1–21,25–38` specifies normalized little-endian radix B = 2³⁰, empty zero, arrays internal, and the 63-bit OCaml host premise (maximum 2⁶²−1). `compiler/NATURALS.md:3–18,68–71` distinguishes exact mathematical bit length from host capacity and says the native corpus did not manufacture an enormous array to produce a multi-limb width. `compiler/src/natural.mli:26–29` returns width as a natural; zero's width is zero.

**SOURCE.** In `compiler/src/natural.ml:44–63,95–110,156–166`, a nonempty value gives `length − 1` and a top limb. The loop counts right shifts to zero. Conversion of the lower-limb count extracts low 30-bit digits; the small multiply with factor 30 and zero initial carry builds the lower bit count; adding the converted top width gives the mathematical width. Both arithmetic helpers normalize after writing their extra carry cell. An empty input bypasses all three arithmetic steps and returns zero. Neither conversion is applied to the represented **value** itself, just the small native counts.

**SOURCE.** A `Value.Number` becomes `Some n` (`compiler/src/value.ml:9–16`). `compiler/src/meter.ml:83–97` applies `max(1, Natural.bit_length n)` in `part` and then calls `natural_bits` for two natural operands. `natural_bits` itself does not clamp a raw zero measurement; it raises `Invalid_argument` with message `Meter.natural_bits requires positive measured widths` if either width is zero. Wrapping value zero as a natural and quoting it is therefore different from supplying measured width zero. A value that is not a natural has part one, but routes to the wrong-kind row, which was not part of this experiment. See `compiler/src/meter.mli:32–40`.

**SOURCE.** The provisional arithmetic rows are in `compiler/src/meter.ml:28–44,64–79` and `compiler/METER.md:3,7–26,38`. For strictly positive measured widths a, b and h = max(a,b), the invoice fields (A,R,T,W) are (a+b,h+1,0,h) for add, (a+b,a,0,h) for sub, and (a+b,a+b,0,ab) for mul; total is their exact sum. The bill keeps the arithmetic event tag even when all numeric components match another operation. None of these prices is adopted by this packet.

## Width formula and safe intermediates

**INFERENCE.** Write m = L−1, u for the normalized nonzero top limb and k for its bit width. The lower digits contribute v with 0 ≤ v < Bᵐ. Then
`2^(k−1) B^m ≤ u B^m + v < (u+1) B^m ≤ 2^k B^m`.
There are exactly `30m+k` significant bits. This proof explains why different lower patterns do not change a width at fixed length and top width, not why all labels denote distinct values. At `L=0` the empty array is zero, so this inequality is inapplicable and the width branch returns zero.

**INFERENCE.** On the documented host premise, the native length and index of an existing array are nonnegative representable integers. On the nonzero branch, `L−1` is safe and nonnegative. The top loop only right-shifts a nonnegative limb below B and counts at most 30; each step fits. Converting either of these native quantities uses only a mask and nonnegative right shifts, emitting at most three radix digits for a native nonnegative 62-bit magnitude. Our symbolic m values individually fit that premise; there is no claim that a backing array of size m+1 fits any deployed host. The multiply accumulates at most `30(B−1)+29=30B−1=32,212,254,719 < 2^35`, and the incoming carry invariant 0 ≤ carry < 30 is preserved after shifting by 30; the first carry is zero. The final add accumulates at most `(B−1)+(B−1)+1=2B−1=2,147,483,647 < 2^31`, with carry 0 or 1. In each helper the written low digit is below B, and the final carry is stored, not discarded. The capacity guard in `natural.ml:40–42` checks the extra cell before adding one to the allocation length; this separation does not prove allocation success. Representation of the width as a multi-limb natural avoids ever multiplying the full native length by 30 in one native integer.

**INFERENCE.** A useful local invariant for multiply is that after i digits the emitted digits and the carry, recombined, equal 30 times the i lowest digits of the original m. For add, the corresponding sum is the i lowest digits of the two addends, with one carried digit. The artifact audit recomputes each carry from these prefix identities using integer division, independent of the transition loop. This distinguishes any per-digit carry from the terminal carry that expands the normalized number of limbs.

## Experiment and carry partitions

**INFERENCE (method).** Concrete census: lengths 1–8, k=1–30, top `2^(k−1)` or `2^k−1`, and lower digits all zero, all B−1, or alternating zero/B−1 starting at the low digit. All label multiplicities are retained. The 240 positive widths each occur at six labels; canonical zero contributes one. Each row records limb list, decimal mathematical value, top shift count, exact width, metering part, trace join and six invoices. An independent integer oracle reconstructs the number and measures its bits. The source-shaped model counts the top-limb shifts, converts the two native counts and traces the multiply/add digits. The 240 shared trace keys reference identical lower-count/top-count operands, not a claim that the original values are identical.

**INFERENCE (method).** For each j=1,2 and k=1–30, keep all five labelled offsets −2, −1, 0, +1, +2 around `floor((B^j−k)/30)`. The five additional fixed m values, 0, 1, B−1, B and B+1, were checked once for each k and projected to both j windows. Those 150 shared checks cover both sets of fixed-control observations without duplicating identical labels beyond the 500-symbolic cap. All 300 threshold labels remain distinct, even if their numeric inputs coincide. All 450 labels are **symbolic original lengths**: only radix representations of m, k, 30m and 30m+k were modeled, never m+1 source limbs. Reached caps: none.

**INFERENCE (result).** Classify each window by `30m+k < B^j` (below), `30m < B^j ≤ 30m+k` (new crossing from addition) or `B^j ≤ 30m` (crossing already in the product).

| Threshold window | Below | Addition only | Product crossing | Labels |
|---|---:|---:|---:|---:|
| B | 89 | 27 | 34 | 150 |
| B² | 89 | 15 | 46 | 150 |
| Shared fixed controls, classified at B | 60 | 0 | 90 | 150 |
| Same fixed controls, classified at B² | 150 | 0 | 0 | same 150 |

**INFERENCE (derivation).** Write `B^j = 30q+r`, with r=4 at j=1 and 16 at j=2. The center is q for k≤r and q−1 otherwise. Product crossing occurs at m≥q+1, hence `2r+(30−r)=30+r` labels. An addition-only crossing occurs at m=q for k≥r, so `31−r` labels, including equality. The rest are below: `150−(30+r)−(31−r)=89`. For j=1, k=4, m=35,791,394, the product is B−4 and the addition appends a carry to reach B exactly. At m=35,791,395, k=1, the product has already become B+26, with width result B+27. Neither action is an array allocation of the original symbolic length.

**INFERENCE (result).** Across threshold labels, 184 small multiplies had some digit carry, 80 had a terminal multiply carry; 42 additions had a digit carry and all 42 were terminal. Shared controls had 30 digit and terminal multiply carries and a single internal addition carry (m=B−1, k=30: low digit produces carry one, then the high digit absorbs it). Shared classifications do not assert that crossing B always enlarges the array: m may start above B. In the concrete panel even the largest 30m+k is 240, so neither helper has a radix carry. Maximum modeled array length across all panels was 8, below 12.

## Quotations, exact refusals and controls

**INFERENCE (result).** For every concrete x including zero, cross (x,0) and (0,x) with add/sub/mul. The source-shaped route obtains measured widths from each operand; the independent equation route is fed those widths, not the numeric values. All 8,646 paired labels agree in event tag, A, R, T, W and total. Nine distinct API labels (three operations × measured (0,1), (1,0), (0,0)) reproduce the source's rejection message, modeled rather than observed from an executable. Actual value pair (0,0) instead measures (1,1): Add is (2,2,0,1; total 5), Sub (2,1,0,1; total 4), Mul (2,2,0,1; total 5). The event tag still distinguishes Add and Mul.

**INFERENCE (separators).** Swapping widths (2,1) keeps Add and Mul invoices identical but changes Sub reservation from 2 to 1 and total from 7 to 6. Even Sub totals do not determine widths globally: measured pairs (3,1) and (1,4), both reached in the census, give (4,3,0,3) and (5,1,0,4) with total 10. Matching just total would miss a compensating component change: with widths (1,1), altering Add from (2,2,0,1) to (2,1,0,2) leaves total 5. Conversely, incorrectly promoting bit_length(0) early is masked by `part` but exposed by the independent width check.

| Model change | Separating fixture or cut |
|---|---|
| Ignore lower-limb count | `[0,1]` denotes B and must have bit length 31, not 1. |
| Use L instead of L−1 | `[1]` must have width 1, not 31. |
| Promote width zero early | Empty limbs give 0, not 1, prior to entering Meter. |
| Drop final product carry | m=35,791,395 and k=1: B+27 incorrectly becomes 27. |
| Drop final addition carry | m=35,791,394 and k=4: B incorrectly becomes 0. |
| Remove metering floor | Value pair (0,0) is quoted, not rejected as measured (0,0). |
| Permit measured zero | Width pair (0,1) must explicitly refuse. |
| Move one component unit between R and W | Add at (1,1) preserves total but changes its several fields. |
| Swap measured widths | Sub at (2,1) sees a different left reservation; Add/Mul are controls that should not report a change. |

**INFERENCE (replay).** `WIDTH.json` includes all rows, local digit-step ledgers, exact carry partitions, diagnostic controls and first planted witnesses. `check_width.py` regenerates the byte artifact from the public-source-shaped model and the arithmetic equations. `audit_width.py` independently reads the artifact, recomputes explicit digit and prefix equations, all invoice totals, all labels and the controls; it does not import the generator. Required serial commands from the packet folder are `ulimit -v 1048576`, `python3 -B check_width.py --check WIDTH.json`, then `python3 -B audit_width.py WIDTH.json`. `RUN_LOG.txt` gives actual clock stamps, versions, commands and counts. All content is author evidence only.

**PROPOSED.** Preserve a test that independently distinguishes mathematical width, caller-derived part, and the strict positive-width API; using the same normalizer in the producer and oracle can mask an early-zero regression. Keep the two smallest product/add carry witnesses as a fixed desk pair. Do not use the symbolic checks to claim capacity, native behavior, installed status or tariff adoption.
