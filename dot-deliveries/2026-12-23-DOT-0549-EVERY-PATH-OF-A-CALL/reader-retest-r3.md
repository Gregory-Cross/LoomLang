# 0549 R3 independent bounded retest — PASS, isolated symbolic checker only

SOURCE final R3 checker SHA256 277d98938bbe0f1250ac0c9512e6f53c3793c5da395531dd8a98bb3177606ed7 verified directly at q0549/stage/compiler/m2/machine/check_image.py. Retest scope exactly original 14 independently designed cases plus 2 previously frozen taken-je zero-dispatch controls. No lead results reviewed, no new discovery panel or changes to checker. Reused independent final and extra scripts with only expected checker SHA replaced; script SHA manifest reader-retest-r3-scripts.sha256. Python -B, 10s timeout, 1GiB virtual memory, each exit0. Both logs preserve exact prior body digests (14+2 independently compared). Exact original and extra cases and reasons are in reader-review.md and reader-retest-final.md.

| Panel | Positive cases expected ACCEPT | Actual ACCEPT | Negative cases expected REFUSE | Actual REFUSE |
|---|---:|---:|---:|---:|
| Original 14 | 5 | 5 | 9 | 9 |
| Taken-je zero pair | 1 | 1 | 1 | 1 |
| Combined | 6 | 6 | 10 | 10 |

Original seven local gaps still refused, original two negative calibrators still refused, all five positive variants preserved. Taken-je zero with movl $1,%eax accepted; same body with movl $0,%eax now refuses "answer at the end." Prior R2 residual closed in this exact independent test. Positive unusual dispatch orientation retained. Raw log files reader-retest-r3-final.log and reader-retest-r3-extra.log show all 16 exact body SHA and outcomes.

PASS on this finite isolated symbolic checker panel. No native actual image, full PE gate, dataflow/ABI, ticket ownership, cleanup ranking, runtime, evaluator or exhaustive proof tested. No claim arbitrary machine code is accepted/rejected correctly; no new source audit or discovery attempted in this bounded retest.
