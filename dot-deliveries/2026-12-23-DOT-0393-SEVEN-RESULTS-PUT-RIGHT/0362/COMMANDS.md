# Reproduction
Decode ARCHIVE-INDEX.json entries by concatenating stripped named base64 chunks, decode then gunzip; verify exact uncompressed byte counts and SHA-256. Restore primary PANEL.jsonl and aimed PANEL.jsonl to separate scratch names and actual logs; comparison scripts operate from price/ directory. Reader code, frozen examples/tests and witness reader are in reader/. Old guard saved as guard_io_original.py; revised guard has only review/classification repairs. All scripts readable and standard library only.
Under 1GiB address-space cap, hold shared native slot before each 50-row batch. Use exact old regular Linux evaluator hash c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad.

    ulimit -v 1048576
    python3 -B new_panel.py > regenerated-PANEL.jsonl
    python3 -B panel_run.py PANEL.jsonl /path/to/evaluator 0 50 > result-0.jsonl
    # repeat [50,100), ..., [1950,2000) with shared slot
    python3 -B panel_run.py AIMED-PANEL.jsonl /path/to/evaluator 0 50 > aimed-0.jsonl
    # repeat to 200, separate frozen supplement
    python3 -B mutants.py /path/to/evaluator > mutants.jsonl
    python3 -B controls_new.py /path/to/evaluator guard_io_original.py > controls.jsonl
    python3 -B admission_controls.py /path/to/evaluator > admission.jsonl
    python3 -B topologies.py PANEL.jsonl

No native mutated images or programs intentionally causing unsafe runtime faults. Capture ordinary clean evaluator output with per-child 2s deadline and 8,000,001 file cap. Shared-reader mutation functions are confined to Python and restored after each; unmutated native targets replay actual bytes. The optional dual.py imports independent normalized reader via explicit projection adapter. Full raw wire unsupported. Logs contain parsed actual comparisons and hashes, and samples/ holds five exact raw replays; for others raw streams not retained. Extract proof digests by regenerating with proposer and compact.

## 0393 correction rerun commands
1. Decode original archive entries as above into rerun/<entry>.jsonl; verify hashes. Freeze expected archive-field equality excluding child_seconds (rerun/FREEZE.md); retain time from date -u.
2. From price/, under ulimit -v 1048576 and shared lock, run panel_run.py in 50-start batches against both panel.jsonl [0,2000) and aimed_panel.jsonl [0,200). Repeat mutants.py, controls_new.py, admission_controls.py; from reader/, run test_reader.py, test_v2.py, mutation.py and compare extra_cases.json using reader.check. Recompute topologies.py.
3. From corrected root, after freezing rerun/additional-freeze.md and guard-freeze.md, run rerun/added.py <exact evaluator> under shared lock, then rerun/guards.py (checker only; stdout is normalized reader projection log, separate guards.jsonl for controls). The new commands call safe_cli.py vs safe_cli_original.py. A 1 GiB hard cap is set within the scripts.
4. Re-run the five samples with exact counted input bytes, ordinary observer and batch/start key, 2s timeout, native child caps and shared lock; compare raw stdout byte-for-byte.
5. ARCHIVE-0393.json indexes packed rerun outputs. Decode/verify as for original archive. The duplicate decoded original arrays are not stored again.
