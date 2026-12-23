From delivery directory, under ulimit -v 1048576:
- timeout 20s python -B check.py > GRID.jsonl (exact width/formula, digit-schedule simulation and ratio summary).
- timeout 180s python -B replay.py > REPLAY.jsonl (uses exact staged 0381 archive and same generator, old+new prices, no native).
- timeout 10s python -B phase_controls.py > PHASE-CONTROLS.jsonl (paper phase worksheet). Original presentation R0 retained.
- In empty separate scratch with exact peer text/ originals, patch --dry-run --batch --fuzz=0 -p1 < TEXT.patch. No repo edits.
- Archive: concatenate base64 pieces stripped, decode/gunzip JSON map, decode member b64, compare exact SHA/size. 
