# Author measurement contribution — card 0631

**Result.** All 44 specified earlier ordinary offers rerun on one selected exact packed source, 44/44 correct result and exact price; 15/15 benign planted mathematical controls correct and exact price; all 9 grant controls correct (three exact grants returned expected yes/no and exact totals, three one-work-short and three one-construction-short stopped on that axis with no public result and no overdraw). Three named constructive positives K4, P5 and K3,3 all returned yes; Petersen control returned 5, because it cannot have the required 3-clique even though it has a proper 3-colouring. **Four initially optional linked-exact offers returned a pre-entry report**, for the old structural-root selection; no mathematical result. Separate entry-payment re-freeze corrected the selection (no program/data/grant change), eight new offers both observers complete with predicted answer and price. Preserve initial four differences, not silently tune. Total 84 actual launches: 80 match their frozen expectation, four pre-entry outside expected initial comparison; 362,024,176 streamed bytes, 147,883 lines, 15.205s sum of measured run seconds (not including slot waiting), no cap/timeouts. No private event bodies retained or published.

SOURCE: all 693 named public input paths SHA/bytes verified before use; exact 0626 packed.json, model.py, panel documents directly bound and hash-listed in PRIOR-SOURCES.json. Fresh regular final eight E4 patch Linux source (scope reference/ocaml and compiler/m2/editions, no edit to source language) built with OCaml4.14.1 and public linux-quickstart List compatibility module, executable SHA72af4fbb6f2ed4f521e5a60a287808e2afaed76c025f78dae0e595f4613c1bd8. All18 raw and regular staged bindings independently rechecked postbuild. See BUILD.log and REFERENCE-SOURCES.json. Source patches applied in new scratch only; one harmless sealed whitespace test line warns during git apply. Quickstart build 1GiB internal / 4GiB outer 150s cap. Each evaluator launch 4GiB VAS, 60s timeout, 512MiB total and 8MiB per-line, 1MiB stderr cap, one shared heavy lock with 180s wait, released after every offer. Nothing here is an installed or independent acceptance run.

FORECAST.md sealed before model/panel generation; PANEL-FREEZE binds generated plans and every start SHA before run. All prior cases are individually labeled by original prior panel and format. R1 repeats each of the 22 old packed records, and translates 22 old plain records to their precise matched packed analogue; valid binary rows converted mechanically; all wrong shapes preserved; prior plain invalid cell 2 has no encoding as a valid packed binary row, its corresponding declared packed width violation is used and marked analogue rather than equivalence. Old prior plain prices are not predicted for new packed. Every new prediction is from the exact bound previously hand-derived source recurrence; no claim this measurement by itself establishes universal kernel price proof.

| Named graph | ordinary result | paid W / C | ordinary bytes | corrected linked bytes |
|---|---:|---:|---:|---:|
| Complete K4 |1|10,028/643|5,240,672|5,268,954|
| path P5 |1|10,497/675|5,389,873|5,418,831|
| complete bipartite K3,3 |1|14,121/903|7,120,631|7,158,481|
| Petersen |5|34,187/2,350|15,525,978|15,606,923|

Petersen constructed in original coordinates with outer 5-cycle, inner pentagram and five spokes (each degree3); explicit 3-colouring [0,1,0,1,2,1,0,2,2,1] checked against 15 edges. Outer 5-cycle excludes a 2-colouring. Direct triple enumeration finds no triangle, so maximum clique size2 (there are edges), true chromatic number3. Thus correct colouring cannot be accompanied by clique of same size. We supplied 3-clique candidate [0,1,2], not evidence; clique error5 is correct and does not disprove 3. The three constructive positive graphs instead each have explicit row masks, colours, sorted clique in PLAN.json.

| Exact-grant control | full W/C | full endpoint | one W short pays / stop | one C short pays / stop |
|---|---:|---:|---|---|
| K4 |10,028/643|1|10,027/643 work|10,003/641 construction|
| P5 |10,497/675|1|10,496/675 work|10,472/673 construction|
| P5 wrong clique |10,299/662|5|10,298/662 work|10,274/660 construction|

The 15 controls cover wrong shape/kind (four), graph invalid (three), colour invalid (two), clique invalid (four), simultaneous errors verifying priority (two). These are input-evidence changes only, not arbitrary native mutation. Aggregate paid pair independently checked from each streamed debit and committed prefix. A result code is a mathematical diagnostic, not a proof that every event was correctly interpreted by another semantics.

Initial optional linked-exact choice was old written structural root (s0); all four pre-entry with zero paid. Entry rerun freeze preserved original graph/data/price, changed selection to entry paid event and new start suffix. R2 independently predicted full results and exact prices; 8/8. Ordinary R1 vs R2 stream digests differ (different start/selection); do not call whole-record equality. Source validity of particular projection selection is separate from theorem's mathematical value. No linked-exact replay was required for prior 44; none was added to that exact count.

## Reproduction (new scratch; bound input tree immutable)
Set Q to absolute staged card packet root, D to absolute this directory, W to **new** scratch, LOCK to shared heavy lock file. Use OCaml4.14.1 from official/public workshop, python3, git only. No user machine or Git writes. Verify all exact source hashes before reading/running. Build script uses only paths from explicit named bound table.
```sh
mkdir -p "$W/starts"
python -B "$D/freeze-panel.py" "$Q" "$W"
cmp "$W/PLAN.json" "$D/PLAN.json"
cmp "$W/GRAPH-NOTES.json" "$D/GRAPH-NOTES.json"
"$D/build.sh" "$Q" "$W" "$LOCK"
python -B "$D/run.py" "$W" "$LOCK" "$W/result.jsonl"
mkdir -p "$W/entry-recheck/starts"
ln -s "$W/ref-build" "$W/entry-recheck/ref-build"
python -B "$D/entry-panel.py" "$W"
cmp "$W/entry-recheck/PLAN.json" "$D/ENTRY-PLAN.json"
python -B "$D/run.py" "$W/entry-recheck" "$LOCK" "$W/entry-result.jsonl" --groups known-entry
```
Files R1-RESULTS and R2-RESULTS retain only public results and aggregate totals/hash/bytes/time, no raw records. Startup freeze filenames are relative logical labels for delivery, original content hashes unchanged.
