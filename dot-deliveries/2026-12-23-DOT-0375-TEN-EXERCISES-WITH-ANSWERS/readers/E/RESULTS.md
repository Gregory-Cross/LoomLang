# Revised exercises 1,3,5: fresh simulated reader B
Independent simulated learner, not a human. Read the bound newcomer pages and revised exercise text only; no answers or other readers' records consulted.
All seven starts were written and predictions frozen before running the already-built Linux reference evaluator directly (counted stdin). No edits or retries. Shared exclusive build.lock; child 1 GiB address-space, 8 MiB file-size, 12 s timeout. All status 0, no stderr. See actual.json and timings.json, with all exact input SHA256 values in predictions.json/FREEZE.sha256.

| Case | Ending | Total paid W/C | Paid calls | Last requested W/C | Deficits W/C |
|---|---|---|---:|---|---|
| 1 | result 5 | 32/3 | 0 | 29/3 | 0/0 |
| 3 n=0 | result 0 | 30/2 | 1 | 1/0 | 0/0 |
| 3 n=1 | result 1 | 107/6 | 2 | 24/1 | 0/0 |
| 3 n=3 | result 6 | 276/18 | 4 | 29/3 | 0/0 |
| 5 W−1 | work stop | 3/0 | 0 | 29/3 | 1/0 |
| 5 C−1 | construction stop | 3/0 | 0 | 29/3 | 0/1 |
| 5 both−1 | work stop | 3/0 | 0 | 29/3 | 1/1 |

All frozen predictions matched. Exercise 1 left 0/0. Exercise 5 rejected debit is 0/0 in all three runs; the earlier entry/read charges stay paid. Original exact successful start remained unmodified, i.e. restore by returning to that file.
Stopped records additionally clarify distinction between the initial Quote fragment [29,null] and the completed top-level requested [29,3] (size pass not reached at a work stop, width evidence nevertheless determines exact construction). This is a helpful clarification if a beginner scans the record and finds the fragment first.
Timing: frozen at 10:54:40Z, last comparison at 10:55:04Z, 24 s elapsed after freeze including shared-lock wait and examination. Individual run wall times 0.0044–0.0088 s. Reading and authorship time not independently clocked from first page access; do not present post-freeze time as total learner time.
