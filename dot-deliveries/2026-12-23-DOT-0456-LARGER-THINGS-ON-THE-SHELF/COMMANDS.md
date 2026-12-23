# Replay
Use exact public input files staged under the card's inputs directory and the exact previously sealed Linux evaluator binary in the card directory (digest in REPORT.md). Scripts run from delivery/. Python standard library only. No new OCaml compilation here; prior build is the bound 0426/0445 OCaml 4.14 Linux build. Scripts set RLIMIT_AS=4 GiB and acquire the shared workshop build lock for each native run or whole model batch. Outer command timeout in addition to per-run limits. Actual stdout records are hashed and summarized incrementally (not retained whole); certificate inputs and projection metadata retained. 
```
timeout 180 python -B trial.py model
timeout 200 python -B trial.py native
timeout 180 python -B diverse.py
timeout 200 python -B continue_native.py
python -B summarize.py
```
Native per-run 12-second timer, 64,000,000 bytes output ceiling, aggregate 130 s initial and 120 s continuation. Lock wait counts toward aggregate budget at the next case boundary. Models cap 100,000 events and 120s in-lock aggregate; no jobs killed other than child reaching own cap. Exit logs retained. To recover raw model ledgers, concatenate the numbered chunks of each ledger in LEX order, base64-decode and gunzip. Verify against LEDGER-ARCHIVES.json raw lengths/digests before summarize.py or other scoring. The raw ledgers are exactly the original captured JSONL, not subsampling.
