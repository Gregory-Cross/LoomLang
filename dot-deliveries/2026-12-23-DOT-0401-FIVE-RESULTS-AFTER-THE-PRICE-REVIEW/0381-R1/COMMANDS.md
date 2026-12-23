All work scratch only, no Git write. From delivery folder, ulimit -v 1048576.
- timeout 10s python -B provenance.py > PROVENANCE.json
- timeout 180s python -B panel.py > panel.jsonl (same draw, 7 arms; optional first N per task)
- timeout 180s python -B supplement.py > supplement.jsonl
- timeout 100s python -B native.py > NATIVE.jsonl (relative sibling exact Linux evaluator path and lock; same SHA; serial, 5s/1GiB/8MB).
- PROGRAMS.py builds graph definitions for task 0..5 given width and set of enabled ops; model_bits.py extends exact bound 0373 model with five E4-b natural price rows; model.py preserved original.
- Archive: concatenate b64 chunks stripped, decode and gunzip JSON, decode member b64 and verify exact member SHA/size.
