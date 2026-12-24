In q0530 scratch, input paths exact bound by public-inputs SHA list; only E4 subtree reconstructed using git apply --check --include='compiler/m2/editions/E4/**' followed by matching apply of each of nine patches in order.
Run under shared lock and 4GiB virtual cap, no evaluator import in reader:
  flock ../loom-workshop-r5/build.lock bash -c 'ulimit -v 4194304; timeout 150s python -B delivery/sweep.py'
Initial and second frozen variants are delivery/initial/ and delivery/second/ with respective first/second reader source. Copy sweep.py into isolated corresponding version with imports resolved there, run from q0530 root. Final original third source at third/ copied unchanged to delivery/.
Plan and run mutations (60s each, same lock and cap):
  python -B delivery/mutations.py --plan
  python -B delivery/mutations.py
Targeted attacks: python -B delivery/adversary.py
Separate evaluator benchmark:
  node delivery/bench-model.mjs inputs/dot-deliveries/2026-12-23-DOT-0521-EDITION-FOUR-A-SECOND-EVALUATOR/model-revised/blind.mjs
Under same cap/lock, 120s deadline. It is not used by the strict reader. All record bodies memory only; shipping digests/results and recipe rather than altered raw records.
