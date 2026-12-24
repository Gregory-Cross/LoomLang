Working folder: isolated cloud scratch, public input files only. Python 3.12.16; no new tools installed. No Lean or native build ran. All 1,119 entries verified by SHA-256 in Python before use, checked against the explicit staged manifest. The exact input record list is sharded in INPUT_BINDINGS.json (ordered concatenation of arrays).

Commands from card scratch, after receipt and verified inputs:
- Freeze read_text.py before emitter read; sha256sum as recorded in FIRST-FREEZE.sha256.
- Initial capture: place corpus-initial.py as corpus.py beside read_text.py in separate replay output, then python -B corpus.py inputs output (shared lock, 4 GiB virtual address-space, timeout120s). The archived initial file has unchanged bytes, renamed after freeze to retain both versions.
- Diagnostic: python -B delivery/corpus.py inputs delivery under same lock/memory/time. Repeats panel and uses already sealed review texts; to reproduce the review fixture directory generate with initial capture first. Corpus and diagnostic TSV shards are exact byte concatenations in numbered order, with whole-file SHA in adjacent .sha256.
- python -B delivery/faults.py CARD_SCRATCH OUTPUT for the six original good-text bases, including bound 0302 text; frozen before run.
- Root-only bulk first command lock timeout, NOT RUN. Second command: python -B delivery/root_panel_r2.py inputs delivery; flock wait120s, ulimit -v 4194304, timeout120s, exit0. Logs of both attempts kept; warning path redacted, no event values printed.
- python -B -W ignore delivery/probes.py inputs delivery; python -B -W ignore delivery/root_faults.py inputs delivery; python -B -W ignore delivery/separator_fault.py inputs delivery. Individually small three/text controls only; no heavy runs outside lock.
- Independent reader hand inspection; no execution of C. No Git writes by the author. Report/manifest are author evidence only.
