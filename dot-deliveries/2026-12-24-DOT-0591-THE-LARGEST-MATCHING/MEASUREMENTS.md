# Bounded actual E4 reference panel (Linux by Dot)

Fresh evaluator source and exact start hashes; all runs ordinary; stream digest and safe public paid totals only. Original 128MB stream cap; extension separately frozen 512MB, same 60s time cap, outer80s. Time excludes lock wait. Largest observed completed in this dense family is 7×7, not a universal largest graph or a time guarantee.

| Case | Result/status | W,C paid | seconds | bytes |
|---|---|---:|---:|---:|
| sample1 | 1 | [6042, 359] | 0.1737 | 5444725 |
| sample2 | 1 | [7253, 429] | 0.217 | 6769587 |
| out-of-range | 0 | [7303, 437] | 0.2985 | 6772742 |
| bad-pair | 0 | [7302, 437] | 0.2152 | 6769229 |
| nonedge | 0 | [6042, 359] | 0.1619 | 5444991 |
| repeat-left | 0 | [6042, 359] | 0.1841 | 5450732 |
| repeat-right | 0 | [6042, 359] | 0.1673 | 5452271 |
| uncovered | 0 | [5999, 352] | 0.1676 | 5454023 |
| bad-size | 0 | [3503, 220] | 0.143 | 2978843 |
| bad-cover-place | 0 | [6044, 359] | 0.1755 | 5456584 |
| bad-array | 0 | [461, 33] | 0.016 | 395565 |
| duplicate-cover-padding | 0 | [6609, 395] | 0.2532 | 5993991 |
| duplicate-graph | 1 | [7302, 437] | 0.2489 | 6778726 |
| zero-side | 1 | [891, 63] | 0.0437 | 755363 |
| dense-0 | 1 | [887, 63] | 0.0361 | 756731 |
| dense-1 | 1 | [2343, 143] | 0.0767 | 1931742 |
| dense-2 | 1 | [7302, 437] | 0.2758 | 6762627 |
| dense-3 | 1 | [18127, 1124] | 0.5982 | 20183353 |
| dense-4 | 1 | [37655, 2419] | 1.514 | 50872855 |
| dense-5 | 1 | [69343, 4577] | 3.0999 | 112950075 |
| dense-6 | STREAM_CAP (prefix) | [66278, 4455] | 3.559 | 128002785 |
| dense-7 | STREAM_CAP (prefix) | [61499, 4175] | 4.8807 | 128003037 |
| dense-8 | STREAM_CAP (prefix) | [56192, 3958] | 4.7079 | 128012420 |
| dense-6 extension | 1 | [115680, 7775] | 6.6837 | 227236587 |
| dense-7 extension | 1 | [179749, 12287] | 13.7275 | 422562909 |
| dense-8 extension | STREAM_CAP (prefix) | [190754, 13226] | 14.0451 | 512007219 |

Original 20/23 completed and all20 matched forecasts; three stream caps. Extension two complete yes, one cap (dense8). Unique completed cases 22/23, all22 outcomes matched. Cost formula eligible typed six fields excludes bad-array, hence 21/21 completed actual typed pairs exactly match formula; dense8 formula only. The page quickstart has its own 64MB file cap.
