# Reproduce
Work in isolated scratch with exact input tree and delivery. All source inputs bound in INPUT_BINDINGS. Scripts use standard library and bound 0332 arithmetic model; no network installs. Keep final LIBRARY.json and NAMES.json; integrate.py deterministically creates them from exact F graphs. To extract:
    python3 extract.py LIBRARY.json add add-part.json add frac_read
Entry is explicit; caller still adds unary wrapper. Replay model and tests:
    python -B CARD/delivery/old-replay.py CARD > CARD/old.jsonl
    python -B CARD/delivery/historical.py CARD > CARD/historical.jsonl
    python -B CARD/delivery/new-replay.py CARD > CARD/new.jsonl
    python -B CARD/delivery/distinct.py CARD > CARD/distinct.jsonl
    python -B CARD/delivery/REVIEW-CONTROLS.py CARD
    python -B CARD/delivery/programs.py CARD
    python -B CARD/delivery/api.py CARD
Actual (serial under shared native lock, 1GiB/5s, exact evaluator SHA, R1 existing64MiB):
    python -B CARD/delivery/native-large.py CARD EVALUATOR LOCK
    python -B CARD/delivery/reader-r1.py CARD EVALUATOR LOCK
Original R0 8MB and separate replay logs retained. The original 8MB native runner has same deterministic schedule; running final library through it would be a new R1 experiment, not historical R0. R0 artifacts provided.

To decode exact comparison logs, concatenate listed base64 text parts in manifest order (strip whitespace), base64-decode, verify compressed SHA then gzip-decompress and verify raw SHA/length/row count. Reader RAW-ARCHIVES similarly. Evidence hashes exact raw bytes, not process success. Reader RUN.log redacts only internal scratch path; exact original hash recorded. Example and programs are complete resolved documents. No compiler builds here.
