Read bound review before corrections.patch. Original 0360 input manifest
and old results retained; 52 current 0360-related files verified from
card intake (BOUND-0393-INPUTS.json). q300 copied and applied patch to
new folder; I checked before further edits and did not alter frozen
common.py/poly-panels.py. Both hashes verified before run. Exact model
command at q0393/delivery:
    sha256sum -c POLY-FREEZE.sha256 COMMON-FREEZE.sha256
    ulimit -v 1048576; timeout 360 python -B poly-panels.py model >0360/R1-model-replay.log 2>&1
Model exit code in R1-model-replay.exit.
Native command at same place:
    sha256sum 0360/R1-NATIVE-PLAN.jsonl >0360/R1-NATIVE-PLAN.sha256
    sha256sum -c 0360/R1-NATIVE-PLAN.sha256
    ulimit -v 1048576; timeout 600 python -B poly-panels.py native >0360/R1-native-replay.log 2>&1
Native uses bound evaluator at workshop-base356/build/evaluator, SHA
c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad,
via shared build.lock. 19 source lock hashes verified by parent,
NATIVE-BINDINGS.json. Each child <=1GiB virtual memory, <=128MiB
stream/file, 4.8s subprocess timeout; measured child_s includes lock
wait, so not direct measure of physical evaluator speed. One native
child at a time under lock. Native limits and campaign limits never
counted as a return; no changed-graph native runs from this rework.
Patch postimage check: applied each peer hunk on fresh /tmp copies of
prior-text/PAGE.md, MATHEMATICS.md and PRICE.md and compared byte for byte
to delivered corrected pages. Initial small uncapped inspection, then
frozen identical probe repeated under 1GiB/12s with
    python -B patch-check.py >R1-PATCH-CHECK-1GiB.json
Both checks match every file; logs and exit retained.
Final native campaign ended at outer timeout exit124. Rechecked frozen
summary script hash and sequentially ran under 1GiB/12s:
    python -B summarize-native.py >R1-NATIVE-SUMMARY.json
All complete-row comparator results agree with independently computed
key-matched model fields and recorded match flag. The summary lists
unlogged keys and the single stream cap.
