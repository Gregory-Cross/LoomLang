# Commands / reproducibility
All commands run in private cloud scratch, not Acer1; no installed/native run took place. Source blobs bound in INPUT_BINDINGS.json.

From the scratch parent of delivery:
- sha256sum -c delivery/FREEZE.sha256 before first invocation (all original digests matched).
- In delivery: flock /workspace/scratch/c972a23ff0da/queue-check.lock bash -c 'ulimit -v 1048576; python -B model.py' > MODEL.log 2>&1.
- Frozen first code shadowed R class by local numerical reserve; first invocation aborted (MODEL-FIRST.log). Only post-freeze repair renamed the local variable to reserve. No change to tariff, shape, grant plan, selection or criterion. MODEL-FINAL.sha256 binds final code. No output corpus emitted on first attempt. Second passed. FREEZE.sha256 retains original code digest; plan/member entries unchanged.
- Under same lock/cap, python -B bytes.py produced BYTE.log and BYTE-CHECKS.jsonl. Maps finite B-case table, no reader/fault generator.
- Under same lock/cap, python -B audit.py replayed every normalized digest, independently checking ledger arithmetic, selection and projection pairs, producing AUDIT.log and AUDIT.json. It is not a second semantics.
- For one candidate, python -B model.py --replay S07-01 27 1 prints deterministic normalized record for digest check. Run under same cap/lock locally. Complete regeneration uses Python stdlib. No historical script executed.
