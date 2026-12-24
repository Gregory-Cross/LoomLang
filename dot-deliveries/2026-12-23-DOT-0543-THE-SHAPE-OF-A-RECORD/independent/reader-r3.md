# Final R3 independent retest: PASS (bounded panel)

THIRD.sha256 verifies all five final files before and after testing. E4 schema SHA ceb89a9854b23c947fa249aee2c4c6d990ea58923cb36c52a3bbfd9f991d7332; generic checker SHA 917dd0565b54d01322449cdc3fab83517541103b5ad4581d930bc1240edd628d; checker 104 physical lines, under requested 150. R3 prediction frozen in reader-r3-freeze.txt (SHA aa8d8e564f2f32aa576f1817bd48dd7a60dbeeb6beb6002bb5e5f475fec9eab0) before run, unchanged from R2.

Original specimen SHA b9f13ce0d088516b06d634c629954e0e1de6aca1838a7340edd3c64665eecf91; original results SHA 6fa5eb4911f89cb3b19e8ff58195a2ee496026f2770d986f43d9e5c67e82ad28; R2 results SHA 05200e6053a1ce8e84a0977ce119c630dd7d25d0e1e90ccfc95ed813bd2770f7; all unchanged. Same six handwritten controls retested via check_line, no archive or additional broad probe.

| Line | Expected R3 | Actual R3 |
|---|---|---|
| 1 natural ordinary return | YES | YES |
| 2 linked compound unmatched failure | YES | YES |
| 3 linked stop with empty accesses | YES | YES |
| 4 result + stop | NO | NO |
| 5 linked missing available | NO | NO |
| 6 stop with illicit natural payload access | NO | NO |

Six predictions agree, three healthy accept, three negatives reject. Control6 remains repaired. R3 root diagnostic for case4 now identifies projection exclusive members, improved over R2. For case6 whole-union diagnostic still names unrelated report member; direct public-projection variant rejects on conditional constant-empty access, as intended (diagnostic nit only). The 104-line measure refers to final generic checker, not schema generator or generated schema data. Digest-only final results reader-r3-results.jsonl SHA 5cb4c0b127d5de91e582bd6faca9ad0d98af04c5d3a51384c0b0bcda5286fbd6. No actual evaluator, whole semantic record or wider mutation evidence.
