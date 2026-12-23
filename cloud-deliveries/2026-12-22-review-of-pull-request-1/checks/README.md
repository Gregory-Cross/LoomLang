# How to run the checks again

FOLDER holds an export of the repository at 724fd4f, the folder `playground/` of the pull request, the evaluator from `build_ref.py`, and these scripts.

1. `python3 -B build_ref.py REPOSITORY OCAMLOPT NEW_FOLDER` builds the reference and checks all suites.
2. `node starts.cjs > starts.jsonl`, `node large.cjs > large.jsonl`, `node e3files.cjs REPOSITORY > e3.jsonl`, `node random.cjs SEED 700 > r1.jsonl` (seeds 1 to 4), `node unnoticed-lines.cjs ../unnoticed > un.jsonl`. The first 350 lines of the first random file are `r1s.jsonl`.
3. `box.sh FOLDER node compare.cjs playground/loom.js ./evaluator starts.jsonl` and so on. `--messages` prints both refusals.
4. `box.sh FOLDER node plants.cjs playground/loom.js e3.jsonl unnoticed starts.jsonl r1s.jsonl`
5. `box.sh FOLDER node page.cjs playground` for the page (Playwright with Chromium).

`box.sh` needs root on Linux: it takes the network, the clone and the rights away and then runs the command as `nobody`.
