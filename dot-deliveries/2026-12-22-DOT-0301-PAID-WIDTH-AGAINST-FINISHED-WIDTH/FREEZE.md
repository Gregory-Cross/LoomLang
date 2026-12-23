# 0301 — freeze (before model checks)

**SOURCE scope.** Ten hash-bound public inputs, pin 7bae139e15a710fc57c1136afbb8a795c8b267cc plus the earlier 0236 report at its own pinned commit. No other source. Native application and independent review are NOT RUN here.

**PROPOSED.** After successful arithmetic fill and the existing canonical width measurement, before content lookup, refuse a disagreement between the measured width, requested construction and finished width as a runtime fault. Use the existing cancellation route. No extra logical purchase or record field.

**INFERENCE predictions.** On admitted canonical operands and ordinary successful resources the comparisons both hold. Existing capacity/fill refusals remain necessary. The new guard is unreachable on work refusal, construction refusal and an interruption before fill. Thus it proves successful-stage price/width agreement (under an independently correct fill/width measurement), not an end-to-end theorem about every refusal.

**Panel frozen now:** ordered pairs from integers 0..31 and 2^k-1, 2^k, 2^k+1 for k=31,32,63,64; use a set sorted ascending (44 inputs, 1936 pairs). Independently compare mathematical bit scans and base-2^32 word fill with integer addition/floor subtraction; compare width-vs-digit order/read count with integer comparison. Predict 3872 healthy arithmetic pairs, 1936 order cases, zero discrepancies. Comparison's paid digit budget is 0 if widths differ, else 2m; actual digit reads may be fewer.

**Exactly ten single isolated toy changes:** each is a mathematical substitution only, on small valid integers and with construction sufficient unless noted. No C fault injection. For the final comparison use an integer oracle on (ordinary result/stop, requested construction, work request, committed debit); when the local guard rejects, no candidate ending is published. Also record ordinary-only agreement separately.

| ID | Operation / inputs | changed mathematical quantity | predicted first distinguishing check |
|---|---|---|---|
| 1 | Add 4,1 | measured width +1 | new guard |
| 2 | Add 4,1 | measured width -1 | new guard |
| 3 | Sub 8,7 | measured width +1 | new guard |
| 4 | Sub 9,2 | measured width -1 | new guard |
| 5 | Add 6,1 | construction request +1, measured width unchanged | new guard |
| 6 | Add 3,4 | hypothetical completed number 3 instead of 7 | new guard |
| 7 | Add 4,1 | hypothetical completed number 6 instead of 5 | final comparison only |
| 8 | Sub 1,2 | hypothetical completed number 1 instead of 0 | final comparison only |
| 9 | Add 4,1; C=3 | measured width +1; no completed result | final comparison only |
| 10 | Add 4,1 | alternate measurement m (no carry in this start), agrees on this input | neither |

Predictions: 6 guard, 3 final only, 1 neither (no-effect-on-this-input control; not proof of general equivalence); ordinary-only may disagree with exact comparison's result when ordinary returns the right value at the wrong invoice.

Bound: one standard-library-only Python process at a time, 1024 MiB virtual-memory limit, no external source, 44-element panel and ten changes, all finite. No native compile, stress, memory faults, unsafe states or operational bypass examples. Freeze and model hashes before running. Report bound reached explicitly if applicable.
