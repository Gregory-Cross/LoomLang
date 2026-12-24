# Matched measured E3 results

67/67 complete projected returns matched independent forecasts, W=C=100,000,000. Common exact source-matched Linux evaluator and transport supplied by lead, shared lock used. No E4 source read before E3 freeze. All source hashes reverified. Raw private streams not retained here.

| op | offers | W total | C total | event-record lines |
|---|---:|---:|---:|---:|
| eq | 7 | 285 | 20 | 108 |
| lt | 7 | 285 | 20 | 108 |
| le | 7 | 285 | 20 | 108 |
| min | 7 | 295 | 20 | 108 |
| max | 7 | 302 | 20 | 108 |
| mul | 7 | 3752 | 357 | 684 |
| quotient | 7 | 2395 | 198 | 396 |
| remainder | 7 | 1938 | 154 | 334 |
| bit | 7 | 3503 | 282 | 500 |
| mask | 4 | 6504 | 821 | 480 |

Mask input convention: E3 uses a single natural entry, E4 test transport wraps the operand in a tuple. Normalizing E3 to that tuple entry would add exactly W=4, C=0 per offer (extra literal index read 1, get inside at index zero 3; existing local read unchanged). Raw per-offer results remain unchanged. This is a tariff-derived adjustment, not another executed test.

The finite offered cases are not universal proof, broader wrong-kind controls were forecast in CONTROLS.json but not all run. Pool input tuple/empty representations are normalized by run_native.py solely for semantic ingress. No timing comparisons claimed.
