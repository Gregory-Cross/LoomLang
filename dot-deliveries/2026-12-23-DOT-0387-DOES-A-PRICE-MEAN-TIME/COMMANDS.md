From delivery directory under ulimit -v 1048576:
- python -B provenance.py > PROVENANCE.json (verify exact stage and binary artifacts from 0302/0378).
- python -B panel.py prints deterministic source documents and expected price/hash. 
- timeout 240s python -B measure.py > measure.jsonl (old regular and indexed5, bound timing images; shared lock, 5s and32MiB+1 each; optional first N points). One smoke point retained.
- timeout 30s python -B count_projection.py > DAG-COUNT.jsonl (four separate count checks, not timing).
- TABLES.md derives regular medians/range excluding rep0, per-W, phase CPU. All raw log rows in compressed archive. Reconstruct by concatenating named b64 chunks stripped, decode/gunzip then verify exact SHA/size.
- reader/run.py independent fixed-W rule and wide-tuple panel, exact input files and logs retained; uses old regular evaluator separately.
- No current compiler/no pure record-free mode; old 0309 evidence and exact compiler-dependency hash comparison in report.
