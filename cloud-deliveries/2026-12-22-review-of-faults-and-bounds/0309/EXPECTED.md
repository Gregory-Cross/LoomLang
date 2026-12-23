# 0309: expected, written before the author's scripts, freezes and logs were opened
Read so far: the task, REPORT.md, TRIAL.patch, compiler/m2/runtime/a1_records.c at e674e459, the edition's files by name.

## What must hold
1. `string(l,s)` writes `"` + escaped bytes + `"`. The patch scans to the first byte that is NUL, below 32, `"` or `\`. If it is NUL, the bytes before it are written by one
   append. The scan reads unsigned bytes, so bytes >= 128 and DEL (127) are clean in the old and the new version. The scan cannot pass the NUL, since 0 fails `*end >= 32`.
2. Nothing after the first special byte is read twice into the line: the fallback starts again at the first byte and nothing but the quote was written.
3. Final length and content equal for every string. Final capacity equal too: both take the least 256*2^k that is enough, as a line starts at 256.

## What could differ (predictions)
| What | Prediction | A case that would show it |
|---|---|---|
| number of storage requests of a line | FEWER if one clean string crosses more than one doubling; same otherwise | empty line, string of 600 bytes: old 256,512,1024; new 256,1024 |
| sizes asked | new set is a subset of the old one | same |
| place of the k-th request (A1_FAIL_AT, kinds 3-10 of the fault tests) | moves only when such a long string occurs; else the k-th request happens inside the same string, so the same record fails | same |
| the limit of a record (4,000,000 bytes) | stop at the same record, same text; `length` left behind is smaller; the old one could ask for one more growth before it stops | string that crosses the limit |
| escapes | scan plus old loop: slightly slower than old, same bytes | choice name with a quote |
| overlap | none: memcpy from a label to the line, never from the line itself | read all callers |
| pins | a digest or a text anchor on a1_records.c could object | search |

## Cases to run
All bytes 1..255 alone; all strings up to a length over an alphabet with every special sort; random long ones; exactly allocated sources (so that ASan sees a read past the NUL);
every start capacity; the limit at each distance; a failing k-th request. Planted wrong versions must fail: no backslash in the escape set, one byte short, one byte long, signed bytes, no closing quote, DEL as special.
All start files of edition 3 in whole images under ASan+UBSan, both observers, against the evaluator. Own starts with labels with escapes.

## About the measurements
Predicted: the gain is real, 10-20 % of wall time on record-heavy starts at -O0; in user instructions larger (perhaps 25-40 %), as a run's fixed cost in the kernel is not touched.
The gain depends on -O0: must be said. The estimates "10-30 %" and "5-15 %" are not measured; I expect that they can be neither confirmed nor refuted from the delivered data except as upper bounds from the byte shares.
