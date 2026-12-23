# Read-only evidence replay
No native execution is part of this packet's replay. The original ordinary benchmark used one shared build lock and 1GiB virtual-address limit; each pair of native+reference runs was sequential. The ordinary-only scheduling resumption retained the same generated numbers, inputs, binary flags and meaningful-outcome checks. Original full plan/source hashes are in ORIGINAL-FREEZE-SEAL.txt and SOURCE-SHA256.txt.

From a scratch copy, recover archived ordinary logs:
    python -B ARCHIVE-REPLAY.py normal-log-archive recovered-ordinary
Recompute their summary without building or running Loom:
    python -B analyze_normal.py recovered-ordinary --out recomputed-summary
The archive index gives exact byte hashes of each completed log snapshot and each compressed piece. The index explicitly lists any raw log withheld for computer-specific paths.

The original worker had an ordinary program-number replay script at the pinned base using the same verified Linux evaluator, source hash manifest, fresh scratch and one common build lock. It was not rerun or redistributed with blocked portions of the original worker's tooling. Exact executable one-command program-number replay for this final packet remains unavailable (PARTIAL), while every normal observation can be identified by number, variant, observer, start digest, evaluator and native stream digest. No rerun of stopped arms is proposed.
