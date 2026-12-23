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
