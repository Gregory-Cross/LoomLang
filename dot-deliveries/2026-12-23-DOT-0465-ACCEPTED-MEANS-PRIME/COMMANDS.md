# Commands and bounds

SOURCE: run on Linux by Dot with the 364 SHA-bound files from public LoomLang. Tool versions in LEAN-VERSION.txt and PYTHON-VERSION.txt. Lean 4.34.0 official toolchain: its own Std/Init only, no Mathlib/package dependency, no tool installation during this card. All Lean invocations use 1 worker, 128 MiB stack and address-space bound 8 GiB. Tiny Python controls <=30 seconds inside the same slot and memory limit (individual model run <=5 seconds, <=100,000 paid events). All substantive runs used the shared one-build/heavy-run lock. No user PC, actual Loom evaluator or generated-native execution.

Exact final command sequence, relative to card scratch q0465 (the staged source tree sits under inputs/ and the output files under delivery/):
```sh
flock ../loom-workshop-r5/build.lock bash -c '
ulimit -v 8388608
export LEAN_PATH="$PWD"
lean=../q0327/toolchain/lean-4.34.0-linux/bin/lean
timeout 180 "$lean" -j1 -s131072 -o Checker.olean delivery/Checker.lean
timeout 180 "$lean" -j1 -s131072 delivery/Proof.lean
timeout 30 "$lean" -j1 -s131072 delivery/Controls.lean
timeout 30 python -B delivery/source_controls.py
'
```
The successful primary actual run used the same command except the filename Proof-R2.lean (copied identically to delivery/Proof.lean afterward; both SHA-256 ca10e415d496173ff9cd0afcde955b814235661b7ee05b4d1eb62612e0f2adb1), and checker .olean was already built from delivery/Checker.lean on R0 under the same slot and exact tool/options. The R3 shell recorded individual exit status to preserve both success and supplemental error. Lock-wait outer timeout does not count as a proof attempt if no process acquired the lock.

- R0: actual checker compiled; first proof elaboration failed five local issues, including an unavailable tactic and modular multiplication normalization. LEAN-R0.log preserved; its printed sorryAx occurred on failed elaboration, not evidence. Fixed by explicit modular congruence/normalization, strong-recursion and case reasoning. No changes to actual mathematical checker.
- Initial tiny Python attempt: outer 30s lock wait expired 124, empty CONTROLS-PY.log, NOT RUN then.
- R1: outer 225s lock wait expired 124, empty LEAN-R1.log, NOT RUN then.
- R2: outer 420s lock wait expired 124, empty LEAN-R2.log, NOT RUN then.
- R3: 900s outer wait; after 0462 reference released the slot, primary actual proof exit 0 with three axiom audits, 20 control Boolean evaluations printed, then one local implicit subset-lambda elaboration error in additional Fermat theorem (controls exit 1). All 19 exact funded source-model runs completed successfully and independent bounded enumeration exit 0. LEAN-R3.log preserved. The Fermat error does not invalidate the separately successful primary proof.
- R4: Corrected the supplemental subset implication with explicit lambdas (no mathematical change) and reran the Controls.lean command under the same lock with 900s outer waiting cap. Exit 0. All 20 Booleans match R3, and `Card465Fermat.fermat` audit has only propext, Classical.choice, Quot.sound. LEAN-R4.log.

No unobserved outcome is inferred from earlier version success. No host/native price or record equality claimed.
