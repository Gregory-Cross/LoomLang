# Independent 0545 — isolated compiled-driver check: RETURN, full image gate NOT RUN

SOURCE: I verified 25 listed SHA-256 records (base compiler/m2/machine/check_image.py and all 24 listed edition-four-reader/last-place-final patch files), reconstructed only that path in a fresh reader-stage directory with git apply --include=compiler/m2/machine/check_image.py --check and apply in the 17+6 prescribed sequence (5-page-on-fourteen, not alternative 5-page). Result SHA256 bec0217433111f16574c69a29e669d49716c1a0e43b8d1f0ca2f8ce7323d263f. Did not read author's new checks/results. No built executable, native mutation or byte decoder used. All five controls are **symbolic decoded image instruction sequences**, not actual binaries or full verified assembly. Relative to their paired healthy control, each should refuse if checking the promised driver behavior. Source's express limitation about data addresses/arguments acknowledged.

SOURCE: reader-probes.py AST-extracts exact original checked_driver, silent_end, Body, fixed_stack, number, constants and supplies local require/agree (boolean and equality) to raise a refusal. Freeze and probe hashes were written before final run. Python -B, 10s cap, 1GiB virtual memory; exit0. Initial probe 2's register placement was wrong for fifth carry argument; initial frozen script/log retained, final uses Win64 fifth argument stack slot 32(%rsp). No raw event records.

| Synthetic image | Expected | Original isolated actual | Reason |
|---|---|---|---|
| healthy | ACCEPT | ACCEPT | one carry, one planned definition, success rereads, refusal returns zero |
| branch over carry | REFUSE | ACCEPT | 221/227 state omits carried flag; 234/266 only global existential count, 267 only backward-jump exclusion |
| carry room 2→1 | REFUSE | ACCEPT | 232–237 verifies name/order only; no arguments inspected (216–217 explicit scope) |
| handed field replaced coherently (16→24 illustrative offsets) | REFUSE | ACCEPT | 242/260/268 ensure one operand spelling, not its address provenance; 216–217 explicit scope |
| lost helper result overridden with success | REFUSE | ACCEPT | 249 calls silent_end without answer; 209–210 then skip result check, contradicts comment that helper result is propagated |
| refusal path may spin forever | REFUSE | ACCEPT | 208 requires some return, not all paths terminate; 245 calls silent_end and 247 removes this refusal branch from driver DAG |
| wrong-site calibration 7→8 | REFUSE | REFUSE: way of a driver | 241 matches compare and call r8 |

INFERENCE: isolated check permits all five. Cases 2 and 3 deliberately probe a known narrower boundary, not a claim of newly found contract violation; the input may be excluded by earlier image grammar, exact ABI/lowering, reader, plan or later gate. Case 4 and 5 contradict local stated driver control behavior (not merely its argument provenance limitation). No actual whole-gate false pass inferred. Actual complete gate NOT RUN by this independent reader, no heavy build requested. 

PROPOSED: carry bit per reachable path, initialized false, set once, require true before every other call/return. On successful member returns preserve true across loop. For silence use path-specific return value abstract state and prove every path terminates (acyclic graph or a separately verified ranking); a1_lost must carry its actual reply to all exits. If the theorem requires correct carry room or handed origin, supply independently derived argument/address dataflow or name explicitly the other check discharging them. Keep positive and calibrated wrong-site checks.

SOURCE: exact 7 decoded-body digests and outcomes in reader-probes.log. Whole native gate and full reference evaluator comparison outside this reader, NOT RUN.
