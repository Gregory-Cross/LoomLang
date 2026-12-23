# SOURCE — reproducible commands
Public inputs and paths: start from the exact base in card 0315, archive compiler/m2/machine, runtime, integration, editions/E3, development/a1_offer.py and development/c_forms.py in an empty scratch tree. SOURCE-SHA256.txt binds all these input files. HASH-CHECK.txt binds 234 explicit and expanded prior-delivery and peer inputs. The peer's Linux includes and the 0309 driver were read before reuse. The reference build, if available, uses the exact unchanged public reference source shared by the parent task; the staged dependency hashes are separate from compiler source hashes. No repository writes in this worker.
Define SRC, PANEL, STUDY as isolated scratch paths; INC is the sealed peer's compiled/include directory; LOCK is the shared build/check lock; REF is the parent's Linux-built evaluator. Run in a scratch shell with ulimit -v 1048576 (1GiB address-space cap); Python -B; subprocesses also impose capture/time limits.
1. python -B patches.py "$SRC/compiler/m2/runtime/a1_records.c" "$DELIVERY"
2. python -B draw.py "$SRC/compiler/m2/editions/E3" "$PANEL"
3. Verify PANEL.sha256 against panel files, FREEZE.sha256 against delivered sources and patches.
4. python -B prebuild.py "$SRC" "$PANEL" "$INC" "$STUDY" "$LOCK"
5. For phases bench e3 draw ubsan, python -B run_study.py --source "$SRC" --panel "$PANEL" --reference "$REF" --work "$STUDY" --includes "$INC" --lock "$LOCK" PHASE
6. python -B members.py "$STUDY"/bench/*/ref-ordinary.jsonl
7. python -B profile_driver.py --root "$SRC" --panel "$PANEL" --work "$STUDY" --includes "$INC" --lock "$LOCK"
8. python -B summarize.py "$STUDY" "$DELIVERY"
9. python -B copied_byte_control.py SEALED-0309-WITNESS-DEEP-4 SCRATCH-COPY
Each tested child is run in ordinary production mode, with normal Linux pipe adapter, same public offer binding for observer, no memory fault mutation and no runtime fault planting. Any unavailable or incomplete phase is explicitly marked in REPORT.md, not asserted to have been run. Compression of replay logs is deterministic gzip + base64 split into lexical parts, with decoded hashes recorded by summarize.py.
Checkpoint scheduling: preserve initial run_study.py bytes as run_study-initial.py. At the authorized pause both wrappers returned exit130 while the owner's prescribed shared lock was acquired by this same worker. CHECKPOINT.json binds original completed ledgers. Continue missing rows only using:
10. python -B resume_grouped.py --source "$SRC" --panel "$PANEL" --reference "$REF" --work "$STUDY" --includes "$INC" --lock "$LOCK" E3
11. python -B resume_grouped.py --source "$SRC" --panel "$PANEL" --reference "$REF" --work "$DRAW_STUDY" --includes "$INC" --lock "$LOCK" DRAW
12. python -B completion.py "$SRC" "$PANEL" "$COMBINED_LOG_SCRATCH" "$DELIVERY"
13. Ordinary sanitizer panel: python -B ubsan_panel.py "$SRC" "$PANEL" "$REF" "$UBSAN_STUDY" "$INC" "$LOCK"
14. Optional broad sanitizer phase: python -B resume_ubsan.py --source "$SRC" --panel "$PANEL" --reference "$REF" --work "$UBSAN_STUDY" --includes "$INC" --lock "$LOCK" UBSAN (and UBSAN-DRAW if run).
A STOP_AFTER_GROUP file placed only in that worker's new scratch ends at a completed observer/group. Existing complete observer IDs will be skipped on resume; shortened scheduler group timeouts are logged as incomplete, not successful rows. All limits and refusals remain enforced.
