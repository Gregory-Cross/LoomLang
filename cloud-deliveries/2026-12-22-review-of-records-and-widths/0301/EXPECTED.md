# 0301 · What I expect, written before opening model.py, MODEL.json, FREEZE.md, CHECK.log

Read so far: REPORT.md, PROOFS.md, arith-width.patch, EDITION.md, a1_nat.c, m1_nat.c, a1_runtime.c. R = compiler/m2/runtime/a1_runtime.c at 724fd4f.

1. Healthy runs (INFERENCE). q.lo ≤ width, the scan width is the width of the exact result, request.c is set from it once. So the check never fires without a plant. All streams, exits and live lines stay equal. Refuted by one healthy start whose bytes, exit or live line change.
2. Patch. It names base line 1242. The runtime grew between the bases, so I expect an offset at 724fd4f, no reject.
3. Plants of the repository. Expected changed: A16_ROUND and A16_COUNT when they reach Stage (request.c is not the width), and A1, A2, A3 whenever the wrong digits have another width. Unchanged: A4 (work only), A5, A6, A17_*, A18, IX0*, IN1, PH1 (it returns earlier), A13 (it returns earlier), A14. `a1_compare.difference` expects a whole wrong record there, so each such row of frozen/A1 would no longer match.
4. Where it fires: exit 2, one line on stderr, the records of earlier events out, no record of this event, no projection, live line with status invalid, every block freed, no sanitizer report.
5. A too small width that crosses a limb is caught by nat_add/nat_sub_floor ("digit fill") before the check; one inside a limb is only caught by the check. No write beyond the buffer in either case.
6. Silent cases: a too high width at a refused construction; a too low width at a refused construction (wrong deficit); q.lo/q.hi in a work refusal; m1_nat_width wrong the same way as the scan; digit reads; digits with the right width; Length; the width of an admitted operand.
7. Most faults of the measure are already found by the stream comparison on the repository's starts. The gain is for runs which have no reference stream.
8. Cost below 1 % of instructions.

Would refute the result: a healthy run that stops, a leak or a lost ticket after the check fires, a projection printed after it, or a named repository control that can no longer do its work and that the author did not mention.
